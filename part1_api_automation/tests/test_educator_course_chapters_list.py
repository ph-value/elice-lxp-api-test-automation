import pytest
import os
from part1_api_automation.constants import HTTP_OK

def test_get_educator_course_chapters_list(course_client, educator_classroom_id):
    """
    [시나리오]
    특정 교육자 계정의 권한을 확보한 상태에서, 특정 과목(Course ID: 775908)의 
    단원 목록(Lecture Chapters)을 조회하는 테스트입니다.

    [기술적 해결 과정]
    1. 기존 학습자용 호출 로직(course_client)의 인증 세션을 재사용하여 중복 로그인 방지.
    2. API 분석(개발자 도구) 결과, 교육자 권한으로 데이터를 호출하기 위해 
       필수 헤더인 'X-Elice-Classroom-Id'와 'X-Elice-Org-Name-Short'가 
       필요함을 확인하여 호출 시 동적으로 병합.
    """
    
    # 1. API 호출을 위한 쿼리 파라미터 구성
    # - filter_is_opened: 공개된 단원만 필터링하여 조회
    # - elice_course_id: 대상 교육 과정 식별자 (타겟 테스트 데이터)
    course_id = 775908 
    params = {
        "filter_is_opened": "true",
        "filter_depth": 1,
        "skip": 0,
        "count": 40,
        "elice_course_id": course_id
    }
    
    # 2. 교육자 권한 검증을 위한 커스텀 헤더 정의
    # - X-Elice-Classroom-Id: 특정 클래스룸의 교육자 권한을 서버에 증명
    # - X-Elice-Org-Name-Short: 멀티 테넌시 구조에서 요청 조직(Organization) 식별
    custom_headers = {
        "X-Elice-Classroom-Id": str(educator_classroom_id),
        "X-Elice-Org-Name-Short": "qaproject"
    }
    
    # 3. 요청 수행
    # - ApiClient의 기본 인증 토큰(Bearer)은 유지하면서, 
    #   교육자 전용 헤더(custom_headers)를 병합하여 요청 전송
    response = course_client.get(path="/lecture", params=params, headers=custom_headers)
    
    # [디버깅 로그] 테스트 실패 시 디버깅을 위해 요청 URL 및 응답 본문 출력
    print(f"\n🔗 호출된 URL: {response.url}")
    if response.status_code != HTTP_OK:
        print(f"❌ 응답 본문: {response.text}")
        
    # 4. 검증 단계 1: 상태 코드 확인
    # - 서버의 응답 코드가 200(HTTP_OK)인지 확인하여 1차 통신 성공 검증
    assert response.status_code == HTTP_OK, f"❌ 요청 실패! 상태 코드: {response.status_code}"
    
    # 5. 검증 단계 2: 응답 데이터 유효성 검증
    # - API가 200을 반환하더라도 권한 문제 시 빈 리스트가 올 수 있으므로,
    #   실제 데이터(chapters)의 존재 여부를 리스트 길이로 체크
    chapters = response.json()
    assert isinstance(chapters, list), "❌ 응답 데이터가 리스트 형식이 아닙니다."
    assert len(chapters) > 0, "❌ 데이터가 없습니다. Classroom ID가 과목과 매칭되지 않을 수 있습니다."

    print(f"\n✅ 데이터 조회 성공! 첫 번째 단원명: {chapters[0].get('title')}")