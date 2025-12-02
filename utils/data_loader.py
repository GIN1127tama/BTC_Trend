import os
import sqlite3
import pandas as pd

# -------------------------------------------------
# 📦 通用資料載入模組
# -------------------------------------------------

def get_project_root():
    """
    自動定位專案根目錄（不論從哪個子資料夾執行都能正確找到路徑）
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(current_dir, ".."))


def load_data(source: str = "db"):
    """
    載入加密貨幣與總經資料。
    參數:
        source: "db" → 從 SQLite 載入
                 "csv" → 從 merged.csv 載入
    回傳:
        pandas DataFrame，index 為 Date
    """
    root = get_project_root()
    db_path = os.path.join(root, "database", "crypto_macro.db")
    csv_path = os.path.join(root, "data", "processed", "merged.csv")

    if source == "db":
        if not os.path.exists(db_path):
            raise FileNotFoundError(f"❌ 找不到資料庫檔案: {db_path}")
        conn = sqlite3.connect(db_path)
        try:
            df = pd.read_sql("SELECT * FROM crypto_macro ORDER BY Date", conn, parse_dates=["Date"])
        finally:
            conn.close()
    elif source == "csv":
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"❌ 找不到 CSV 檔案: {csv_path}")
        df = pd.read_csv(csv_path, parse_dates=["Date"])
    else:
        raise ValueError("❌ source 參數必須為 'db' 或 'csv'")

    # 設定時間索引並排序
    df = df.dropna(subset=["Date"])
    df = df.sort_values("Date")
    df.set_index("Date", inplace=True)

    print(f"✅ Loaded data from {source.upper()} — shape: {df.shape}")
    return df


if __name__ == "__main__":
    # 測試讀取
    df = load_data(source="db") if os.path.exists("../database/crypto_macro.db") else load_data(source="csv")
    print(df.head())
