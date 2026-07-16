"""
프로그램 명: [실습 3] Pandas EDA · Polars Lazy · DuckDB SQL 비교

작성 목적: sales_100k.csv 집계를 Pandas·Polars·DuckDB로 
         각각 구현하고 문법과 실행 성능을 비교한다.

작성일 : 2026-07-16

작성자 : 이준희

실습 내용 :
    1) Pandas EDA 기초 탐색 + 이상치 처리
    2) Pandas groupby named aggregation
    3) Polars Lazy API로 동일 집계 작성
    4) DuckDB SQL + 세 도구 성능 비교

"""

import timeit
from pathlib import Path

import pandas as pd
import polars as pl
import duckdb

CSV_PATH = "sales_100k.csv"
N_TIMEIT_RUNS = 5  # 세 도구 모두 동일 반복 횟수를 사용해야 공정 비교 (감점 포인트!)


def load_data(path: str) -> pd.DataFrame:
    """CSV를 로딩한다. 파일이 없으면 명확한 에러 메시지와 함께 예외를 발생시킨다."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(
            f"'{path}' 파일을 찾을 수 없습니다. 실습 자료 폴더를 확인하세요."
        )
    try:
        return pd.read_csv(p)
    except Exception as e:
        raise RuntimeError(f"CSV 로딩 중 오류 발생: {e}") from e


# ---------------------------------------------------------------------------
# 1) Pandas EDA + IQR 이상치 제거
# ---------------------------------------------------------------------------
def pandas_eda_and_clean(df: pd.DataFrame, amount_col: str = "amount") -> tuple[pd.DataFrame, float, float]:
    """기초 EDA 출력 후 IQR 기준으로 이상치를 제거한 DataFrame과 (lo, hi) 경계값을 반환한다."""
    print("=== df.info() ===")
    df.info()
    print("\n=== 결측치 (isnull().sum()) ===")
    print(df.isnull().sum())

    if amount_col not in df.columns:
        raise KeyError(f"'{amount_col}' 컬럼이 데이터에 없습니다.")

    q1 = df[amount_col].quantile(0.25)
    q3 = df[amount_col].quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr

    before = len(df)
    df_clean = df[df[amount_col].between(lo, hi)].copy()
    after = len(df_clean)

    print(f"\nIQR 범위: [{lo:.2f}, {hi:.2f}]")
    print(f"이상치 제거 전 행 수: {before}, 제거 후 행 수: {after} (제거 {before - after}건)")
    return df_clean, lo, hi


# ---------------------------------------------------------------------------
# 2) Pandas groupby + named aggregation
# ---------------------------------------------------------------------------
def pandas_groupby_summary(df: pd.DataFrame) -> pd.DataFrame:
    """region·category별 total/mean/count를 named aggregation으로 계산 후 총매출 내림차순 정렬.

    dropna=False: Pandas groupby는 기본적으로 그룹 키(region/category)가 NaN인 행을
    통째로 제외한다. Polars/DuckDB는 NaN(null)도 하나의 그룹으로 유지하므로,
    세 도구의 결과를 동일하게 맞추려면 dropna=False를 명시해야 한다.
    """
    result = (
        df.groupby(["region", "category"], dropna=False)
        .agg(
            total=("amount", "sum"),
            mean=("amount", "mean"),
            count=("amount", "count"),
        )
        .reset_index()
        .sort_values("total", ascending=False)
    )
    return result


# ---------------------------------------------------------------------------
# 3) Polars Lazy API로 동일 집계
# ---------------------------------------------------------------------------
def polars_lazy_summary(csv_path: str, lo: float, hi: float) -> pl.DataFrame:
    """scan_csv -> filter(IQR 범위) -> group_by -> agg -> sort -> collect 체인으로 동일 집계 수행.

    lo/hi: Pandas에서 계산한 IQR 하한/상한을 그대로 받아 동일한 이상치 기준을 적용한다.
    """
    result = (
        pl.scan_csv(csv_path)
        .filter(pl.col("amount").is_between(lo, hi))
        .group_by(["region", "category"])
        .agg(
            [
                pl.col("amount").sum().alias("total"),
                pl.col("amount").mean().alias("mean"),
                pl.col("amount").count().alias("count"),
            ]
        )
        .sort("total", descending=True)
        .collect()  # 여기서 실제 실행 (누락하면 감점)
    )
    return result


# ---------------------------------------------------------------------------
# 4) DuckDB SQL로 동일 집계 + 3개 도구 성능 비교
# ---------------------------------------------------------------------------
def duckdb_summary(csv_path: str, lo: float, hi: float) -> pd.DataFrame:
    """DuckDB SQL로 파일에 직접 쿼리하여 동일 집계를 수행한다.

    lo/hi: Pandas에서 계산한 IQR 하한/상한을 그대로 받아 동일한 이상치 기준을 적용한다.
    """
    query = f"""
        SELECT region, category,
               SUM(amount) AS total,
               AVG(amount) AS mean,
               COUNT(*)    AS count
        FROM '{csv_path}'
        WHERE amount BETWEEN {lo} AND {hi}
        GROUP BY region, category
        ORDER BY total DESC
    """
    return duckdb.sql(query).df()


def compare_performance(csv_path: str, lo: float, hi: float, number: int = N_TIMEIT_RUNS) -> None:
    """세 도구의 실행 시간을 동일 반복 횟수(number)로, 동일 IQR 필터를 적용해 비교한다."""

    def pandas_run():
        raw = pd.read_csv(csv_path)
        cleaned = raw[raw["amount"].between(lo, hi)]
        return pandas_groupby_summary(cleaned)

    t_pandas = timeit.timeit(pandas_run, number=number)
    t_polars = timeit.timeit(lambda: polars_lazy_summary(csv_path, lo, hi), number=number)
    t_duckdb = timeit.timeit(lambda: duckdb_summary(csv_path, lo, hi), number=number)

    print(f"\n=== 성능 비교 (반복 {number}회 평균) ===")
    print(f"Pandas : {t_pandas / number * 1000:.2f} ms")
    print(f"Polars : {t_polars / number * 1000:.2f} ms")
    print(f"DuckDB : {t_duckdb / number * 1000:.2f} ms")


def main():
    try:
        df = load_data(CSV_PATH)
    except (FileNotFoundError, RuntimeError) as e:
        print(f"[오류] {e}")
        return

    df_clean, lo, hi = pandas_eda_and_clean(df)

    # 원본 CSV는 그대로 두고, Polars/DuckDB에는 Pandas에서 구한 IQR 경계값(lo, hi)을
    # 필터 조건으로 전달해 세 도구가 "같은 이상치 기준"으로 집계하도록 맞춘다.
    print("\n=== Pandas groupby 결과 (전체) ===")
    print(pandas_groupby_summary(df_clean))

    print("\n=== Polars Lazy 결과 (전체) ===")
    print(polars_lazy_summary(CSV_PATH, lo, hi))

    print("\n=== DuckDB SQL 결과 (전체) ===")
    print(duckdb_summary(CSV_PATH, lo, hi))

    compare_performance(CSV_PATH, lo, hi)


if __name__ == "__main__":
    main()