import pytest
from part1_api_automation.constants import CONTENT_TYPE

# 검증용 상수 선언
HTTP_UNPROCESSABLE_ENTITY = 422
INVALID_EDUCATOR_CLASSROOM_ID = "invalid-classroom-uuid-9999"


class TestEducatorGetCourseListNegative:
    """[Negative] 교육자가 클래스 진입 후 학습 과목 목록 조회 시 발생할 수 있는 예외 시나리오 검증"""

    def test_get_educator_list_missing_skip(self, classroom_client, educator_classroom_id):
        """[Negative] 1번: 필수 파라미터 'skip' 누락 시 422 에러 및 missing 메시지 검증"""
        
        # skip을 의도적으로 제외한 파라미터 구성
        params = {
            "count": 40
        }

        response = classroom_client.get(
            path=f"classroom/{educator_classroom_id}/course", 
            params=params
        )

        # 상태 코드 422 및 JSON 포맷 검증
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"skip 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."

        # 응답 본문 에러 메시지 상세 검증
        response_text = response.text
        assert "missing" in response_text.lower() or "field required" in response_text.lower(), \
            f"응답 본문에 'missing' 또는 'field required' 에러 메시지가 누락되었습니다: {response_text}"

        print(f"\n[INFO] 교육자 skip 누락 예외 검증 완료. 응답: {response_text}")

    def test_get_educator_list_missing_count(self, classroom_client, educator_classroom_id):
        """[Negative] 2번: 필수 파라미터 'count' 누락 시 422 에러 및 missing 메시지 검증"""
        
        # count를 의도적으로 제외한 파라미터 구성
        params = {
            "skip": 0
        }

        response = classroom_client.get(
            path=f"classroom/{educator_classroom_id}/course", 
            params=params
        )

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"count 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        response_text = response.text
        assert "missing" in response_text.lower() or "field required" in response_text.lower(), \
            f"응답 본문에 'missing' 또는 'field required' 에러 메시지가 누락되었습니다: {response_text}"

        print(f"\n[INFO] 교육자 count 누락 예외 검증 완료. 응답: {response_text}")

    def test_get_educator_list_invalid_classroom_id(self, classroom_client):
        """[Negative] 3번: 유효하지 않은 포맷의 classroom_id 입력 시 uuid_parsing 에러 검증"""
        
        params = {
            "skip": 0,
            "count": 40
        }

        # 경로 파라미터에 비정상 UUID 강제 주입
        response = classroom_client.get(
            path=f"classroom/{INVALID_EDUCATOR_CLASSROOM_ID}/course", 
            params=params
        )

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"잘못된 ID 입력 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        # "uuid_parsing" 메시지 확인
        response_text = response.text
        assert "uuid" in response_text.lower() or "parsing" in response_text.lower(), \
            f"응답 본문에 'uuid_parsing' 관련 에러 메시지가 누락되었습니다: {response_text}"

        print(f"\n[INFO] 교육자 classroom_id 포맷 에러 예외 검증 완료. 응답: {response_text}")