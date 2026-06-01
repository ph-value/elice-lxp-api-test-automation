import pytest
import json
from part1_api_automation.utils.api_client import ApiClient
from part1_api_automation.constants import HTTP_OK, HTTP_UNPROCESSABLE_ENTITY

TARGET_TITLE = "[4기] Ch. 11 API 테스트 자동화"
INVALID_CLASSROOM_ID = "invalid-uuid-12345"  # uuid_parsing 에러 유도용 로컬 상수


class TestStudentClassStudyList:
    """학습자 기준의 학습 과목 목록 조회 기능의 정상 및 예외 시나리오 통합 테스트 세트"""

    def test_get_student_class_study_list(self, classroom_client: ApiClient, classroom_id: str):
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
        if response.status_code != HTTP_OK:
            print(f"\n현재 요청 주소: {classroom_client._build_url(path)}")
            print(f"응답 내용: {response.text}")

        # 4. 검증 (글로벌 상수 HTTP_OK 적용)
        assert response.status_code == HTTP_OK, f"에러 발생! 상태코드: {response.status_code}"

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

    def test_get_student_list_missing_skip(self, classroom_client: ApiClient, classroom_id: str):
        """[Negative] 1번: 필수 파라미터 'skip'이 누락되었을 때 422 에러를 반환하는지 검증"""
        path = f"classroom/{classroom_id}/course"
        
        # skip을 의도적으로 누락시킴
        params = {
            "count": 30
        }

        response = classroom_client.get(path=path, params=params)

        # 422 에러 검증 (constants.py의 공용 상수 사용)
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"skip 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        # 기획서 내용 검증: missing 메시지가 포함되어 있는지 확인
        response_data = response.text
        assert "missing" in response_data.lower() or "field required" in response_data.lower(), f"응답에 missing 관련 에러 메시지가 없습니다: {response_data}"
        print(f"\n[INFO] skip 누락 검증 성공. 응답 내용: {response_data}")

    def test_get_student_list_missing_count(self, classroom_client: ApiClient, classroom_id: str):
        """[Negative] 2번: 필수 파라미터 'count'가 누락되었을 때 422 에러를 반환하는지 검증"""
        path = f"classroom/{classroom_id}/course"
        
        # count를 의도적으로 누락시킴
        params = {
            "skip": 0
        }

        response = classroom_client.get(path=path, params=params)

        # 422 에러 검증 (constants.py의 공용 상수 사용)
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"count 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        # 기획서 내용 검증: missing 메시지가 포함되어 있는지 확인
        response_data = response.text
        assert "missing" in response_data.lower() or "field required" in response_data.lower(), f"응답에 missing 관련 에러 메시지가 없습니다: {response_data}"
        print(f"\n[INFO] count 누락 검증 성공. 응답 내용: {response_data}")

    def test_get_student_list_invalid_classroom_id(self, classroom_client: ApiClient):
        """[Negative] 3번: 존재하지 않거나 유효하지 않은 포맷의 classroom_id를 입력했을 때 uuid_parsing 에러 검증"""
        # 잘못된 주입용 ID 상수를 경로에 바인딩
        path = f"classroom/{INVALID_CLASSROOM_ID}/course"
        
        params = {
            "skip": 0,
            "count": 30
        }

        response = classroom_client.get(path=path, params=params)

        # 422 에러 검증 (constants.py의 공용 상수 사용)
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"잘못된 classroom_id 입력 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        # 기획서 내용 검증: "uuid_parsing" 문구가 에러 메시지에 찍히는지 확인
        response_data = response.text
        assert "uuid" in response_data.lower() or "parsing" in response_data.lower(), f"응답에 'uuid_parsing' 관련 메시지가 없습니다: {response_data}"
        print(f"\n[INFO] uuid_parsing 에러 검증 성공. 응답 내용: {response_data}")