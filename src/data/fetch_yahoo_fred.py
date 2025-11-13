# src/data/fetch_yahoo_fred.py
import yfinance as yf
import pandas as pd
import os

symbols = {
    "VIX": "^VIX",
    "DXY": "DX-Y.NYB",
    "US10Y": "^TNX",
    "SP500": "^GSPC",
    "GOLD": "GC=F",
    "OIL": "CL=F",
}

def fetch_yahoo_data(start="2017-01-01", end=None):
    os.makedirs("data/raw", exist_ok=True)
    frames = []

    for name, ticker in symbols.items():
        print(f"🔎 downloading {name} ({ticker}) ...")
        df = yf.download(ticker, start=start, end=end, progress=False)

        if df.empty:
            print(f"⚠️ {name} ({ticker}) got EMPTY dataframe, skip.")
            continue

        # 有些只有 Close 沒有 Adj Close
        if "Adj Close" in df.columns:
            series = df[["Adj Close"]].rename(columns={"Adj Close": name})
        else:
            series = df[["Close"]].rename(columns={"Close": name})

        frames.append(series)

    # 合併所有成功的
    merged = pd.concat(frames, axis=1)
    merged.reset_index(inplace=True)  # 把 Date 變成欄位
    merged.to_csv("data/raw/macro_assets.csv", index=False)
    print("✅ Yahoo macro data saved to data/raw/macro_assets.csv")

if __name__ == "__main__":
    fetch_yahoo_data()
