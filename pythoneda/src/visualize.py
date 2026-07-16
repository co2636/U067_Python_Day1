# Seaborn: 통계 데이터 시각화 라이브러리 (정적 차트 — 확대/축소 불가)
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
# Plotly: 인터랙티브 차트 라이브러리 (확대/축소·hover 가능)
import plotly.express as px
import plotly.io as pio

def load_clean_data(filepath: str = "data/cleaned.parquet") -> pd.DataFrame: # Parquet 파일을 DataFrame으로 읽기
    return pd.read_parquet(filepath)

def plot_static_charts(df: pd.DataFrame, output_dir: str = "visualizations") -> None: # Seaborn: 히스토그램+박스플롯 PNG 저장

    import os
    os.makedirs(output_dir, exist_ok=True)
    
    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns.tolist()
    if len(numeric_cols) > 3:
        numeric_cols = numeric_cols[:3]

    for col in numeric_cols:
        plt.figure(figsize=(8, 4))
        sns.histplot(df[col], kde=True)
        plt.title(f"Distribution of {col}")
        plt.savefig(f"{output_dir}/hist_{col}.png", bbox_inches="tight")
        plt.close()

        if df[col].nunique() > 2:
            plt.figure(figsize=(8, 4))
            sns.boxplot(x=df[col])
            plt.title(f"Box Plot of {col}")
            plt.savefig(f"{output_dir}/box_{col}.png", bbox_inches="tight")
            plt.close()
    
    print(f"Seaborn 정적 차트 저장 완료: {output_dir}/")



pio.defaults.mathjax = None # 경량화: 수식 렌더러 비활성화

def plot_interactive_charts(df: pd.DataFrame, output_dir: str = "visualizations") -> None: # Plotly: scatter matrix + 히트맵 HTML/PNG 저장

    import os
    os.makedirs(output_dir, exist_ok=True)

    numeric_cols = df.select_dtypes(include=["float64", "int64"]).columns.tolist()

    fig_scatter = px.scatter_matrix(
        df, dimensions=numeric_cols[:4],
        title="Scatter Matrix",
        template="plotly_white"
    )

    fig_scatter.write_html(f"{output_dir}/scatter_matrix.html")
    
    try:
        fig_scatter.write_image(f"{output_dir}/scatter_matrix.png")
    except Exception as e:
        print(f"[경고] scatter_matrix.png 저장 실패: {e}")
    
    corr = df[numeric_cols].corr()
    
    fig_heat = px.imshow(
        corr, text_auto=".2f", aspect="auto",
        title="Correlation Heatmap",  
        template="plotly_white", color_continuous_scale="RdBu_r"
    )
    fig_heat.write_html(f"{output_dir}/heatmap.html")
    
    try:
        fig_heat.write_image(f"{output_dir}/heatmap.png")
    except Exception as e:
        print(f"[경고] heatmap.png 저장 실패: {e}")
        
    print(f"Plotly 인터랙티브 차트 저장 완료: {output_dir}/")

if __name__ == "__main__":
    df = load_clean_data()
    plot_static_charts(df)
    plot_interactive_charts(df)
    print("모든 시각화 완료!")