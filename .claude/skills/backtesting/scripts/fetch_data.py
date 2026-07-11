"""Fetch OHLCV price data with yfinance, with a local CSV cache."""
import argparse
from pathlib import Path

import pandas as pd
import yfinance as yf

CACHE_DIR = Path(__file__).resolve().parent.parent / "data"


def fetch_prices(
    ticker: str,
    start: str,
    end: str | None = None,
    interval: str = "1d",
    use_cache: bool = True,
) -> pd.DataFrame:
    """Return an OHLCV DataFrame indexed by date, as required by backtesting.py."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{ticker}_{start}_{end or 'latest'}_{interval}.csv"

    if use_cache and cache_file.exists():
        return pd.read_csv(cache_file, index_col=0, parse_dates=True)

    df = yf.download(ticker, start=start, end=end, interval=interval, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError(f"No price data returned for '{ticker}'. Check the ticker symbol and date range.")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close", "Volume"]]

    df.to_csv(cache_file)
    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch OHLCV price data with yfinance")
    parser.add_argument("ticker")
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=None)
    parser.add_argument("--interval", default="1d")
    parser.add_argument("--no-cache", action="store_true")
    args = parser.parse_args()

    data = fetch_prices(args.ticker, args.start, args.end, args.interval, use_cache=not args.no_cache)
    print(data.tail())
    print(f"\n{len(data)} rows fetched for {args.ticker}")
