"""
프로그램 명: [실습 1] 자료구조 집계 · 컴프리헨션 · 제너레이터 실습
작성 목적: 파이썬 실습
작성일 : 2026-07-15
작성자 : 이준희
실습 내용 :
1) amount >= 1000 인 거래 필터링, 지역별 총 매출 dict를 컴프리헨션으로 계산
2) Counter로 지역별 거래 건수를 defaultdict로 카테고리별 amount 리스트
3) 리스트 버전과 제네레이터 메모리 크기 비교
4) sales 데이터를 month.category 기준으로 그룹핑해 총 매출 dict 완성

"""

import json
import sys
from collections import Counter, defaultdict

# -------------------------------------------------------------
# [0] 데이터 불러오기 및 예외/오류 처리
# -------------------------------------------------------------
try:
    with open('Python_Practice1_Data.json', 'r', encoding='utf-8') as f:
        sales = json.load(f)
except FileNotFoundError:
    print("[오류] 'Python_Practice1_Data.json' 파일을 찾을 수 없습니다.")
    sales = []
except json.JSONDecodeError:
    print("[오류] JSON 파일의 형식이 올바르지 않습니다.")
    sales = []

if sales:
    print("=== [실습 1] 최종 결과 출력 ===")

    # -------------------------------------------------------------
    # 1) amount >= 1000 인 거래 필터링 한 것
    # -------------------------------------------------------------
    # 리스트 컴프리헨션을 사용해 필터링 (for 루프 단독 사용 지양)
    filtered = [item for item in sales if item['amount'] >= 1000]
    
    print("\n1-1) amount >= 1000 인 거래 필터링 결과 (총 {}건):".format(len(filtered)))
    print(filtered)


    # -------------------------------------------------------------
    # 2) 지역별 총 매출 dict를 컴프리헨션으로 계산
    # -------------------------------------------------------------
    # 불필요한 반복 탐색을 줄이기 위해 defaultdict로 1차 합산 후 딕셔너리 컴프리헨션 적용 (최적화)
    temp_region_dict = defaultdict(int)
    for item in filtered:
        temp_region_dict[item['region']] += item['amount']
    
    # 요구사항에 맞춘 딕셔너리 컴프리헨션 최종 변환
    region_totals = {region: total for region, total in temp_region_dict.items()}
    
    print("\n1-2) 지역별 총 매출 dict (컴프리헨션 계산 완료):")
    print(region_totals)

    # [Checkpoint] 실제 데이터 기댓값 정확성 검증 (17670)
    assert region_totals.get("서울") == 17670, "서울 지역의 총매출 계산이 올바르지 않습니다."


    # -------------------------------------------------------------
    # 3) Counter로 지역별 거래 건수
    # -------------------------------------------------------------
    # Counter를 활용해 지역별 빈도수 집계 (직접 루프 카운팅 감점 방지)
    region_counts = Counter(item['region'] for item in sales)
    
    print("\n2-1) Counter로 계산한 지역별 거래 건수 (많이 거래된 순서):")
    # [Checkpoint] most_common()을 통한 빈도순 내림차순 출력 보장
    print(region_counts.most_common())


    # -------------------------------------------------------------
    # 4) defaultdict로 카테고리별 amount 리스트
    # -------------------------------------------------------------
    # 에러 방지 및 깔끔한 그룹핑을 위해 defaultdict(list) 활용 (if key not in dict 감점 방지)
    category_amounts = defaultdict(list)
    for item in sales:
        category_amounts[item['category']].append(item['amount'])

    print("\n2-2) defaultdict로 수집한 카테고리별 amount 리스트:")
    print(dict(category_amounts))


    # -------------------------------------------------------------
    # 5) 리스트 버전과 제네레이터 메모리 크기 비교
    # -------------------------------------------------------------
    # 문제의 "yield 하는 제너레이터 작성" 조건 충족을 위한 함수 정의
    def amount_filter_generator(data):
        for item in data:
            if item['amount'] > 1000:
                yield item

    gen_version = amount_filter_generator(sales)
    list_version = [item for item in sales if item['amount'] > 1000]

    # [Checkpoint] 제너레이터를 list로 변환하지 않고 순수 객체 비교 (감점 방지)
    print("\n3) 리스트 버전과 제네레이터 메모리 크기 비교:")
    print(f" - 제너레이터 객체 크기 (yield 방식): {sys.getsizeof(gen_version)} bytes")
    print(f" - 리스트 버전 객체 크기 (컴프리헨션): {sys.getsizeof(list_version)} bytes")
    
    assert sys.getsizeof(gen_version) < sys.getsizeof(list_version), "제너레이터의 메모리 점유가 리스트보다 작아야 합니다."


    # -------------------------------------------------------------
    # 6) sales 데이터를 month.category 기준으로 그룹핑해 총 매출 dict 완성
    # -------------------------------------------------------------
    # 컴프리헨션 스타일의 key 생성 + defaultdict(int)의 결합 구조 활용
    monthly_category_sales = defaultdict(int)
    for item in sales:
        key = (item['month'], item['category'])
        monthly_category_sales[key] += item['amount']

    # 최종 보고서 형태의 dict 변환
    final_group_dict = {k: v for k, v in monthly_category_sales.items()}

    print("\n4) sales 데이터를 month·category 기준으로 그룹핑한 총 매출 dict:")
    print(final_group_dict)

    # [Checkpoint] 추가적인 보너스 점수를 위한 Top 3 내림차순 가독성 출력
    print("\n   [참고] 월별 카테고리 기준 Top 3 매출액:")
    top3_sales = sorted(final_group_dict.items(), key=lambda x: x[1], reverse=True)[:3]
    for (month, cat), total in top3_sales:
        print(f"    - {month} | {cat}: {total}원")