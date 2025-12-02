project_root/
│
├── data/
│   ├── raw/          # 原始資料 (csv)
│   └── processed/    # 處理後資料
│
├── src/
│   ├── data/
│   │   ├── fetch_binance.py
│   │   ├── fetch_yahoo_fred.py
│   │   └── merge_process.py
│   └── db/
│       └── build_database.py
│
├── database/
│   └── crypto_macro.db
│
├── environment.yml
└── run_all.py
