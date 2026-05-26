import pytest
from part1_api_automation.utils.api_client import ApiClient

# 예외 처리에 사용할 상수 정의
HTTP_UNPROCESSABLE_ENTITY = 422
INVALID_CLASSROOM_ID = "invalid-uuid-12345"  # uuid_parsing 에러를 유도하기 위한 잘못된 ID


def test_get_student_list_missing_skip(classroom_client: ApiClient, classroom_id: str):
    """[Negative] 1번: 필수 파라미터 'skip'이 누락되었을 때 422 에러를 반환하는지 검증"""
    path = f"classroom/{classroom_id}/course"
    
    # skip을 의도적으로 누락시킴
    params = {
        "count": 30
    }

    response = classroom_client.get(path=path, params=params)

    # 422 에러 검증
    assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"skip 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
    
    # 기획서 내용 검증: missing 메시지가 포함되어 있는지 확인
    response_data = response.text
    assert "missing" in response_data.lower() or "field required" in response_data.lower(), f"응답에 missing 관련 에러 메시지가 없습니다: {response_data}"
    print(f"\n[INFO] skip 누락 검증 성공. 응답 내용: {response_data}")


def test_get_student_list_missing_count(classroom_client: ApiClient, classroom_id: str):
    """[Negative] 2번: 필수 파라미터 'count'가 누락되었을 때 422 에러를 반환하는지 검증"""
    path = f"classroom/{classroom_id}/course"
    
    # count를 의도적으로 누락시킴
    params = {
        "skip": 0
    }

    response = classroom_client.get(path=path, params=params)

    # 422 에러 검증
    assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"count 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
    
    # 기획서 내용 검증: missing 메시지가 포함되어 있는지 확인
    response_data = response.text
    assert "missing" in response_data.lower() or "field required" in response_data.lower(), f"응답에 missing 관련 에러 메시지가 없습니다: {response_data}"
    print(f"\n[INFO] count 누락 검증 성공. 응답 내용: {response_data}")


def test_get_student_list_invalid_classroom_id(classroom_client: ApiClient):
    """[Negative] 3번: 존재하지 않거나 유효하지 않은 포맷의 classroom_id를 입력했을 때 uuid_parsing 에러 검증"""
    # 잘못된 주입용 ID 상수를 경로에 바인딩
    path = f"classroom/{INVALID_CLASSROOM_ID}/course"
    
    params = {
        "skip": 0,
        "count": 30
    }

    response = classroom_client.get(path=path, params=params)

    # 422 에러 검증
    assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"잘못된 classroom_id 입력 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
    
    # 기획서 내용 검증: "uuid_parsing" 문구가 에러 메시지에 찍히는지 확인
    response_data = response.text
    assert "uuid" in response_data.lower() or "parsing" in response_data.lower(), f"응답에 'uuid_parsing' 관련 메시지가 없습니다: {response_data}"
    print(f"\n[INFO] uuid_parsing 에러 검증 성공. 응답 내용: {response_data}")