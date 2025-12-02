import os
import subprocess

def run(cmd):
    print(f"\n▶ {cmd}")
    os.system(cmd)

if __name__ == "__main__":
    run("python src/data/fetch_binance.py")
    run("python src/data/fetch_yahoo_fred.py")
    run("python src/data/merge_process.py")
    run("python src/db/build_database.py")
    run("python src/data/macro_surprise_analysis.py")
    print("\n🎯 All data fetched and database built successfully!")
# run_all.py
