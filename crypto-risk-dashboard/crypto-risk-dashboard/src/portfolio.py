from __future__ import annotations
import pandas as pd
from .utils import normalise_weights, safe_pct_change

def compute_returns(prices: pd.DataFrame) -> pd.DataFrame:
    rets = prices.apply(safe_pct_change, axis=0)
    # Align by index intersection
    rets = rets.dropna(how="any")
    return rets

def portfolio_returns(asset_returns: pd.DataFrame, weights: dict[str, float]) -> pd.Series:
    w = normalise_weights(weights)
    # Ensure columns exist
    missing = [k for k in w.keys() if k not in asset_returns.columns]
    if missing:
        raise ValueError(f"Portfolio contains assets not in data: {missing}")
    # Weighted sum
    pr = sum(asset_returns[k] * w[k] for k in w.keys())
    pr.name = "portfolio"
    return pr

def equity_curve(returns: pd.Series, start: float = 1.0) -> pd.Series:
    eq = start * (1 + returns).cumprod()
    eq.name = "equity"
    return eq
