"""
프로그램명: Open-Meteo 서울 날씨 데이터 비동기 수집 및 저장 파이프라인
작성일   : 2026-07-15
작성자   : 이준희
설명     : Open-Meteo API를 통해 서울의 3일간 시간별 기온 및 강수확률 데이터를 비동기로 수집하고,
           Pydantic 모델 검증을 거친 후 CSV와 Parquet 형식으로 저장 및 성능을 비교하는 프로그램입니다.
"""

import asyncio
import os
import time  # 실행 시간 측정용
import httpx  # 비동기 HTTP 요청 처리를 위한 라이브러리
import pandas as pd  # DataFrame을 활용한 데이터 가공 및 파일 저장 라이브러리
from .models import Weather  # Pydantic 기반 날씨 데이터 검증 모델

# 서울 날씨 API URL 3일간 시간별 기온 및 강수확률)
API_URL = (
    "https://api.open-meteo.com/v1/forecast?"
    "latitude=37.5665&longitude=126.9780"
    "&hourly=temperature_2m,precipitation_probability"
    "&forecast_days=3"
    "&timezone=Asia/Seoul"
)


async def fetch_data() -> list[Weather]:
    async with httpx.AsyncClient() as client:
        # 1. API 비동기 호출 및 HTTP 상태 코드 예외 검사
        response = await client.get(API_URL)
        response.raise_for_status()

        # 2. JSON 파싱 및 데이터 추출
        data = response.json()
        hourly = data["hourly"]  # 시간별 데이터 딕셔너리 추출 (각 필드는 내부 배열 구조)

        # 3. 시간 단위로 루프를 돌며 데이터를 1대1 매핑하여 Pydantic 모델 인스턴스 리스트 생성 및 검증
        return [
            Weather(
                time=hourly["time"][i],
                temperature_2m=hourly["temperature_2m"][i],
                precipitation_probability=hourly["precipitation_probability"][
                    i
                ],
            )
            for i in range(len(hourly["time"]))
        ]


def save_to_csv(data: list[Weather], filepath: str) -> None:
    """
    Pydantic 객체 리스트를 딕셔너리 리스트로 변환 후,
    Pandas DataFrame을 활용하여 인덱스를 제외한 단순 텍스트 표(CSV) 형식으로 저장합니다.
    """
    # 1. Pydantic 객체를 순수 Python dict 형태로 직렬화
    items = [item.model_dump() for item in data]

    # 2. 딕셔너리 리스트를 Pandas DataFrame 구조로 변환
    df = pd.DataFrame(items)

    # 3. CSV 파일로 최종 저장
    df.to_csv(filepath, index=False)
    print(f"Saved {len(data)} items to {filepath}")


def save_to_parquet(data: list[Weather], filepath: str) -> None:

    # 1. Pydantic 객체를 순수 Python dict 형태로 직렬화
    items = [item.model_dump() for item in data]

    # 2. 딕셔너리 리스트를 Pandas DataFrame 구조로 변환
    df = pd.DataFrame(items)

    # 3. Parquet 파일로 최종 저장
    df.to_parquet(filepath, index=False)
    print(f"Saved {len(data)} items to {filepath}")


if __name__ == "__main__":
    # 1. 비동기 이벤트 루프 구동 및 데이터 수집 실행
    data = asyncio.run(fetch_data())

    # 2. CSV 저장 속도 측정
    start = time.perf_counter()
    save_to_csv(data, "data/collected.csv")
    csv_time = time.perf_counter() - start

    # 3. Parquet 저장 속도 측정
    start = time.perf_counter()
    save_to_parquet(data, "data/collected.parquet")
    pq_time = time.perf_counter() - start

    # 4. 저장 성능 및 용량 분석 결과 출력
    print(f"CSV 저장 시간: {csv_time:.3f}초")
    print(f"Parquet 저장 시간: {pq_time:.3f}초")
    print("CSV / Parquet 크기 비교:")

    csv_size = os.path.getsize("data/collected.csv")
    pq_size = os.path.getsize("data/collected.parquet")
    print(f"    CSV: {csv_size} bytes")
    print(f"    Parquet: {pq_size} bytes")

    # 5. 형식 성능 결과 비교 코멘트 출력
    if pq_size > 0 and csv_size > pq_size:
        print(
            f"    Parquet 파일이 CSV 파일보다 {csv_size / pq_size:.2f}배 작습니다."
        )
    elif pq_size > 0:
        # 데이터양이 적을 때는 Parquet 포맷의 메타데이터 헤더 오버헤드로 인해 CSV가 더 작을 수 있습니다.
        print(
            f"    CSV 파일이 Parquet 파일보다 {pq_size / csv_size:.2f}배 작습니다 (소량 데이터 환경)."
        )