from __future__ import annotations
import pandas as pd
import numpy as np

def ensure_datetime_index(df: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(df.index, pd.DatetimeIndex):
        df.index = pd.to_datetime(df.index)
    df = df.sort_index()
    return df

def normalise_weights(weights: dict[str, float]) -> dict[str, float]:
    total = sum(abs(v) for v in weights.values())
    if total == 0:
        raise ValueError("All weights are zero. Update portfolio.json with non-zero weights.")
    return {k: v / total for k, v in weights.items()}

def safe_pct_change(s: pd.Series) -> pd.Series:
    return s.pct_change().replace([np.inf, -np.inf], np.nan).dropna()

def max_drawdown(returns: pd.Series) -> float:
    # returns are daily returns, compute equity curve
    equity = (1 + returns).cumprod()
    peak = equity.cummax()
    dd = (equity / peak) - 1.0
    return float(dd.min())

def annualise_vol(returns: pd.Series, trading_days: int = 252) -> float:
    return float(returns.std() * np.sqrt(trading_days))

def annualise_return(returns: pd.Series, trading_days: int = 252) -> float:
    # geometric annualised return
    equity = (1 + returns).cumprod()
    total = equity.iloc[-1]
    n_days = len(returns)
    if n_days == 0:
        return float("nan")
    return float(total ** (trading_days / n_days) - 1)

def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02, trading_days: int = 252) -> float:
    # convert annual rf to daily
    rf_daily = (1 + risk_free_rate) ** (1 / trading_days) - 1
    excess = returns - rf_daily
    denom = returns.std()
    if denom == 0:
        return float("nan")
    return float((excess.mean() / denom) * np.sqrt(trading_days))
