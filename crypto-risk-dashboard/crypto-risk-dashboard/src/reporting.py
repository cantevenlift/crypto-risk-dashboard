from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from jinja2 import Template

def save_csv_metrics(metrics: dict, path: Path) -> None:
    df = pd.DataFrame([metrics])
    df.to_csv(path, index=False)

def save_csv_frame(df: pd.DataFrame, path: Path) -> None:
    df.to_csv(path, index=False)

def plot_equity(equity: pd.Series, out_path: Path) -> None:
    plt.figure()
    equity.plot()
    plt.title("Portfolio Equity Curve")
    plt.xlabel("Date")
    plt.ylabel("Equity")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()

def plot_roll_corr(roll: pd.Series, out_path: Path) -> None:
    plt.figure()
    roll.plot()
    plt.title("Rolling Correlation")
    plt.xlabel("Date")
    plt.ylabel("Correlation")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()

def render_html_report(out_path: Path, context: dict) -> None:
    tmpl = Template("""
<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>Crypto Risk Dashboard Report</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; }
    .grid { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 16px; }
    .card { border: 1px solid #ddd; border-radius: 10px; padding: 16px; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ddd; padding: 8px; font-size: 14px; }
    th { background: #f6f6f6; }
    .small { color: #555; font-size: 12px; }
    img { max-width: 100%; height: auto; border-radius: 8px; border: 1px solid #eee; }
  </style>
</head>
<body>
  <h1>Crypto + Traditional Asset Risk Dashboard</h1>
  <p class="small">Generated: {{ generated }}</p>

  <div class="grid">
    <div class="card">
      <h2>Portfolio Metrics</h2>
      <table>
        {% for k,v in metrics.items() %}
        <tr><th>{{ k }}</th><td>{{ v }}</td></tr>
        {% endfor %}
      </table>
    </div>

    <div class="card">
      <h2>Simulation Summary</h2>
      <table>
        {% for k,v in sim_summary.items() %}
        <tr><th>{{ k }}</th><td>{{ v }}</td></tr>
        {% endfor %}
      </table>
    </div>
  </div>

  <div class="grid" style="margin-top:16px;">
    <div class="card">
      <h2>Equity Curve</h2>
      <img src="{{ equity_png }}" alt="Equity curve"/>
    </div>
    <div class="card">
      <h2>Rolling Correlation (BTC vs SPY)</h2>
      <img src="{{ rollcorr_png }}" alt="Rolling correlation"/>
    </div>
  </div>

  <div class="card" style="margin-top:16px;">
    <h2>Correlation Matrix</h2>
    {{ corr_html | safe }}
  </div>

  <div class="card" style="margin-top:16px;">
    <h2>Notes</h2>
    <ul>
      <li>Offline mode uses cached CSVs in <code>data/prices/</code>.</li>
      <li>This is an educational demo and not financial advice.</li>
    </ul>
  </div>
</body>
</html>
""")
    out_path.write_text(tmpl.render(**context), encoding="utf-8")
