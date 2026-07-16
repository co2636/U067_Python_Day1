# import re

# def validate_password(password):
#     # 정규 표현식 패턴 설명:
#     # ^ : 문자열의 시작
#     # (?=.*[a-z]) : 최소 하나의 영문 소문자 포함
#     # (?=.*[A-Z]) : 최소 하나의 영문 대문자 포함
#     # (?=.*\d) : 최소 하나의 숫자 포함
#     # (?=.*[!@#$%^&*(),.?":{}|<>]) : 최소 하나의 특수 기호 포함
#     # .{8,} : 전체 길이는 최소 8자 이상 (길이 제한이 없다면 .+ 사용 가능)
#     # $ : 문자열의 끝
#     pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*(),.?\":{}|<>]).{8,}$"
    
#     # 패턴 매칭 검사
#     if re.match(pattern, password):
#         return True
#     return False

# # --- 테스트 코드 ---
# test_passwords = {
#     "Short1!": False,          # 8자 미만 (7자)
#     "nouppercase1!": False,    # 대문자 없음
#     "NOLOWERCASE1!": False,    # 소문자 없음
#     "NoSpecialChar12": False,  # 특수문자 없음
#     "NoDigitHere!@": False,    # 숫자 없음
#     "ValidPass123!": True,     # 모든 조건 충족 (13자)
# }

# print("=== 비밀번호 검증 테스트 ===")
# for pw, expected in test_passwords.items():
#     result = validate_password(pw)
#     status = "통과" if result else "실패"
#     print(f"비밀번호: {pw:<16} | 결과: {status} (예상: {'통과' if expected else '실패'})")

import re

def validate_password(password):
    """
    비밀번호가 다음 조건을 만족하는지 검증합니다:
    - 최소 하나의 영문 소문자 포함
    - 최소 하나의 영문 대문자 포함
    - 최소 하나의 숫자 포함
    - 최소 하나의 특수 기호 포함
    - 최소 8자 이상 (일반적인 보안 권장 길이)
    """
    # 패턴 정의 (전방 탐색 활용)
    pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*(),.?\":{}|<>]).{8,}$"
    
    if re.match(pattern, password):
        return True, "안전한 비밀번호입니다! 모든 규칙을 만족합니다."
    
    # 만족하지 못했을 때 세부 원인 분석 (사용자 친화적 피드백용)
    reasons = []
    if not re.search(r"[a-z]", password):
        reasons.append("영문 소문자 부족")
    if not re.search(r"[A-Z]", password):
        reasons.append("영문 대문자 부족")
    if not re.search(r"\d", password):
        reasons.append("숫자 부족")
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        reasons.append("특수 기호 부족")
    if len(password) < 8:
        reasons.append("최소 길이(8자 이상) 미달")
        
    return False, f"취약한 비밀번호입니다. (미흡한 항목: {', '.join(reasons)})"


def main():
    print("=========================================")
    print("        비밀번호 검증 프로그램          ")
    print("=========================================")
    print(" [규칙] 영문 대/소문자, 숫자, 특수기호가 각각 최소 1개 이상 포함 (8자 이상)")
    print(" [종료] '!quit'을 입력하면 프로그램이 종료됩니다.")
    print("=========================================\n")
    
    while True:
        user_input = input("검증할 비밀번호를 입력하세요: ").strip()
        
        # !quit 입력 시 프로그램 종료
        if user_input == "!quit":
            print("\n프로그램을 종료합니다. 감사합니다!")
            break
        
        # 빈 값 입력 처리
        if not user_input:
            print("❌ 비밀번호를 입력해 주세요.\n")
            continue
            
        # 비밀번호 검증 실행
        is_valid, message = validate_password(user_input)
        
        if is_valid:
            print(f"✅ {message}\n")
        else:
            print(f"❌ {message}\n")


if __name__ == "__main__":
    main()