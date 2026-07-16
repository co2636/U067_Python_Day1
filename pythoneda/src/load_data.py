"""
프로그램명: Adult Census Income — 인구소득 데이터
작성일   : 2026-07-16
작성자   : 이준희
설명     : 
"""

import pandas as pd
import polars as pl

# C) Adult Census:
URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/adult/adult.data"
COLS = ["age", "workclass", "fnlwgt", "education", "education-num",
        "marital-status", "occupation", "relationship", "race", "sex",
        "capital-gain", "capital-loss", "hours-per-week", "native-country", "income"]

def load_data() -> tuple[pd.DataFrame, pl.DataFrame]:
    df_pd = pd.read_csv(URL, header=None, names=COLS, na_values="?", skipinitialspace=True)
    df_pl = pl.from_pandas(df_pd)
    return df_pd, df_pl

if __name__ == "__main__":
    df_pd, df_pl = load_data()
    print(f"Pandas shape: {df_pd.shape}")
    print(f"Polars shape: {df_pl.shape}")
    print(f"Pandas dtypes:\n{df_pd.dtypes}")
    print(f"\nPandas head(3):\n{df_pd.head(3)}")