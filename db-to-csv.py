#!/usr/bin/env python

import sqlite3
import pandas as pd
import sys
from pathlib import Path

DB_PATH = "fake-data.db"
OUTPUT_DIR = Path("db csv")
OUTPUT_DIR.mkdir(exist_ok=True)

def main():
    conn = sqlite3.connect(DB_PATH)

    # Get all table names
    tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'", conn)

    for table_name in tables['name']:
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
        csv_path = OUTPUT_DIR / f"{table_name}.csv"
        df.to_csv(csv_path, index=False)
        print(f"Exported {table_name} → {csv_path}")

    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())