# Crypto + Traditional Asset Risk Dashboard

A multi-step Python project that ingests **crypto + traditional asset** price data, builds a portfolio from a simple config file, computes **risk metrics**, runs **stress tests + Monte Carlo simulations**, and generates **reports**.

This repo is designed to look credible to hiring managers across:
- Software Engineering (clean modules, CLI, error handling)
- IT/Operations (automation-style tooling)
- Data/ML (time-series, metrics, simulations)
- Finance (drawdowns, correlations, Sharpe, inflation-adjusted returns, rebalancing)

---

## Features

### Core
- Fetch prices for crypto + traditional assets (BTC/ETH + ETF proxies)
- Portfolio returns aggregation from `portfolio.json`
- Risk metrics:
  - annualised volatility
  - max drawdown
  - Sharpe ratio (risk-free rate configurable)
  - rolling correlations + correlation matrix

### Optional extensions included (all implemented)
- **Inflation-adjusted returns** (CPI series via offline sample or optional online fetch)
- **Rebalancing strategy** (monthly / quarterly / threshold-based)
- **Crypto vs fiat debasement comparison** (simple purchasing-power proxy using CPI)
- **Stablecoin risk modelling** (depeg shock + haircuts by scenario)
- **Correlation regime changes** (correlation over time + regime detection via rolling z-score)

---

## Quickstart (offline, no APIs needed)
This repo includes sample price data so you can run instantly.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python main.py --offline --report html
```

Outputs:
- `reports/report.html`
- `reports/metrics.csv`
- `reports/simulations.csv`

---

## Online mode (fetch fresh data)
If you want live data, run:

```bash
python main.py --fetch --report html
```

Crypto: CoinGecko (no key)
Traditional: yfinance

---

## Portfolio configuration
Edit `portfolio.json` (weights sum doesn't need to equal 1; it will normalise):

```json
{
  "BTC": 0.40,
  "ETH": 0.30,
  "SPY": 0.20,
  "GLD": 0.10,
  "USDC": 0.00
}
```

Notes:
- `SPY` = S&P 500 proxy
- `GLD` = Gold proxy
- `USDC` = stablecoin (used in stablecoin risk scenarios)

---

## Useful commands

### 1) Basic metrics (offline)
```bash
python main.py --offline --report console
```

### 2) Stress tests + simulations
```bash
python main.py --offline --stress --mc 5000 --horizon 126 --report html
```

### 3) Rebalancing
```bash
python main.py --offline --rebalance monthly --report html
```

---

## Repo structure
```
crypto-risk-dashboard/
  src/
    config.py
    fetch_data.py
    data_loader.py
    portfolio.py
    risk_metrics.py
    simulations.py
    scenarios.py
    inflation.py
    reporting.py
    utils.py
  data/
    prices/               # cached CSVs (offline runs)
    cpi_sample.csv
  reports/
  notebooks/
    exploration.ipynb     # placeholder
  tests/
    test_metrics.py
  portfolio.json
  main.py
  requirements.txt
  LICENSE
```

---

## Roadmap ideas
- Add interactive dashboard (Streamlit)
- Add automated GitHub Actions CI
- Add multi-currency support (GBP/EUR)

---

## Disclaimer
This project is for educational purposes only and is **not financial advice**.
