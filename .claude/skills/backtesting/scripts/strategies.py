"""Default strategies for backtesting.py: SMA crossover and Bollinger Bands."""
import pandas as pd
from backtesting import Strategy
from backtesting.lib import crossover


def sma(values, n):
    return pd.Series(values).rolling(n).mean()


def bb_upper(values, n, n_std):
    s = pd.Series(values)
    mid = s.rolling(n).mean()
    std = s.rolling(n).std()
    return mid + n_std * std


def bb_mid(values, n, n_std=None):
    return pd.Series(values).rolling(n).mean()


def bb_lower(values, n, n_std):
    s = pd.Series(values)
    mid = s.rolling(n).mean()
    std = s.rolling(n).std()
    return mid - n_std * std


class SmaCross(Strategy):
    """Go long when the fast SMA crosses above the slow SMA, exit on the reverse cross."""

    fast = 10
    slow = 30

    def init(self):
        self.sma_fast = self.I(sma, self.data.Close, self.fast)
        self.sma_slow = self.I(sma, self.data.Close, self.slow)

    def next(self):
        if crossover(self.sma_fast, self.sma_slow):
            self.buy()
        elif crossover(self.sma_slow, self.sma_fast):
            self.position.close()


class BollingerBandStrategy(Strategy):
    """Mean-reversion: buy when price dips below the lower band, exit above the upper band."""

    n = 20
    n_std = 2

    def init(self):
        self.upper = self.I(bb_upper, self.data.Close, self.n, self.n_std)
        self.mid = self.I(bb_mid, self.data.Close, self.n)
        self.lower = self.I(bb_lower, self.data.Close, self.n, self.n_std)

    def next(self):
        price = self.data.Close[-1]
        if not self.position and price < self.lower[-1]:
            self.buy()
        elif self.position and price > self.upper[-1]:
            self.position.close()


STRATEGIES = {
    "sma": SmaCross,
    "bollinger": BollingerBandStrategy,
}
