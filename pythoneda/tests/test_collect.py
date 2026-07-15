"""
프로그램명: Open-Meteo 날씨 수집 파이프라인 테스트 정의서
작성일   : 2026-07-15
작성자   : 이준희
"""

import asyncio
from pathlib import Path
import pandas as pd
from src.models import Weather  # 검증에 사용할 Pydantic 날씨 모델
from src.collect import fetch_data, save_to_csv, save_to_parquet


# fetch_data() 비동기 함수를 동기식 테스트 환경에서 실행하기 위한 헬퍼 함수
def _fetch_sync() -> list[Weather]:
    return asyncio.run(fetch_data())


# 날씨 데이터 수집 정상 작동 여부 테스트
def test_fetch_returns_items():
    data = _fetch_sync()  # 날씨 데이터 동기식 수집 실행

    assert len(data) > 0  # 수집된 데이터가 0개보다 많은지 검증

    # 수집된 모든 리스트 아이템이 Weather 객체 타입인지 검증
    assert all(isinstance(item, Weather) for item in data)


# 수집된 데이터의 필수 필드 보유 여부 테스트
def test_fetch_has_expected_fields():
    data = _fetch_sync()  # 날씨 데이터 동기식 수집 실행
    item = data[0]  # 검증할 첫 번째 아이템 추출

    assert hasattr(item, "time")  # time 필드가 존재하는지 검증
    assert hasattr(item, "temperature_2m")  # temperature_2m 필드가 존재하는지 검증
    assert hasattr(item, "precipitation_probability")  # precipitation_probability 필드가 존재하는지 검증


# CSV 파일 생성 및 저장 데이터 일치 여부 테스트
def test_save_to_csv_creates_file(tmp_path):
    data = _fetch_sync()[:3]  # 테스트용 날씨 샘플 데이터 3개 슬라이싱
    filepath = str(tmp_path / "test.csv")  # 임시 CSV 파일 저장 경로 설정

    save_to_csv(data, filepath)  # CSV 파일 저장 실행

    assert Path(filepath).exists()  # 지정 경로에 파일이 실제로 생성되었는지 검증

    df = pd.read_csv(filepath)  # 저장된 CSV 파일 읽기
    assert len(df) == len(data)  # 저장된 행 수가 입력한 데이터 개수(3개)와 일치하는지 검증


# Parquet 파일 생성 및 저장 데이터 일치 여부 테스트
def test_save_to_parquet_creates_file(tmp_path):
    data = _fetch_sync()[:3]  # 테스트용 날씨 샘플 데이터 3개 슬라이싱
    filepath = str(tmp_path / "test.parquet")  # 임시 Parquet 파일 저장 경로 설정

    save_to_parquet(data, filepath)  # Parquet 파일 저장 실행

    assert Path(filepath).exists()  # 지정 경로에 파일이 실제로 생성되었는지 검증

    df = pd.read_parquet(filepath)  # 저장된 Parquet 파일 읽기
    assert len(df) == len(data)  # 저장된 행 수가 입력한 데이터 개수(3개)와 일치하는지 검증