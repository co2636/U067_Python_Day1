"""
프로그램 명: [실습 2] 파일 I/O, 예외 처리, Pydantic 검증 파이프라인
작성 목적: 파이썬 실습
작성일 : 2026-07-15
작성자 : 이준희
실습 내용 :
1) 예외 처리 + 파일 읽기
2) Pydantic v2 스키마 정의
3) 검증 파이프라인 (valid / errors 분리)
4) 결과 파일 저장 + 재로딩 확인

"""

import json
import csv
import logging
from typing import Optional

from pydantic import BaseModel, Field, ValidationError, field_validator


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# 1) 파일 읽기 -----------------------------------------------------------
def safe_load_csv(file_path: str) -> Optional[list]:
    """JSON 파일을 읽어 dict 리스트로 반환. 실패 시 None."""
    data = None
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"파일 로딩 성공: {file_path} (총 {len(data)}건)")
    except FileNotFoundError:
        logger.error(f"파일을 찾을 수 없습니다: {file_path}")
    except json.JSONDecodeError as e:
        logger.error(f"JSON 형식이 올바르지 않습니다: {e}")
    finally:
        logger.info("로딩 종료")
    return data


# 2) 스키마 정의 ----------------------------------------------------------
class SalesRecord(BaseModel):
    """매출 레코드 스키마. month/region 필수, amount는 0 초과, category는 선택."""
    month: str = Field(..., min_length=1)
    region: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: Optional[str] = None

    @field_validator("month", "region")
    @classmethod
    def not_blank(cls, v: str) -> str:
        # 공백만 있는 값 방지
        if not v.strip():
            raise ValueError("빈 문자열(공백)은 허용되지 않습니다.")
        return v


# 3) 검증 파이프라인 -------------------------------------------------------
def validate_records(raw_data: list) -> tuple[list, list]:
    """raw_data를 SalesRecord로 검증하여 (valid, errors)로 분리."""
    valid: list = []
    errors: list = []

    for idx, row in enumerate(raw_data):
        try:
            record = SalesRecord.model_validate(row)
            valid.append(record.model_dump())
        except ValidationError as e:
            errors.append({"row": idx, "error": str(e)})
            logger.error(f"{idx}번째 행 검증 실패: {e}")

    return valid, errors


# 4) 저장 + 재로딩 확인 -----------------------------------------------------
def save_results(
    valid: list,
    errors: list,
    csv_path: str = "valid_sales.csv",
    json_path: str = "errors.json",
) -> list:
    """valid는 CSV, errors는 JSON으로 저장하고 CSV를 재로딩해서 건수를 반환."""
    if valid:
        fieldnames = list(valid[0].keys())
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(valid)
        logger.info(f"유효 데이터 저장 완료: {csv_path} ({len(valid)}건)")
    else:
        logger.info("유효 데이터가 없어 CSV를 저장하지 않았습니다.")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(errors, f, ensure_ascii=False, indent=2)
    logger.info(f"오류 데이터 저장 완료: {json_path} ({len(errors)}건)")

    reloaded: list = []
    if valid:
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            reloaded = list(csv.DictReader(f))
    logger.info(f"재로딩 확인: {len(reloaded)}건이 CSV에서 다시 읽혔습니다.")

    return reloaded


# 메인 실행부 -----------------------------------------------------------
if __name__ == "__main__":
    DATA_PATH = "/Users/junhuilee/workspace/data-project/Python_Practice2_Data.json"

    raw_data = safe_load_csv(DATA_PATH)
    assert raw_data is not None, "데이터 로딩에 실패했습니다."

    valid, errors = validate_records(raw_data)
    reloaded = save_results(valid, errors)

    print(f"원본 데이터   : {len(raw_data)}건")
    print(f"유효(valid)   : {len(valid)}건")
    print(f"오류(errors)  : {len(errors)}건")
    print(f"재로딩 확인   : {len(reloaded)}건 (valid 건수와 일치해야 함)")
    assert len(reloaded) == len(valid), "재로딩한 건수와 valid 건수가 다릅니다!"
    print("파이프라인 정상 동작 확인 완료")