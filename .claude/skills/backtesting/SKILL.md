---
name: backtesting
description: Use this skill to backtest trading strategies on historical stock/ETF prices. Fetches OHLCV data with yfinance, runs a backtest with backtesting.py (SMA crossover and Bollinger Bands strategies provided by default), and can launch an interactive Streamlit web dashboard. Trigger on requests like "backtest this strategy", "test SMA crossover on AAPL", "run a Bollinger Band strategy", "show me a backtest dashboard".
---

# Backtesting skill

Backtests trading strategies against historical price data. Ships with two default
strategies (SMA crossover, Bollinger Bands) and a web dashboard for interactive use.

All code lives in `scripts/` next to this file:
- `fetch_data.py` — fetches OHLCV data via yfinance, caches to `data/*.csv`
- `strategies.py` — `SmaCross` and `BollingerBandStrategy` (backtesting.py `Strategy` subclasses)
- `run_backtest.py` — CLI that fetches data and runs a backtest
- `dashboard.py` — Streamlit app for interactive backtesting

## Setup

Install dependencies once (a venv is recommended but not required):

```bash
pip install -r .claude/skills/backtesting/requirements.txt
```

## Procedure

### a) Fetch pricing data

```bash
python .claude/skills/backtesting/scripts/fetch_data.py AAPL --start 2018-01-01
```

Data is cached as CSV under `.claude/skills/backtesting/data/` so repeated runs for the
same ticker/date range don't re-hit the network. Pass `--no-cache` to force a refresh.

### b) Run a backtest

Default strategies, selected with `--strategy`:
- `sma` — `SmaCross`: long when the fast SMA (default 10) crosses above the slow SMA
  (default 30), exits on the reverse cross.
- `bollinger` — `BollingerBandStrategy`: mean-reversion, buys when price closes below
  the lower Bollinger Band (default 20-period, 2 std), exits above the upper band.

```bash
python .claude/skills/backtesting/scripts/run_backtest.py AAPL --strategy sma --start 2018-01-01
python .claude/skills/backtesting/scripts/run_backtest.py AAPL --strategy bollinger --plot
```

`--plot` writes an interactive HTML equity-curve/trades plot to `data/<ticker>_<strategy>.html`.
Stats (return, Sharpe, max drawdown, win rate, etc.) print to stdout.

To backtest programmatically or add a new strategy, import `run()` from `run_backtest.py`,
or add a new `Strategy` subclass to `strategies.py` and register it in the `STRATEGIES` dict.

### c) Run web dashboard with streamlit

```bash
streamlit run .claude/skills/backtesting/scripts/dashboard.py
```

Opens a browser UI to pick a ticker, date range, strategy (SMA Crossover or Bollinger
Bands) and its parameters, then run the backtest and view stats, trades, and the
equity-curve plot inline. Use `run_in_background` when launching from Claude Code since
`streamlit run` blocks and serves until stopped (default: http://localhost:8501).
