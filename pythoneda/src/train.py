# ML 파이프라인: 데이터 준비 → 학습 → 평가 → 저장
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score, classification_report
import joblib

def prepare_data(filepath: str = "data/cleaned.parquet"): # 데이터를 feature/target으로 분할 + train/test 분리
    df = pd.read_parquet(filepath)

    target_col = "income"

    le = LabelEncoder()
    y = le.fit_transform(df[target_col])
  
    exclude_cols = {target_col}
    feature_cols = df.select_dtypes(include=np.number).columns.tolist()
    feature_cols = [c for c in feature_cols if c not in exclude_cols]
    X = df[feature_cols].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(f"Train: {X_train.shape}, Test: {X_test.shape}")
    print(f"클래스: {le.classes_}")
    
    return X_train, X_test, y_train, y_test, le, feature_cols

def build_pipeline() -> Pipeline: # StandardScaler + LogisticRegression을 하나의 파이프라인으로 묶음
    return Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42))
    ])

def train_pipeline(pipeline: Pipeline, X_train, y_train) -> Pipeline: # 학습 실행
    pipeline.fit(X_train, y_train)
    print("파이프라인 학습 완료!")
    return pipeline

def evaluate_pipeline(pipeline: Pipeline, X_test, y_test, label_encoder): # 정확도 + F1-score + 상세 보고서 출력
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average="weighted")
    print(f"\n=== Test Accuracy: {acc:.4f} ===")
    print(f"F1-score: {f1:.4f}")
    print("\n=== Classification Report ===")
    print(classification_report(y_test, y_pred, target_names=label_encoder.classes_.astype(str)))
    return acc, f1

def save_accuracy(acc: float, f1: float, filepath: str = "models/accuracy.txt") -> None: # 정확도를 txt 파일로 저장 (generate_report에서 읽음)
    import os
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        f.write(f"- Accuracy: {acc:.4f}\n- F1-score (weighted): {f1:.4f}\n")
    print(f"정확도 저장: {filepath}")

def save_pipeline(pipeline, label_encoder, feature_cols, filepath: str = "models/pipeline.joblib") -> None: # 학습된 파이프라인을 joblib 파일로 저장
    import os
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    joblib.dump({
        "pipeline": pipeline,
        "label_encoder": label_encoder,
        "feature_cols": feature_cols
    }, filepath)
    print(f"파이프라인 저장: {filepath}")

if __name__ == "__main__":
    X_train, X_test, y_train, y_test, le, feature_cols = prepare_data()
    pipeline = build_pipeline()
    pipeline = train_pipeline(pipeline, X_train, y_train)
    acc, f1 = evaluate_pipeline(pipeline, X_test, y_test, le)
    save_accuracy(acc, f1)
    save_pipeline(pipeline, le, feature_cols)