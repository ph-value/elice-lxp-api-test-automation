import pytest
from part1_api_automation.constants import HTTP_OK

LECTURE_PAGE_ID = 54650363
EXPECTED_TITLE = "[강의자료] 테스팅 개념과 필요성"

def test_get_student_lecture_detail(rest_client):
    """[Positive] 학습자가 특정 클래스 선택하고 해당 클래스에 대한 임의의 단원을 클릭하여 강의 자료를 오픈 하는 시나리오"""
    
    # 1. 쿼리 파라미터 설정
    params = {
        "lecture_page_id": LECTURE_PAGE_ID
    }
    
    # 2. 엔드포인트 설정
    path = "/org/qatrack/lecture_page/get/"
    
    # 3. API 요청
    response = rest_client.get(path=path, params=params)
    
    # 디버깅 로그
    print(f"\n호출된 URL: {response.url}")
    if response.status_code != HTTP_OK:
        print(f"응답 본문: {response.text}")
        
    # 4. 검증
    assert response.status_code == HTTP_OK, f"요청 실패! 상태 코드: {response.status_code}"
    
    res_data = response.json()
    
    assert "lecture_page" in res_data, "응답 데이터에 'lecture_page' 객체가 존재하지 않습니다."
    
    lecture_page = res_data.get("lecture_page")
    actual_title = lecture_page.get("title")
    
    # 상수를 활용한 강의 제목 일치 여부 검증
    assert actual_title == EXPECTED_TITLE, f"강의 제목 불일치! (예상: {EXPECTED_TITLE} / 실제: {actual_title})"

    print(f"\n강의 상세 조회 성공! 확인된 강의명: {actual_title}")