"""
전체 분석 파이프라인 실행 + 리포트 생성
실행: python generate_report.py
"""
import subprocess # 다른 Python 스크립트(eda.py, visualize.py, train.py)를 실행하기 위함
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import ttest_ind

def run_step(cmd: list[str], description: str) -> bool: # 주어진 명령어를 실행하고 성공/실패 반환
    print(f"\n=== {description} ===")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout[:500])
    if result.returncode != 0:
        print(f"[실패] {description}")
        print(result.stderr[:300])
        return False
    print(f"[성공] {description}")
    return True

def generate_report(): # 전체 분석 결과(기초통계 + t-test + ML 성능)를 report.md로 자동 생성
    df = pd.read_parquet("data/cleaned.parquet")
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    desc = df[numeric_cols].describe()
    corr = df[numeric_cols].corr()

    target_col = "income"
    value_col = "hours-per-week"
    
    report = f"""# 데이터 분석 리포트

## 데이터셋 정보
- 파일: data/cleaned.parquet
- 행 수: {len(df)}
- 컬럼 수: {len(df.columns)}
- Target 컬럼: {target_col}

## 기초 통계
{desc.to_string()}

## 상관계수 행렬
{corr.to_string()}

## t-test 결과 (두 그룹 비교)
"""
    try:
        group_labels = df[target_col].unique()
        if len(group_labels) >= 2:
            g1 = df[df[target_col] == group_labels[0]][value_col].dropna()
            g2 = df[df[target_col] == group_labels[1]][value_col].dropna()
            stat, p_value = ttest_ind(g1, g2, equal_var=False)
            report += f"""- 비교 대상: {target_col} ({group_labels[0]} vs {group_labels[1]})
- 측정 컬럼: {value_col}
- t-statistic: {stat:.4f}
- p-value: {p_value:.4f}
- 결론: {"유의미한 차이 있음" if p_value < 0.05 else "유의미한 차이 없음"} (p={'<' if p_value < 0.05 else '>='} 0.05)
"""
    except Exception as e:
        report += f"- t-test 오류: {e}\n"
    
    report += "\n## ML 모델 성능\n"
    pipeline_file = Path("models/pipeline.joblib")
    if pipeline_file.exists():
        acc_path = Path("models/accuracy.txt")
        if acc_path.exists():
            acc = acc_path.read_text().strip()
            report += f"{acc}\n"
        report += "- 모델 파일: models/pipeline.joblib\n"
    else:
        report += "- 모델 파일 없음\n"
    
    with open("report.md", "w", encoding="utf-8") as f:
        f.write(report)
    print("report.md 생성 완료!")

if __name__ == "__main__":
    steps = [
        (["python", "-m", "src.eda"], "1/3 EDA"),
        (["python", "-m", "src.visualize"], "2/3 시각화"),
        (["python", "-m", "src.train"], "3/3 ML 학습"),
    ]

    for cmd, desc in steps:
        if not run_step(cmd, desc):
            sys.exit(1)
    
    generate_report()
    print("\n전체 파이프라인 완료! report.md 를 확인하세요.")