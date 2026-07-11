"""CLI to fetch data and run a backtest with backtesting.py.

Examples:
    python run_backtest.py AAPL --strategy sma
    python run_backtest.py MSFT --strategy bollinger --start 2019-01-01 --plot
"""
import argparse
import sys
from pathlib import Path

from backtesting import Backtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_data import fetch_prices
from strategies import STRATEGIES


def run(ticker, strategy_name, start, end=None, cash=10_000, commission=0.002, **params):
    data = fetch_prices(ticker, start, end)
    strategy_cls = STRATEGIES[strategy_name]
    bt = Backtest(data, strategy_cls, cash=cash, commission=commission)
    stats = bt.run(**params)
    return bt, stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a backtest with backtesting.py")
    parser.add_argument("ticker")
    parser.add_argument("--strategy", choices=STRATEGIES, default="sma")
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=None)
    parser.add_argument("--cash", type=float, default=10_000)
    parser.add_argument("--commission", type=float, default=0.002)
    parser.add_argument("--plot", action="store_true", help="Save an interactive HTML plot")
    args = parser.parse_args()

    bt, stats = run(args.ticker, args.strategy, args.start, args.end, args.cash, args.commission)
    print(stats)

    if args.plot:
        out = Path(__file__).resolve().parent.parent / "data" / f"{args.ticker}_{args.strategy}.html"
        bt.plot(filename=str(out), open_browser=False)
        print(f"\nSaved plot to {out}")
