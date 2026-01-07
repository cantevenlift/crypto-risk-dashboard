from __future__ import annotations
import argparse
from pathlib import Path
from datetime import datetime

import pandas as pd

from src.config import Settings, PROJECT_ROOT
from src.data_loader import load_cached_prices, load_portfolio_config
from src.fetch_data import fetch_and_cache_prices
from src.portfolio import compute_returns, portfolio_returns, equity_curve
from src.risk_metrics import correlation_matrix, rolling_correlation, portfolio_metrics, correlation_regime_flags
from src.simulations import monte_carlo_paths, percentile_summary
from src.inflation import load_cpi_series, inflation_adjust_returns
from src.scenarios import apply_shock, apply_stablecoin_depeg, fiat_debasement_proxy, stablecoin_depeg_scenario
from src.reporting import save_csv_metrics, save_csv_frame, plot_equity, plot_roll_corr, render_html_report

def parse_args():
    p = argparse.ArgumentParser(description="Crypto + Traditional Asset Risk Dashboard")
    p.add_argument("--offline", action="store_true", help="Use cached CSVs in data/prices/ (no API calls).")
    p.add_argument("--fetch", action="store_true", help="Fetch fresh prices and update cache.")
    p.add_argument("--stress", action="store_true", help="Run stress scenarios (crash + depeg).")
    p.add_argument("--shock", type=float, default=-0.30, help="Single-day portfolio shock for stress tests (e.g., -0.30 = -30%).")
    p.add_argument("--mc", type=int, default=5000, help="Number of Monte Carlo simulations.")
    p.add_argument("--horizon", type=int, default=126, help="Monte Carlo horizon in trading days.")
    p.add_argument("--rebalance", choices=["none", "monthly", "quarterly", "threshold"], default="none", help="Rebalancing strategy.")
    p.add_argument("--threshold", type=float, default=0.05, help="Threshold for threshold rebalancing (absolute weight drift).")
    p.add_argument("--report", choices=["console", "html"], default="console", help="Report output format.")
    return p.parse_args()

def rebalance_weights(weights: dict[str, float], current_weights: dict[str, float], mode: str, threshold: float) -> dict[str, float]:
    # simplistic implementation: if rebalancing triggered, reset to target weights
    if mode == "none":
        return current_weights
    if mode in ("monthly", "quarterly"):
        return weights
    if mode == "threshold":
        for k, w in weights.items():
            if abs(current_weights.get(k, 0) - w) > threshold:
                return weights
        return current_weights
    return current_weights

def backtest_with_rebalancing(asset_returns: pd.DataFrame, target_weights: dict[str, float], mode: str, threshold: float) -> pd.Series:
    # Simple periodic rebalance backtest: assumes weights reset at period boundaries.
    # This is intentionally simple and readable (good for interviews).
    if mode == "none":
        return portfolio_returns(asset_returns, target_weights)

    idx = asset_returns.index
    current_weights = dict(target_weights)

    # determine rebalance dates
    if mode == "monthly":
        reb_dates = pd.Series(idx).dt.to_period("M").drop_duplicates().index
        rebalance_on = set(idx[reb_dates])
    elif mode == "quarterly":
        reb_dates = pd.Series(idx).dt.to_period("Q").drop_duplicates().index
        rebalance_on = set(idx[reb_dates])
    else:
        rebalance_on = set()  # threshold handled daily

    pr = []
    for i, dt in enumerate(idx):
        day_rets = asset_returns.loc[dt]
        # portfolio day return
        day_port_ret = sum(day_rets[k] * current_weights.get(k, 0) for k in target_weights.keys())
        pr.append(day_port_ret)

        # update weights by performance (approx)
        # new value weights ~ w*(1+r) normalized
        updated = {k: current_weights[k] * (1 + float(day_rets[k])) for k in target_weights.keys()}
        s = sum(updated.values())
        current_weights = {k: v / s for k, v in updated.items()}

        # rebalance trigger
        if mode in ("monthly", "quarterly") and dt in rebalance_on and i != 0:
            current_weights = dict(target_weights)
        elif mode == "threshold":
            current_weights = rebalance_weights(target_weights, current_weights, mode, threshold)

    out = pd.Series(pr, index=idx, name="portfolio_rebalanced")
    return out

def main():
    args = parse_args()
    settings = Settings()

    cache_dir = PROJECT_ROOT / "data" / "prices"
    reports_dir = PROJECT_ROOT / "reports"
    reports_dir.mkdir(exist_ok=True)

    weights = load_portfolio_config(PROJECT_ROOT / "portfolio.json")
    tickers = [k for k in weights.keys() if not k.startswith("_")]

    if args.fetch and not args.offline:
        fetch_and_cache_prices(tickers, cache_dir)

    prices = load_cached_prices(cache_dir, tickers)
    asset_returns = compute_returns(prices)

    # Optional stablecoin depeg scenario support
    stable_tickers = [t for t in tickers if t in ("USDC",)]
    if args.stress and stable_tickers:
        # one-time shock in stablecoin series
        asset_returns = apply_stablecoin_depeg(asset_returns, stable_tickers, depeg_pct=-0.10)

    # portfolio returns with optional rebalancing
    pr = backtest_with_rebalancing(asset_returns, weights, args.rebalance, args.threshold)

    # Optional stress: inject portfolio shock
    if args.stress:
        pr = apply_shock(pr, shock_day=1, shock_pct=args.shock)

    metrics = portfolio_metrics(pr, risk_free_rate=settings.risk_free_rate, trading_days=settings.trading_days)

    # Inflation adjustment extension
    cpi_path = PROJECT_ROOT / "data" / "cpi_sample.csv"
    cpi = load_cpi_series(cpi_path)
    real_pr = inflation_adjust_returns(pr, cpi, trading_days=settings.trading_days)
    real_metrics = portfolio_metrics(real_pr, risk_free_rate=settings.risk_free_rate, trading_days=settings.trading_days)

    # Correlations
    corr = correlation_matrix(asset_returns)
    roll = rolling_correlation(asset_returns, "BTC" if "BTC" in tickers else tickers[0], "SPY" if "SPY" in tickers else tickers[-1], window=settings.corr_window)
    regimes = correlation_regime_flags(roll)

    # Monte Carlo
    sim = monte_carlo_paths(pr, n_sims=args.mc, horizon=args.horizon)
    sim_summary = percentile_summary(sim)

    # Fiat debasement proxy extension
    debase = fiat_debasement_proxy(cpi)

    # Save artifacts
    equity = equity_curve(pr)
    equity_png = reports_dir / "equity.png"
    rollcorr_png = reports_dir / "rolling_corr.png"
    plot_equity(equity, equity_png)
    if not roll.empty:
        plot_roll_corr(roll, rollcorr_png)

    # CSV exports
    save_csv_metrics({**metrics, **{f"real_{k}": v for k, v in real_metrics.items()}}, reports_dir / "metrics.csv")
    save_csv_frame(sim, reports_dir / "simulations.csv")
    corr.to_csv(reports_dir / "correlation_matrix.csv")
    regimes.to_csv(reports_dir / "correlation_regimes.csv")
    debase.to_frame().to_csv(reports_dir / "fiat_debasement_proxy.csv")

    if args.report == "console":
        print("\nPortfolio Metrics")
        print("-----------------")
        for k, v in metrics.items():
            print(f"{k}: {v:.4f}")
        print("\nInflation-adjusted Metrics")
        print("--------------------------")
        for k, v in real_metrics.items():
            print(f"{k}: {v:.4f}")
        print("\nSimulation Summary")
        print("------------------")
        for k, v in sim_summary.items():
            print(f"{k}: {v:.4f}")
        print(f"\nSaved report files to: {reports_dir}")
    else:
        context = {
            "generated": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "metrics": {k: f"{v:.4f}" for k, v in {**metrics, **{f"real_{k}": v for k, v in real_metrics.items()}}.items()},
            "sim_summary": {k: f"{v:.4f}" for k, v in sim_summary.items()},
            "equity_png": "equity.png",
            "rollcorr_png": "rolling_corr.png",
            "corr_html": corr.round(3).to_html(),
        }
        render_html_report(reports_dir / "report.html", context)
        print(f"HTML report written to: {reports_dir / 'report.html'}")

if __name__ == "__main__":
    main()
