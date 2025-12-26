# backtest/strategy_ma_crossover.py

import pandas as pd

def compute_ma_crossover_signals(
    prices: pd.Series,
    fast_window: int = 50,
    slow_window: int = 200,
) -> pd.DataFrame:
    """
    Given a price series (Adj Close), return a DataFrame with:
    - price
    - fast_ma
    - slow_ma
    - position (1 for long, 0 for flat)
    """
    df = pd.DataFrame(index=prices.index)
    df["price"] = prices

    df["fast_ma"] = prices.rolling(window=fast_window, min_periods=1).mean()
    df["slow_ma"] = prices.rolling(window=slow_window, min_periods=1).mean()

    # Basic rule: long when fast_ma > slow_ma, else flat
    df["raw_signal"] = (df["fast_ma"] > df["slow_ma"]).astype(int)

    # Position is the same as raw_signal, but you could later add filtering
    df["position"] = df["raw_signal"]

    return df
