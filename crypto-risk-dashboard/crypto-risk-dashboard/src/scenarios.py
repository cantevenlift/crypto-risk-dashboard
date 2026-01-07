from __future__ import annotations
import pandas as pd
import numpy as np

def apply_shock(returns: pd.Series, shock_day: int = 1, shock_pct: float = -0.30) -> pd.Series:
    """Inject a single-day shock at position shock_day (1 = first day)."""
    r = returns.copy()
    if len(r) >= shock_day:
        idx = r.index[shock_day - 1]
        r.loc[idx] = shock_pct
    return r

def stablecoin_depeg_scenario(weights: dict[str, float], depeg_pct: float = -0.10) -> dict[str, float]:
    """Represent stablecoin risk as a haircut applied to stablecoin bucket in stress testing."""
    # The returns shock will be handled in stress test function; this sets a flag-like map.
    out = dict(weights)
    out["_stablecoin_depeg_pct"] = depeg_pct
    return out

def apply_stablecoin_depeg(asset_returns: pd.DataFrame, stable_tickers: list[str], depeg_pct: float) -> pd.DataFrame:
    ar = asset_returns.copy()
    for t in stable_tickers:
        if t in ar.columns:
            # one-time depeg shock on first day
            ar.loc[ar.index[0], t] = depeg_pct
    return ar

def fiat_debasement_proxy(cpi: pd.Series) -> pd.Series:
    """A simple proxy: cumulative CPI growth (higher = more debasement)."""
    s = (cpi / cpi.iloc[0]) - 1.0
    s.name = "fiat_debasement_proxy"
    return s
