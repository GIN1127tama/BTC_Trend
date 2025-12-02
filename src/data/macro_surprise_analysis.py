# src/analysis/macro_surprise_analysis.py

import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from statsmodels.tsa.api import VAR
from statsmodels.tsa.stattools import grangercausalitytests

DB_PATH = "database/crypto_macro.db"
TABLE_NAME = "crypto_macro"   # 你 build_database.py 裡的表名，如果不同再改


# ====================
# 1. 讀 DB 的 merged data
# ====================

def load_data_from_db() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    query = f"SELECT * FROM {TABLE_NAME} ORDER BY Date"
    df = pd.read_sql(query, conn, parse_dates=["Date"])
    conn.close()

    df = df.sort_values("Date").reset_index(drop=True)
    return df


# ====================
# 2. 建 Surprise 變數
# ====================
def add_cpi_surprise(df: pd.DataFrame) -> pd.DataFrame:
    """
    CPI_Surprise = CPI_Actual - BEI_Expected
    目前先用 5Y breakeven (BEI_5Y) 當作市場對通膨的預期。
    後續如果有更精細的 model / survey，可以直接替換這一段。
    """
    if {"CPI_Actual", "BEI_5Y"}.issubset(df.columns):
        df["CPI_Expected"] = df["BEI_5Y"]          # proxy for expectation
        df["CPI_Surprise"] = df["CPI_Actual"] - df["CPI_Expected"]
        print("[INFO] CPI_Surprise constructed using BEI_5Y as expectation.")
    else:
        print("[WARN] CPI_Actual / BEI_5Y not in DB, skip CPI_Surprise.")
    return df


def add_fomc_surprise(df: pd.DataFrame) -> pd.DataFrame:
    """
    FOMC_Surprise = FEDFUNDS_Actual - FEDFUNDS_Expected

    暫時用「前一天的 FEDFUNDS_Actual」當預期值：
    FEDFUNDS_Expected_t = FEDFUNDS_Actual_{t-1}

    未來如果你有 Fed Funds Futures / OIS，就可以在這裡改成
    以 futures implied rate 或其它 model 為預期。
    """
    if "FEDFUNDS_Actual" in df.columns:
        df = df.sort_values("Date").reset_index(drop=True)
        df["FEDFUNDS_Expected"] = df["FEDFUNDS_Actual"].shift(1)
        df["FOMC_Surprise"] = df["FEDFUNDS_Actual"] - df["FEDFUNDS_Expected"]
        print("[INFO] FOMC_Surprise constructed using lagged FEDFUNDS as expectation.")
    else:
        print("[WARN] FEDFUNDS_Actual not in DB, skip FOMC_Surprise.")
    return df


def add_sentiment_surprise(df: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    """
    Sentiment_Surprise = Sentiment_Index - rolling mean(Sentiment_Index, window)
    這個只用你現有的 Sentiment_Index 就能算。
    """
    if "Sentiment_Index" not in df.columns:
        raise ValueError("Sentiment_Index not in data, cannot build Sentiment_Surprise.")
    roll_mean = df["Sentiment_Index"].rolling(window=window, min_periods=5).mean()
    df["Sentiment_Surprise"] = df["Sentiment_Index"] - roll_mean
    print("[INFO] Sentiment_Surprise constructed.")
    return df


# ====================
# 3. VAR + Granger
# ====================

def run_var_and_granger(df: pd.DataFrame, maxlags: int = 2, label: str = ""):
    """
    對 (BTC_Return, Sentiment_Index) 做 VAR + Granger
    label 只是印出是 2017–2022 還是 2022–2025。
    """
    sub = df[["BTC_Return", "Sentiment_Index"]].dropna()

    print(f"\n===== VAR + Granger: {label} =====")
    print(f"[INFO] Sample size: {len(sub)}")

    # VAR
    model = VAR(sub)
    var_res = model.fit(maxlags)
    print("\n--- VAR Summary ---")
    print(var_res.summary())

    # Granger: Sentiment -> BTC
    print("\n--- Granger: Sentiment_Index causes BTC_Return ---")
    grangercausalitytests(sub[["BTC_Return", "Sentiment_Index"]], maxlag=maxlags, verbose=True)

    # Granger: BTC -> Sentiment
    print("\n--- Granger: BTC_Return causes Sentiment_Index ---")
    grangercausalitytests(sub[["Sentiment_Index", "BTC_Return"]], maxlag=maxlags, verbose=True)

    return var_res


# ====================
# 4. Event Study 工具
# ====================

def build_event_window_returns(df: pd.DataFrame,
                               event_dates,
                               window: int = 3,
                               ret_col: str = "BTC_Return") -> pd.DataFrame:
    """
    產生 event study 矩陣：
    index = rel_day (-window ~ +window)
    columns = event_0, event_1, ...

    df: 需包含 Date, ret_col
    event_dates: list of 'YYYY-MM-DD' 或 datetime
    """
    d = df.copy().sort_values("Date")
    d.set_index("Date", inplace=True)

    events = [pd.to_datetime(e).normalize() for e in event_dates]

    mats = []
    for ed in events:
        start = ed - pd.Timedelta(days=window)
        end = ed + pd.Timedelta(days=window)
        sub = d.loc[start:end, [ret_col]].copy()

        if len(sub) < 2 * window + 1:
            continue

        sub = sub.reset_index()
        sub["rel_day"] = (sub["Date"] - ed).dt.days
        sub = sub.set_index("rel_day")[ret_col]
        mats.append(sub)

    if not mats:
        raise ValueError("No valid events for given window.")

    mat = pd.concat(mats, axis=1)
    mat.columns = [f"event_{i}" for i in range(mat.shape[1])]
    return mat


def plot_event_study(mat: pd.DataFrame, title: str):
    avg = mat.mean(axis=1)
    std = mat.std(axis=1)
    n = mat.shape[1]
    se = std / np.sqrt(n)

    plt.figure(figsize=(7, 4))
    plt.axhline(0, linestyle="--")
    plt.plot(avg.index, avg.values, marker="o", label="Average BTC Return")
    plt.fill_between(avg.index, avg.values - se, avg.values + se, alpha=0.3, label="±1 SE")
    plt.xlabel("Days relative to event")
    plt.ylabel("BTC_Return")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.show()


# ====================
# 5. main: 串起來
# ====================

def main():
    # 1) 從 DB 抓資料
    df = load_data_from_db()

    # 2) 建驚奇變數
    df = add_cpi_surprise(df)
    df = add_fomc_surprise(df)
    df = add_sentiment_surprise(df, window=30)

    # 3) 分兩個時期跑 VAR + Granger
    df_1 = df[(df["Date"] >= "2017-01-01") & (df["Date"] <= "2022-12-31")].copy()
    df_2 = df[(df["Date"] >= "2022-01-01") & (df["Date"] <= "2025-12-31")].copy()

    run_var_and_granger(df_1, maxlags=2, label="2017–2022")
    run_var_and_granger(df_2, maxlags=1, label="2022–2025")

    # 4) Event study demo（你可以後面換成真正的 CPI/FOMC 公布日）
    cpi_event_dates = [
        "2022-01-12",
        "2022-02-10",
        # TODO: 把真正的 CPI 公布日補進來
    ]
    cpi_mat = build_event_window_returns(df, cpi_event_dates, window=3, ret_col="BTC_Return")
    plot_event_study(cpi_mat, title="BTC Return around CPI releases")

    fomc_event_dates = [
        "2022-03-16",
        "2022-05-04",
        # TODO: 把真正的 FOMC 會議日補進來
    ]
    fomc_mat = build_event_window_returns(df, fomc_event_dates, window=3, ret_col="BTC_Return")
    plot_event_study(fomc_mat, title="BTC Return around FOMC meetings")


if __name__ == "__main__":
    main()
