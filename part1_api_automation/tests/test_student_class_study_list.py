import pytest
import json
from part1_api_automation.utils.api_client import ApiClient

TARGET_TITLE = "[4기] Ch. 11 API 테스트 자동화"

def test_get_student_class_study_list(classroom_client: ApiClient, classroom_id: str):
    """[Positive] 학습자가 클래스에 진입한 뒤, 해당 클래스에 연결된 학습 과목 목록을 조회하는 시나리오"""
    
    # 1. 엔드포인트 설정
    path = f"classroom/{classroom_id}/course"
    
    # 2. 쿼리 파라미터
    params = {
        "skip": 0, 
        "count": 30
    }

    # 3. API 요청
    response = classroom_client.get(path=path, params=params)

    # 실패 시 디버깅을 위해 주소 출력
    if response.status_code != 200:
        print(f"\n현재 요청 주소: {classroom_client._build_url(path)}")
        print(f"응답 내용: {response.text}")

    # 4. 검증 
    assert response.status_code == 200, f"에러 발생! 상태코드: {response.status_code}"

    data = response.json()
    
    assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
    assert len(data) > 0, "조회된 과목이 하나도 없습니다."

    first_course = data[0]
    assert "id" in first_course, "과목 정보에 id가 없습니다."
    assert "title" in first_course, "과목 정보에 제목(title)이 없습니다."

    # 상수화된 TARGET_TITLE을 사용하여 검증
    titles = [course['title'] for course in data]
    assert TARGET_TITLE in titles, f"목록에 '{TARGET_TITLE}' 과목이 없습니다."

    # 5. 결과 출력
    print("\n" + "="*50)
    print("학습 과목 목록 조회 성공!")
    print("="*50)
    print(json.dumps(data, indent=4, ensure_ascii=False))
    print("="*50)