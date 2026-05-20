import json
import pytest
from part1_api_automation.constants import HTTP_OK

FILTER_LECTURE_ID = 6652042
ELICE_COURSE_ID = 767828
FILTER_IS_OPENED = "true"
SKIP = 0
COUNT = 40

EXPECTED_FIRST_MATERIAL_ID = 54650363
EXPECTED_FIRST_TITLE = "[강의자료] 테스팅 개념과 필요성"

def test_get_student_lecture_material_list(rest_client):
    """[Positive] 학습자가 특정 과목의 단원을 선택했을 때, 해당 단원에 포함된 강의 자료 목록이 정상적으로 출력되는지 검증하는 시나리오"""
    
    # 쿼리 파라미터 설정
    params = {
        "filter_lecture_id": FILTER_LECTURE_ID,
        "filter_is_opened": FILTER_IS_OPENED,
        "skip": SKIP,
        "count": COUNT,
        "elice_course_id": ELICE_COURSE_ID
    }
    
    postman_headers = {
        "User-Agent": "PostmanRuntime/7.39.0",
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Host": "api-course.elice.io" 
    }
    
    # 백업 및 헤더 동기화
    original_base_url = getattr(rest_client, 'base_url', None)
    original_session_headers = {}
    original_client_headers = {}
    
    if hasattr(rest_client, 'session') and rest_client.session:
        original_session_headers = dict(rest_client.session.headers)
        rest_client.session.headers.update(postman_headers)
        
    if hasattr(rest_client, 'headers') and rest_client.headers:
        original_client_headers = dict(rest_client.headers)
        rest_client.headers.update(postman_headers)

    try:

        rest_client.base_url = "https://api-course.elice.io"
        
    # API 요청 실행
        response = rest_client.get(path="lecture_page", params=params)
        
    finally:

        if original_base_url:
            rest_client.base_url = original_base_url
        if hasattr(rest_client, 'session') and rest_client.session:
            rest_client.session.headers = original_session_headers
        if hasattr(rest_client, 'headers') and rest_client.headers:
            rest_client.headers = original_client_headers

    # 디버깅 로그 출력
    print(f"\n" + "="*20 + " [디버깅 정보] " + "="*20)
    print(f"[DEBUG] 호출한 최종 URL: {response.url}")
    print(f"[DEBUG] 응답 상태 코드: {response.status_code}")
    print(f"[DEBUG] 실제 서버로 날아간 요청 헤더 목록:")
    print(json.dumps(dict(response.request.headers), indent=4, ensure_ascii=False))
    print("="*66)
    
    # HTTP 상태 코드 검증
    assert response.status_code == HTTP_OK, f"요청 실패! 상태 코드: {response.status_code}"
    
    res_data = response.json()
    
    # 응답 데이터 타입 검증
    assert isinstance(res_data, list), f"응답 바디가 리스트 형식이 아닙니다. (실제 타입: {type(res_data)})"
    assert len(res_data) > 0, "조회 결과 강의 자료 목록이 비어 있습니다."
    
    # 목록 내부 오브젝트 필수 필드 구조 검증
    first_item = res_data[0]
    assert "id" in first_item, "자료 객체 내에 'id' 필드가 누락되었습니다."
    assert "lecture_id" in first_item, "자료 객체 내에 'lecture_id' 필드가 누락되었습니다."
    assert "material_id" in first_item, "자료 객체 내에 'material_id' 필드가 누락되었습니다."
    assert "title" in first_item, "자료 객체 내에 'title' 필드가 누락되었습니다."
    
    # 실제 데이터 상수를 활용한 정합성 검증
    assert first_item.get("material_id") == EXPECTED_FIRST_MATERIAL_ID, \
        f"첫 번째 자료 ID 불일치 (예상: {EXPECTED_FIRST_MATERIAL_ID} / 실제: {first_item.get('material_id')})"
    assert first_item.get("title") == EXPECTED_FIRST_TITLE, \
        f"첫 번째 자료 제목 불일치 (예상: {EXPECTED_FIRST_TITLE} / 실제: {first_item.get('title')})"
        
    print("\n" + "="*38 + " [POSTMAN RESPONSE LIST BODY] " + "="*38)
    print(json.dumps(res_data, indent=4, ensure_ascii=False))
    print("=" * 106)