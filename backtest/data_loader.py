# backtest/data_loader.py

import os
from datetime import datetime
import pandas as pd
import yfinance as yf

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)







def download_price_data(ticker, start, end=None, interval="1d", force_download=False):
    if end is None:
        end = None  # yfinance is fine with None

    filename_parts = [ticker, interval, start]
    if end is not None:
        filename_parts.append(str(end))
    filename = "_".join(filename_parts) + ".csv"

    path = os.path.join(DATA_DIR, filename)

    def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
        # Flatten MultiIndex columns (Price/Close/... with Ticker row)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # If Adj Close exists, create a Price column and reorder like the tutorial
        if "Adj Close" in df.columns:
            df["Price"] = df["Adj Close"]
            df = df[["Price", "Close", "High", "Low", "Open", "Volume"]]

        df.index.name = "Date"
        return df

    # 1) Try cache
    if os.path.exists(path) and not force_download:
        df = pd.read_csv(path, parse_dates=[0], index_col=0)
        df = _normalize_columns(df)
        return df

    # 2) Download from yfinance
    df = yf.download(
        ticker,
        start=start,
        end=end,
        interval=interval,
        auto_adjust=False,   # <-- key: restore old behavior & remove FutureWarning
        progress=False,
    )

    df = _normalize_columns(df)

    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(path)

    return df

