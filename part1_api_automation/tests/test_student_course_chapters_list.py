import pytest
import json
import os
from part1_api_automation.constants import HTTP_OK

def test_get_student_course_chapters_list(course_client):
    """
    시나리오: 학습자 권한으로 특정 과목의 단원 목록 조회
    """
    
    # 1. 테스트 데이터 준비 
    course_id = os.getenv("COURSE_ID")
    if not course_id:
        course_id = "767828" 

    # 2. API 요청 파라미터 설정
    params = {
        "filter_is_opened": "true",
        "filter_depth": 1,
        "skip": 0,
        "count": 40,
        "elice_course_id": course_id
    }
    
    # 3. API 호출
    response = course_client.get(path="/lecture", params=params)
    
    # 4. [검증 단계]
    assert response.status_code == HTTP_OK, f"❌ 상태코드 에러: {response.status_code}"
    
    # res_data 자체가 리스트이므로 바로 chapters로 할당합니다.
    chapters = response.json() 
    
    # [검증] 응답이 리스트인지 확인
    assert isinstance(chapters, list), "❌ 응답 데이터가 리스트 형식이 아닙니다."
    assert len(chapters) > 0, "❌ 조회된 단원이 하나도 없습니다."

    # 실제 단원명 리스트 추출
    titles = [chapter['title'] for chapter in chapters]
    
    expected_chapters = [
        "테스팅 개념",
        "테스팅 프로세스",
        "테스트 설계 및 관리",
        "SDLC 정의",
        "SDLC 단계별 QA 역할",
        "챕터 테스트"
    ]

    print("\n" + "="*50)
    print(f"🔍 검증 대상 과목 ID: {course_id}")
    print(f"✅ 총 {len(chapters)}개의 단원이 조회되었습니다.")
    print("="*50)

    for target in expected_chapters:
        # 단원명에 키워드가 포함되어 있는지 확인
        assert any(target in t for t in titles), f"❌ 목록에 '{target}' 단원이 없습니다."
        print(f"✔️ 확인 완료: {target}")

    print("="*50)
    # 첫 번째 단원 데이터 구조 확인용 출력
    if chapters:
        print(f"샘플 단원 데이터 (첫 번째):")
        print(json.dumps(chapters[0], indent=4, ensure_ascii=False))
    print("="*50)