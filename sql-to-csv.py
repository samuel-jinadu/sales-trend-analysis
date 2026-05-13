#!/usr/bin/env python

import sqlite3
from pathlib import Path
import os
import pandas as pd
import sys
import shutil

SQLFOLDERPATH = Path("sql")
CSVFOLDERPATH = Path("sql csv")
DBFILEPATH = "fake-data.db"

def query_to_df(path, conn):
    with open(path, 'r') as f:
        query = f.read()
        return pd.read_sql(query, conn)


def main():
    if CSVFOLDERPATH.exists():
        shutil.rmtree(CSVFOLDERPATH)
    CSVFOLDERPATH.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DBFILEPATH) as conn:
        for sql_filepath in SQLFOLDERPATH.glob("*.sql"):
            df = query_to_df(sql_filepath, conn)
            output = CSVFOLDERPATH / (sql_filepath.stem + ".csv")
            df.to_csv(output, index=False)
        return 0

if __name__ == "__main__":
    sys.exit(main())