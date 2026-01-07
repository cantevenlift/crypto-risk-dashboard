from __future__ import annotations
import pandas as pd
import numpy as np
from .utils import annualise_vol, sharpe_ratio, max_drawdown, annualise_return

def correlation_matrix(asset_returns: pd.DataFrame) -> pd.DataFrame:
    return asset_returns.corr()

def rolling_correlation(asset_returns: pd.DataFrame, a: str, b: str, window: int = 60) -> pd.Series:
    if a not in asset_returns.columns or b not in asset_returns.columns:
        raise ValueError("Assets not found for rolling correlation.")
    return asset_returns[a].rolling(window).corr(asset_returns[b]).dropna()

def portfolio_metrics(portfolio_ret: pd.Series, risk_free_rate: float = 0.02, trading_days: int = 252) -> dict[str, float]:
    return {
        "ann_return": annualise_return(portfolio_ret, trading_days),
        "ann_vol": annualise_vol(portfolio_ret, trading_days),
        "max_drawdown": max_drawdown(portfolio_ret),
        "sharpe": sharpe_ratio(portfolio_ret, risk_free_rate, trading_days),
    }

def correlation_regime_flags(roll_corr: pd.Series) -> pd.DataFrame:
    """Simple 'regime change' detection: z-score of rolling correlation changes."""
    if roll_corr.empty:
        return pd.DataFrame(columns=["corr", "z", "flag"])
    z = (roll_corr - roll_corr.rolling(120).mean()) / roll_corr.rolling(120).std()
    out = pd.DataFrame({"corr": roll_corr, "z": z})
    out["flag"] = (out["z"].abs() > 2.0).astype(int)
    return out.dropna()
