from __future__ import annotations
from pathlib import Path
import pandas as pd

def load_cpi_series(path: Path) -> pd.Series:
    df = pd.read_csv(path, parse_dates=["date"])
    df = df.sort_values("date")
    s = df.set_index("date")["cpi_index"]
    s.name = "cpi"
    return s

def inflation_adjust_returns(returns: pd.Series, cpi: pd.Series, trading_days: int = 252) -> pd.Series:
    """Approx inflation-adjusted daily returns using CPI (monthly) expanded to daily via ffill."""
    # align and forward fill CPI to daily
    cpi_daily = cpi.reindex(returns.index, method="ffill").dropna()
    aligned = returns.loc[cpi_daily.index]
    # Convert CPI change to daily inflation rate (approx from level changes)
    inf = cpi_daily.pct_change().fillna(0.0)
    # Real return approx: (1+r)/(1+inf) - 1
    real = (1 + aligned) / (1 + inf) - 1
    real.name = "real_portfolio"
    return real
