import sqlite3
import pandas as pd
import os

def build_db(csv_path="data/processed/merged.csv", db_path="database/crypto_macro.db"):
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(db_path)
    df = pd.read_csv(csv_path)
    df.to_sql("crypto_macro", conn, if_exists="replace", index=False)
    conn.close()
    print("✅ Database created at:", db_path)

if __name__ == "__main__":
    build_db()
