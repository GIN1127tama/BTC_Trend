import pandas as pd
import os

def merge_data():
    os.makedirs("data/processed", exist_ok=True)

    btc = pd.read_csv("data/raw/BTCUSDT.csv", parse_dates=["Date"])
    macro = pd.read_csv("data/raw/macro_assets.csv", parse_dates=["Date"])

    # 清理空值與重複日期
    btc = btc.dropna(subset=["Date"]).sort_values("Date")
    macro = macro.dropna(subset=["Date"]).sort_values("Date")
    macro = macro[~macro["Date"].duplicated(keep="first")]

    merged = pd.merge(btc, macro, how="left", on="Date")

    # 將所有數值欄位轉成 float，出錯的轉成 NaN
    for col in merged.columns:
        if col not in ["Date"]:
            merged[col] = pd.to_numeric(merged[col], errors="coerce")

    # 建立 BTC 報酬
    merged["BTC_Return"] = merged["Close"].pct_change() * 100

    # 建立簡單情緒指標（只取有數值的欄位）
    sentiment_cols = [c for c in ["VIX", "DXY", "US10Y"] if c in merged.columns]
    if sentiment_cols:
        # dropna 以免全 NaN 導致 std=0
        z = merged[sentiment_cols].apply(
            lambda x: (x - x.mean()) / x.std() if x.std() != 0 else 0
        )
        merged["Sentiment_Index"] = z.mean(axis=1)
    else:
        merged["Sentiment_Index"] = None

    merged.to_csv("data/processed/merged.csv", index=False)
    print("✅ Processed dataset saved to data/processed/merged.csv")

if __name__ == "__main__":
    merge_data()
