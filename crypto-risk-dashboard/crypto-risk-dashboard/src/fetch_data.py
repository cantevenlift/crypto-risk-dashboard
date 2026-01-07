from __future__ import annotations
import pandas as pd
import requests
from pathlib import Path
import yfinance as yf

COINGECKO_BASE = "https://api.coingecko.com/api/v3"

# Map tickers to CoinGecko ids
CRYPTO_MAP = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "USDC": "usd-coin",
}

def fetch_coingecko_market_chart(coin_id: str, days: int = 365, vs_currency: str = "usd") -> pd.DataFrame:
    url = f"{COINGECKO_BASE}/coins/{coin_id}/market_chart"
    params = {"vs_currency": vs_currency, "days": days, "interval": "daily"}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    prices = pd.DataFrame(data["prices"], columns=["timestamp", "price"])
    prices["date"] = pd.to_datetime(prices["timestamp"], unit="ms").dt.date
    out = prices.groupby("date")["price"].last().to_frame()
    out.index = pd.to_datetime(out.index)
    out.columns = ["close"]
    return out

def fetch_yfinance_close(ticker: str, period: str = "2y") -> pd.DataFrame:
    df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError(f"No data returned for ticker: {ticker}")
    if "Close" not in df.columns:
        # yfinance sometimes returns lower-case in edge cases
        close = df.iloc[:, 0]
        close.name = "close"
        return close.to_frame()
    return df[["Close"]].rename(columns={"Close": "close"})

def fetch_and_cache_prices(tickers: list[str], cache_dir: Path, days_crypto: int = 730, period_yf: str = "2y") -> None:
    cache_dir.mkdir(parents=True, exist_ok=True)
    for t in tickers:
        path = cache_dir / f"{t}.csv"
        if t in CRYPTO_MAP:
            df = fetch_coingecko_market_chart(CRYPTO_MAP[t], days=days_crypto)
        else:
            df = fetch_yfinance_close(t, period=period_yf)
        df.to_csv(path, index=True)
