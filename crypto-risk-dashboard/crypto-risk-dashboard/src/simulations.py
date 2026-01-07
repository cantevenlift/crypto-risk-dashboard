from __future__ import annotations
import numpy as np
import pandas as pd

def monte_carlo_paths(returns: pd.Series, n_sims: int = 5000, horizon: int = 126, seed: int = 42) -> pd.DataFrame:
    """Bootstrap Monte Carlo: sample daily returns with replacement."""
    rng = np.random.default_rng(seed)
    r = returns.values
    if len(r) < 10:
        raise ValueError("Not enough return history for Monte Carlo. Need at least ~10 observations.")
    sims = rng.choice(r, size=(n_sims, horizon), replace=True)
    # equity curves
    eq = np.cumprod(1 + sims, axis=1)
    # store final return and drawdown per sim
    final = eq[:, -1] - 1
    peak = np.maximum.accumulate(eq, axis=1)
    dd = (eq / peak) - 1
    max_dd = dd.min(axis=1)
    out = pd.DataFrame({"final_return": final, "max_drawdown": max_dd})
    return out

def percentile_summary(sim_df: pd.DataFrame, percentiles=(0.05, 0.5, 0.95)) -> dict[str, float]:
    res = {}
    for p in percentiles:
        res[f"final_return_p{int(p*100):02d}"] = float(sim_df["final_return"].quantile(p))
        res[f"max_dd_p{int(p*100):02d}"] = float(sim_df["max_drawdown"].quantile(p))
    return res
