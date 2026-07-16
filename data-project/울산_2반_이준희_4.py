"""
프로그램 명: [실습 4] 시각화 4종 · 통계 검정 · sklearn Pipeline

작성 목적: 실습 3에서 IQR로 정제한 sales_100k.csv 산출물을 이어받아
         (본 파일에서도 동일 IQR 로직을 재적용하여 정제된 DataFrame을 만든 뒤)
         1) 2x2 서브플롯으로 EDA 시각화 4종 (히스토그램+KDE / 박스플롯 / 월별 라인 / 상관 히트맵)
         2) t-test (지역 간 매출 차이) + 카이제곱 (지역x카테고리 독립성) 검정
         3) sklearn Pipeline(ColumnTransformer + 모델) 구성, 학습·평가·joblib 저장
         4) Plotly Express 인터랙티브 차트를 HTML로 저장

작성일 : 2026-07-16

작성자 : 이준희

변경내역 :
    - 2026-07-16 v1.0 최초 작성
    - 2026-07-16 v1.1 Pipeline에 predict() 명시 호출 추가, EDA/Plotly 단계에 예외 처리 보강
    - 2026-07-16 v1.2 실습3 IQR 정제 로직 추가 반영 (실습3->4 연계)

"""

from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns
from scipy import stats
from scipy.stats import chi2_contingency
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CSV_PATH = "sales_100k.csv"

# 한글 폰트 깨짐 방지 (Windows: Malgun Gothic, Mac: AppleGothic, Linux: NanumGothic)
plt.rcParams["font.family"] = "AppleGothic"
plt.rcParams["axes.unicode_minus"] = False


def load_data(path: str) -> pd.DataFrame:
    """CSV 로딩. 실패 시 예외를 명확히 전달."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"'{path}' 파일을 찾을 수 없습니다.")
    return pd.read_csv(p)


def clean_with_iqr(df: pd.DataFrame, amount_col: str = "amount") -> pd.DataFrame:
    """실습 3과 동일한 IQR 기준으로 이상치를 제거한다 (실습3 -> 실습4 연계).

    실습 3에서 만든 정제 로직을 실습 4에서도 그대로 적용해, 이후 모든 분석
    (시각화·통계 검정·ML Pipeline·Plotly)이 정제된 데이터를 기반으로 이뤄지게 한다.
    """
    q1 = df[amount_col].quantile(0.25)
    q3 = df[amount_col].quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr

    before = len(df)
    df_clean = df[df[amount_col].between(lo, hi)].copy()
    after = len(df_clean)
    print(f"[실습3 연계] IQR 정제: {before}행 -> {after}행 (이상치 {before - after}건 제거)")
    return df_clean


# ---------------------------------------------------------------------------
# 1) EDA 시각화 4종 (2x2 서브플롯)
# ---------------------------------------------------------------------------
def plot_eda_grid(df: pd.DataFrame, out_path: str = "eda_charts.png") -> None:
    """히스토그램+KDE / 박스플롯 / 월별 라인 / 상관 히트맵을 한 figure에 출력."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    # (0,0) 히스토그램 + KDE
    sns.histplot(data=df, x="amount", kde=True, ax=axes[0, 0])
    axes[0, 0].set_title("매출 분포")

    # (0,1) 박스플롯 (지역별)
    sns.boxplot(data=df, x="region", y="amount", ax=axes[0, 1])
    axes[0, 1].set_title("지역별 매출 분포")

    # (1,0) 월별 라인 차트
    date_col = "order_date" if "order_date" in df.columns else "date"
    if date_col in df.columns:
        tmp = df.copy()
        tmp[date_col] = pd.to_datetime(tmp[date_col])
        monthly = tmp.groupby(tmp[date_col].dt.month)["amount"].sum()
        axes[1, 0].plot(monthly.index, monthly.values, marker="o")
        axes[1, 0].set_title("월별 매출 추이")
    else:
        axes[1, 0].set_title("날짜 컬럼 없음 - 스킵")

    # (1,1) 상관 히트맵
    corr = df.select_dtypes("number").corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", ax=axes[1, 1])
    axes[1, 1].set_title("수치형 변수 상관관계")

    plt.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"[저장 완료] {out_path}")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2) 통계 검정 — t-test + 카이제곱
# ---------------------------------------------------------------------------
def run_ttest(df: pd.DataFrame, group_col: str, value_col: str,
              group_a: str, group_b: str) -> None:
    """두 그룹 간 평균 차이를 t-test로 검정하고 결과를 해석한다."""
    a = df.loc[df[group_col] == group_a, value_col].dropna()
    b = df.loc[df[group_col] == group_b, value_col].dropna()
    if a.empty or b.empty:
        raise ValueError(f"{group_a} 또는 {group_b} 그룹에 데이터가 없습니다.")

    t_stat, p_value = stats.ttest_ind(a, b)
    print(f"\n=== t-test: {group_a} vs {group_b} ({value_col}) ===")
    print(f"t={t_stat:.3f}, p={p_value:.4f}")
    verdict = "통계적으로 유의미한 차이 있음" if p_value < 0.05 else "차이 없음 (우연일 수 있음)"
    print(f"해석 (alpha=0.05): {verdict}")


def run_chi2(df: pd.DataFrame, col_a: str, col_b: str) -> None:
    """두 범주형 변수의 독립성을 카이제곱 검정으로 확인한다."""
    ct = pd.crosstab(df[col_a], df[col_b])
    chi2, p_value, dof, _ = chi2_contingency(ct)
    print(f"\n=== 카이제곱: {col_a} x {col_b} ===")
    print(f"chi2={chi2:.3f}, dof={dof}, p={p_value:.4f}")
    verdict = "두 변수는 독립적이지 않음 (연관 있음)" if p_value < 0.05 else "두 변수는 독립적"
    print(f"해석 (alpha=0.05): {verdict}")


# ---------------------------------------------------------------------------
# 3) sklearn Pipeline 구성 + 저장
# ---------------------------------------------------------------------------
def build_and_train_pipeline(df: pd.DataFrame, num_cols: list, cat_cols: list,
                              target_col: str, model_path: str = "ridge_model.pkl") -> Pipeline:
    """전처리(ColumnTransformer) + 모델(Ridge)을 Pipeline으로 묶어 학습·평가·저장한다."""
    use_cols = num_cols + cat_cols + [target_col]
    df_ml = df[use_cols].dropna()  # 결측치가 있으면 fit()이 실패하므로 사전 제거

    X = df_ml[num_cols + cat_cols]
    y = df_ml[target_col]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    preproc = ColumnTransformer(
        [
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ]
    )
    model = Pipeline([("prep", preproc), ("reg", Ridge(alpha=1.0))])

    try:
        model.fit(X_train, y_train)
    except Exception as e:
        raise RuntimeError(f"모델 학습 중 오류 발생: {e}") from e

    y_pred = model.predict(X_test)          # Checkpoint 요구사항: fit -> predict -> score 순서 명시
    r2 = model.score(X_test, y_test)
    print(f"\n=== sklearn Pipeline 평가 ===")
    print(f"예측값 예시(상위 5개): {y_pred[:5].round(1)}")
    print(f"R2: {r2:.3f}")

    joblib.dump(model, model_path)
    print(f"[저장 완료] {model_path}")

    # 재로딩 확인
    loaded = joblib.load(model_path)
    print(f"재로딩 후 R2 재확인: {loaded.score(X_test, y_test):.3f}")
    return model


# ---------------------------------------------------------------------------
# 4) Plotly 인터랙티브 차트 저장
# ---------------------------------------------------------------------------
def save_plotly_chart(df: pd.DataFrame, out_path: str = "revenue_chart.html") -> None:
    """지역·카테고리별 총매출을 Plotly Express 막대 차트로 만들고 HTML로 저장."""
    summary = df.groupby(["region", "category"], as_index=False)["amount"].sum()
    fig = px.bar(
        summary, x="region", y="amount", color="category",
        title="지역·카테고리별 총매출", barmode="group",
    )
    fig.write_html(out_path)
    print(f"[저장 완료] {out_path}")


def main():
    try:
        df_raw = load_data(CSV_PATH)
    except FileNotFoundError as e:
        print(f"[오류] {e}")
        return

    df = clean_with_iqr(df_raw)  # 실습3 산출물(정제된 DataFrame)을 이어받아 이후 모든 분석에 사용

    try:
        plot_eda_grid(df)
    except (KeyError, ValueError) as e:
        print(f"[시각화 오류] 컬럼명을 확인하세요: {e}")

    # 아래 그룹명/컬럼명은 실제 데이터에 맞게 수정하세요.
    try:
        run_ttest(df, group_col="region", value_col="amount",
                  group_a="서울", group_b="부산")
        run_chi2(df, col_a="region", col_b="category")
    except (ValueError, KeyError) as e:
        print(f"[통계 검정 오류] {e}")

    try:
        build_and_train_pipeline(
            df,
            num_cols=["quantity", "unit_price", "customer_age"],
            cat_cols=["region", "category", "payment_method"],
            target_col="amount",
        )
    except (KeyError, RuntimeError) as e:
        print(f"[Pipeline 오류] {e}")

    try:
        save_plotly_chart(df)
    except (KeyError, ValueError) as e:
        print(f"[Plotly 오류] 컬럼명을 확인하세요: {e}")


if __name__ == "__main__":
    main()