from __future__ import annotations
from pathlib import Path
import pandas as pd
from .utils import ensure_datetime_index

def load_cached_prices(cache_dir: Path, tickers: list[str]) -> pd.DataFrame:
    frames = []
    for t in tickers:
        p = cache_dir / f"{t}.csv"
        if not p.exists():
            raise FileNotFoundError(f"Missing cached price file: {p}. Run with --fetch or add CSVs to data/prices/")
        df = pd.read_csv(p, index_col=0, parse_dates=True)
        df = ensure_datetime_index(df)
        frames.append(df.rename(columns={"close": t})[[t]])
    out = pd.concat(frames, axis=1).dropna(how="any")
    return out

def load_portfolio_config(path: Path) -> dict[str, float]:
    import json
    return json.loads(path.read_text())
