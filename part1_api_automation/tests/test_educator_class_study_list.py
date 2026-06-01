import pytest
from part1_api_automation.constants import HTTP_OK, HTTP_UNPROCESSABLE_ENTITY, CONTENT_TYPE

INVALID_EDUCATOR_CLASSROOM_ID = "invalid-classroom-uuid-9999"  # uuid_parsing 에러 유도용 로컬 상수


class TestEducatorClassStudyList:
    """교육자 기준의 학습 과목 목록 조회 기능의 정상 및 예외 시나리오 통합 테스트 세트"""

    def test_get_educator_class_study_list(self, classroom_client, educator_classroom_id):
        """[Positive] 교육자가 클래스 진입 후 학습 과목 목록을 조회하는 시나리오"""
        
        # 1. 쿼리 파라미터 설정
        params = {
            "skip": 0, 
            "count": 40
        }

        # 2. API 요청 송신 및 데이터 수신
        response = classroom_client.get(
            path=f"classroom/{educator_classroom_id}/course", 
            params=params
        )

        # 3. HTTP 상태 코드 및 JSON 응답 헤더 정합성 검증
        assert response.status_code == HTTP_OK, f"상태코드 에러: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."
        
        # 4. 데이터 구조 검증 및 본문 파싱
        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) > 0, "조회된 과목이 하나도 없습니다."

        # 5. 필수 필드 검증
        for course in data:
            assert "title" in course, "과목 데이터 구조 내에 'title' 필드가 누락되었습니다."

        # 6. 실시간 데이터 검수용 표준 출력 레이어
        print("\n" + "="*50)
        print(f"[INFO] Classroom ID: {educator_classroom_id}")
        print(f"[INFO] 현재 조회된 실시간 총 과목 개수: {len(data)}개")
        print("="*50)
        for course in data:
            print(f"[INFO] 과목 목록: {course.get('title')}")
        print("="*50)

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

        # 상태 코드 422(constants.py 글로벌 상수) 및 JSON 포맷 검증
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

        # 상태 코드 422(constants.py 글로벌 상수) 검증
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

        # 상태 코드 422(constants.py 글로벌 상수) 검증
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"잘못된 ID 입력 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        # "uuid_parsing" 메시지 확인
        response_text = response.text
        assert "uuid" in response_text.lower() or "parsing" in response_text.lower(), \
            f"응답 본문에 'uuid_parsing' 관련 에러 메시지가 누락되었습니다: {response_text}"

        print(f"\n[INFO] 교육자 classroom_id 포맷 에러 예외 검증 완료. 응답: {response_text}")