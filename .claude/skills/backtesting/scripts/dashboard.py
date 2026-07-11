"""Streamlit web dashboard for interactively running backtests.

Run with:
    streamlit run dashboard.py
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from backtesting import Backtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_data import fetch_prices
from strategies import STRATEGIES

st.set_page_config(page_title="Backtest Dashboard", layout="wide")
st.title("Strategy Backtest Dashboard")

with st.sidebar:
    st.header("Configuration")
    ticker = st.text_input("Ticker", "AAPL")
    start = st.date_input("Start date", value=pd.Timestamp("2018-01-01"))
    end = st.date_input("End date", value=pd.Timestamp.today())
    strategy_label = st.selectbox("Strategy", ["SMA Crossover", "Bollinger Bands"])
    cash = st.number_input("Initial cash", value=10_000, step=1_000)
    commission = st.number_input("Commission", value=0.002, step=0.001, format="%.4f")

    if strategy_label == "SMA Crossover":
        strategy_key = "sma"
        fast = st.slider("Fast SMA window", 2, 50, 10)
        slow = st.slider("Slow SMA window", 5, 200, 30)
        params = {"fast": fast, "slow": slow}
    else:
        strategy_key = "bollinger"
        n = st.slider("Band window", 5, 60, 20)
        n_std = st.slider("Std. deviations", 1.0, 4.0, 2.0, step=0.5)
        params = {"n": n, "n_std": n_std}

    run_clicked = st.button("Run backtest", type="primary")

if run_clicked:
    try:
        with st.spinner("Fetching data and running backtest..."):
            data = fetch_prices(ticker, str(start), str(end))
            strategy_cls = STRATEGIES[strategy_key]
            bt = Backtest(data, strategy_cls, cash=cash, commission=commission)
            stats = bt.run(**params)
    except ValueError as exc:
        st.error(str(exc))
    else:
        col1, col2 = st.columns([1, 2])
        with col1:
            st.subheader("Performance stats")
            st.dataframe(stats.to_frame(name="value"), use_container_width=True)
        with col2:
            st.subheader("Trades")
            st.dataframe(stats["_trades"], use_container_width=True)

        st.subheader("Equity curve & signals")
        plot_path = Path(__file__).resolve().parent.parent / "data" / "dashboard_plot.html"
        bt.plot(filename=str(plot_path), open_browser=False)
        components.html(plot_path.read_text(), height=800, scrolling=True)
else:
    st.info("Configure parameters in the sidebar and click **Run backtest**.")
