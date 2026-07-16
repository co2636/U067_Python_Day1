# compute_statistics: 기술통계(describe) + 상관계수(corr) 계산
import pandas as pd
# t-test: 두 그룹의 평균 차이가 통계적으로 유의미한지 검증
from scipy.stats import ttest_ind

def load_clean_data(filepath: str = "data/cleaned.parquet") -> pd.DataFrame: # Parquet 파일을 DataFrame으로 읽기
    return pd.read_parquet(filepath)

def compute_statistics(df: pd.DataFrame) -> dict: # 기술통계 + 상관계수 계산 및 출력
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns.tolist()
    desc = df[numeric_cols].describe()
    corr = df[numeric_cols].corr()
    print("=== 기술통계 ===\n", desc)
    print("\n=== 상관계수 ===\n", corr)
    return {"describe": desc, "correlation": corr}


def run_ttest(df: pd.DataFrame) -> float: # 두 그룹 간 t-test 수행 후 p-value 반환

# C) Census: 고소득(>50K) vs 저소득(<=50K) 그룹의 hours-per-week 비교
    group_a = df[df["income"] == ">50K"]["hours-per-week"].dropna()
    group_b = df[df["income"] == "<=50K"]["hours-per-week"].dropna()

    stat, p_value = ttest_ind(group_a, group_b, equal_var=False)
    print("\n=== t-test 결과 ===")
    print(f"t-statistic: {stat:.4f}")
    print(f"p-value: {p_value:.4f}")

    if p_value < 0.05:
        print("→ 두 그룹 간에 유의미한 차이가 있습니다 (p < 0.05)")
    else:
        print("→ 두 그룹 간에 유의미한 차이가 없습니다 (p >= 0.05)")
    
    print(f"그룹 A 평균: {group_a.mean():.2f}")
    print(f"그룹 B 평균: {group_b.mean():.2f}")
    return p_value

if __name__ == "__main__":
    df = load_clean_data()
    stats = compute_statistics(df)
    p_value = run_ttest(df)