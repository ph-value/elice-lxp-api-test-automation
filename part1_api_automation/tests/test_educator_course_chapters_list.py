import pytest
import os
from part1_api_automation.constants import HTTP_OK

# 팀장님 피드백: 과목 ID 및 교육자 과목의 실제 기대 단원명을 상단 상수로 분리
COURSE_ID = 775908
EXPECTED_CHAPTERS = [
    "[Test] 알고리즘 테스트 체험용 문항"
]

def test_get_educator_course_chapters_list(course_client, educator_classroom_id):
    """교육자 권한으로 특정 과목의 단원 목록을 조회하고 검증합니다."""
    
    # 1. API 호출을 위한 쿼리 파라미터 구성
    params = {
        "filter_is_opened": "true",
        "filter_depth": 1,
        "skip": 0,
        "count": 40,
        "elice_course_id": COURSE_ID
    }
    
    # 2. 교육자 권한 검증을 위한 커스텀 헤더 정의
    custom_headers = {
        "X-Elice-Classroom-Id": str(educator_classroom_id),
        "X-Elice-Org-Name-Short": "qaproject"
    }
    
    # 3. 요청 수행
    response = course_client.get(path="/lecture", params=params, headers=custom_headers)
    
    # 디버깅 로그 (팀장님 피드백: 에러 메시지 및 출력에서 이모티콘 전면 제거)
    print(f"\n호출된 URL: {response.url}")
    if response.status_code != HTTP_OK:
        print(f"응답 본문: {response.text}")
        
    # 4. 검증 단계 1: 상태 코드 확인
    assert response.status_code == HTTP_OK, f"요청 실패! 상태 코드: {response.status_code}"
    
    # 5. 검증 단계 2: 응답 데이터 구조 검증
    chapters = response.json()
    assert isinstance(chapters, list), "응답 데이터가 리스트 형식이 아닙니다."
    assert len(chapters) > 0, "데이터가 없습니다. Classroom ID가 과목과 매칭되지 않을 수 있습니다."

    # 실제 응답받은 단원명 리스트 추출
    titles = [chapter['title'] for chapter in chapters]
    
    # 팀장님 피드백: 누락되었던 expected_chapters를 이용한 실제 단원명 포함 여부 검증 추가
    for target in EXPECTED_CHAPTERS:
        assert any(target in t for t in titles), f"목록에 '{target}' 단원이 없습니다."
        print(f"확인 완료: {target}")

    print(f"\n데이터 조회 성공! 첫 번째 단원명: {chapters[0].get('title')}")