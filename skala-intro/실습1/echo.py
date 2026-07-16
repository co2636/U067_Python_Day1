# 사용자로부터 문장 입력받기
# user_input = input("원하는 문장을 입력하세요: ")

# 입력받은 문장 그대로 출력하기
# print(user_input)

print("--- 프로그램이 시작되었습니다. 종료하려면 !quit을 입력하세요. ---")

# 무한 반복 시작
while True:
    # 사용자로부터 문장 입력받기
    user_input = input("문장을 입력하세요: ")
    
    # 사용자가 !quit을 입력했는지 확인하기
    if user_input == "!quit":
        print("프로그램을 종료합니다. 이용해 주셔서 감사합니다!")
        break  # 반복문 탈출
        
    # !quit이 아니라면 입력받은 문장 그대로 출력하기
    print(f"입력하신 문장: {user_input}")
    print("-" * 30)  # 구분선 출력