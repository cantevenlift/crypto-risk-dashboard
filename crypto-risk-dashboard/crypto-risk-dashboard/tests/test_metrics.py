import pandas as pd
import numpy as np
from src.utils import max_drawdown, annualise_vol, sharpe_ratio

def test_max_drawdown_negative():
    r = pd.Series([0.01, -0.02, 0.005, -0.5, 0.1])
    dd = max_drawdown(r)
    assert dd <= 0

def test_vol_nonnegative():
    r = pd.Series(np.random.normal(0, 0.01, size=252))
    v = annualise_vol(r)
    assert v >= 0

def test_sharpe_runs():
    r = pd.Series(np.random.normal(0.0002, 0.01, size=252))
    s = sharpe_ratio(r, risk_free_rate=0.02)
    assert np.isfinite(s)
