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
<<<<<<< HEAD
    run("python src/data/macro_surprise_analysis.py")
    print("\n🎯 All data fetched and database built successfully!")
# run_all.py
=======
    print("\n🎯 All data fetched and database built successfully!")
>>>>>>> 55c6c1bb9b1f8a1320cb5bf77442a2be54a8bc85
