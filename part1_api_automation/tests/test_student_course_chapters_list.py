import pytest
import json
import os
from part1_api_automation.constants import HTTP_OK

# 팀장님 피드백: 고정 상수를 파일 상단 외부에 대문자로 정의
DEFAULT_COURSE_ID = "767828"
EXPECTED_CHAPTERS = [
    "테스팅 개념",
    "테스팅 프로세스",
    "테스트 설계 및 관리",
    "SDLC 정의",
    "SDLC 단계별 QA 역할",
    "챕터 테스트"
]

def test_get_student_course_chapters_list(course_client):
    """학습자 권한으로 특정 과목의 단원 목록을 조회하고 검증합니다."""
    
    # 1. 테스트 데이터 준비 
    course_id = os.getenv("COURSE_ID")
    if not course_id:
        course_id = DEFAULT_COURSE_ID

    # 2. API 요청 파라미터 설정 (원본 규격 그대로 유지)
    params = {
        "filter_is_opened": "true",
        "filter_depth": 1,
        "skip": 0,
        "count": 40,
        "elice_course_id": course_id
    }
    
    # 3. API 호출
    response = course_client.get(path="/lecture", params=params)
    
    # 4. 검증 단계 (팀장님 피드백: 에러 메시지에서 이모티콘 모두 제거)
    assert response.status_code == HTTP_OK, f"상태코드 에러: {response.status_code}"
    
    chapters = response.json() 
    
    assert isinstance(chapters, list), "응답 데이터가 리스트 형식이 아닙니다."
    assert len(chapters) > 0, "조회된 단원이 하나도 없습니다."

    # 실제 단원명 리스트 추출
    titles = [chapter['title'] for chapter in chapters]
    
    print("\n" + "="*50)
    print(f"검증 대상 과목 ID: {course_id}")
    print(f"총 {len(chapters)}개의 단원이 조회되었습니다.")
    print("="*50)

    for target in EXPECTED_CHAPTERS:
        # 단원명에 키워드가 포함되어 있는지 확인
        assert any(target in t for t in titles), f"목록에 '{target}' 단원이 없습니다."
        print(f"확인 완료: {target}")

    print("="*50)
    # 첫 번째 단원 데이터 구조 확인용 출력
    if chapters:
        print("샘플 단원 데이터 (첫 번째):")
        print(json.dumps(chapters[0], indent=4, ensure_ascii=False))
        print("="*50)