# src/data/fetch_yahoo_fred.py
<<<<<<< HEAD

import os
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import yfinance as yf
from pandas_datareader import data as pdr


# --------------------
# 基本設定
# --------------------

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = "2017-01-01"
END_DATE = datetime.today().strftime("%Y-%m-%d")


# --------------------
# 1. 從 Yahoo 抓資產價格
# --------------------

def fetch_yahoo_macro(start=START_DATE, end=END_DATE) -> pd.DataFrame:
    """
    從 yfinance 抓 VIX, DXY, US10Y, SP500, GOLD, OIL
    回傳日頻 DataFrame，index = Date
    """
    # 你之前用的 ticker 如果不同，再改成你原本的
    yahoo_tickers = {
        "VIX": "^VIX",
        "DXY": "DX-Y.NYB",      # 美元指數，有時會取不到，可換 UUP or ^DXY
        "US10Y": "^TNX",        # 10Y yield * 10
        "SP500": "^GSPC",
        "GOLD": "GC=F",
        "OIL": "CL=F",
    }

    all_df = []

    for col_name, ticker in yahoo_tickers.items():
        print(f"[Yahoo] Fetching {col_name} ({ticker}) ...")
        data = yf.download(ticker, start=start, end=end)

        if data.empty:
            print(f"[WARN] No data for {ticker}, skip.")
            continue

        # 使用 Adj Close 做指數水準
        series = data["Adj Close"].rename(col_name)
        all_df.append(series)

    if not all_df:
        raise RuntimeError("No Yahoo data downloaded.")

    df_yahoo = pd.concat(all_df, axis=1)
    df_yahoo.index.name = "Date"
    df_yahoo = df_yahoo.sort_index()

    # 把 TNX 除以 10 變成真正的 yield (百分點)
    if "US10Y" in df_yahoo.columns:
        df_yahoo["US10Y"] = df_yahoo["US10Y"] / 10.0

    return df_yahoo


# --------------------
# 2. 從 FRED 抓總經指標
# --------------------

def fetch_fred_macro(start=START_DATE, end=END_DATE) -> pd.DataFrame:
    """
    從 FRED 抓：
    - CPI (CPIAUCSL)
    - 5y breakeven inflation (T5YIFR)
    - Fed Funds Effective Rate (FEDFUNDS)
    - （選配）你之後可加 Fed Funds Futures / OIS

    回傳日頻 DataFrame（會做 forward-fill）
    """

    fred_series = {
        "CPI_Actual": "CPIAUCSL",    # CPI, monthly
        "BEI_5Y": "T5YIFR",          # 5y breakeven inflation, daily
        "FEDFUNDS_Actual": "FEDFUNDS",  # Effective Fed Funds Rate, daily
        # TODO: 這裡可以之後補上 Fed Funds Futures / OIS 對應的 FRED ID
        # "FF_FUTURES": "xxxxx",
    }

    all_df = []

    for col_name, series_id in fred_series.items():
        print(f"[FRED] Fetching {col_name} ({series_id}) ...")
        try:
            s = pdr.DataReader(series_id, "fred", start, end)
        except Exception as e:
            print(f"[WARN] FRED fetch failed for {series_id}: {e}")
            continue

        s = s.rename(columns={series_id: col_name})
        all_df.append(s)

    if not all_df:
        raise RuntimeError("No FRED data downloaded.")

    df_fred = pd.concat(all_df, axis=1)
    df_fred.index.name = "Date"
    df_fred = df_fred.sort_index()

    # CPI 是月資料，其他是日資料，所以最後用 ffill 調成日頻
    df_fred = df_fred.resample("D").ffill()

    return df_fred


# --------------------
# 3. 合併 Yahoo + FRED，存成 raw CSV
# --------------------

def main():
    print("=== Fetch macro data from Yahoo ===")
    df_yahoo = fetch_yahoo_macro()

    print("=== Fetch macro data from FRED ===")
    df_fred = fetch_fred_macro()

    print("=== Merge Yahoo + FRED ===")
    # 用 inner join 只保留都有資料的日期；若希望保留所有日子可以改 outer
    df_macro = df_yahoo.join(df_fred, how="inner")

    df_macro = df_macro.reset_index()
    df_macro.to_csv(RAW_DIR / "macro_assets.csv", index=False, float_format="%.6f")

    print(f"[DONE] Saved macro_assets.csv to {RAW_DIR.resolve()}")
    print(df_macro.head())


if __name__ == "__main__":
    main()
=======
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
>>>>>>> 55c6c1bb9b1f8a1320cb5bf77442a2be54a8bc85
