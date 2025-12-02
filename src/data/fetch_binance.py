import pandas as pd
from binance.client import Client
import os
from datetime import datetime

API_KEY = "YOUR_BINANCE_API_KEY"
API_SECRET = "YOUR_BINANCE_SECRET_KEY"
client = Client(API_KEY, API_SECRET)

def fetch_binance_data(symbol="BTCUSDT", interval="1d", start_str="2017-01-01"):
    klines = client.get_historical_klines(symbol, interval, start_str)
    df = pd.DataFrame(klines, columns=[
        "Open time", "Open", "High", "Low", "Close", "Volume",
        "Close time", "Quote asset volume", "Trades", "Taker buy base", "Taker buy quote", "Ignore"
    ])
    df["Date"] = pd.to_datetime(df["Open time"], unit='ms')
    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]].astype(float, errors="ignore")
    df["Close"] = df["Close"].astype(float)
    return df

def save_binance_csv():
    os.makedirs("data/raw", exist_ok=True)
    btc = fetch_binance_data("BTCUSDT", "1d")
    eth = fetch_binance_data("ETHUSDT", "1d")
    btc.to_csv("data/raw/BTCUSDT.csv", index=False)
    eth.to_csv("data/raw/ETHUSDT.csv", index=False)
    print("✅ Binance data saved to data/raw/")

if __name__ == "__main__":
    save_binance_csv()
