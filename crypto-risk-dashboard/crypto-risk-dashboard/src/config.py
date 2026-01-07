from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

@dataclass(frozen=True)
class Settings:
    # annual risk-free rate for Sharpe ratio
    risk_free_rate: float = 0.02
    # trading days in a year for annualisation
    trading_days: int = 252
    # default lookback window for rolling correlation regime checks
    corr_window: int = 60
    # inflation adjustment mode
    inflation_base_year: int = 2020
