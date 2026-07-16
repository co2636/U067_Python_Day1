import pandas as pd
import polars as pl

from src.load_data import load_data

def explore_data(df_pd: pd.DataFrame, df_pl: pl.DataFrame) -> None: # 데이터 구조·결측치·기초통계 출력
    print("=== Pandas Info ===")
    print(df_pd.info())
    print(f"\n=== 결측치 개수 (Pandas) ===\n{df_pd.isnull().sum()}")
    print(f"\n=== 기초 통계 (Pandas) ===\n{df_pd.describe()}")

def clean_data(df_pd: pd.DataFrame) -> pd.DataFrame: # 결측치 제거 후 정제된 DataFrame 반환
    df_clean = df_pd.dropna()
    print(f"결측치 제거 후: {len(df_clean)}행 (제거 전: {len(df_pd)}행)")
    return df_clean

def save_clean_data(df: pd.DataFrame, filepath: str) -> None: # 정제 데이터를 Parquet과 CSV로 저장
    df.to_parquet(filepath, index=False)
    csv_path = filepath.rsplit(".", 1)[0] + ".csv"
    df.to_csv(csv_path, index=False)
    print(f"정제 데이터 저장: {filepath}, {csv_path}")

if __name__ == "__main__":
    df_pd, df_pl = load_data()
    explore_data(df_pd, df_pl)
    df_clean = clean_data(df_pd)
    save_clean_data(df_clean, "data/cleaned.parquet")