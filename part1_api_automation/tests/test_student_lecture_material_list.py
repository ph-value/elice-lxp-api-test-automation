import pytest
from part1_api_automation.constants import HTTP_OK, HTTP_UNPROCESSABLE_ENTITY, CONTENT_TYPE

# 공용 상태 코드 상수로 관리
HTTP_INTERNAL_SERVER_ERROR = 500

# Positive 및 Negative 테스트에서 공유할 디폴트 정상 파라미터 세트 정의
DEFAULT_PARAMS = {
    "filter_lecture_id": 6652042,
    "filter_is_opened": "true",
    "skip": 0,
    "count": 40,
    "elice_course_id": 767828
}


class TestStudentLectureMaterialList:
    """학습자 기준의 강의 자료 목록 조회 기능의 정상 및 예외 시나리오 통합 테스트 클래스"""

    @pytest.mark.parametrize(
        "lecture_params, expected_first_id, expected_first_title",
        [
            (
                DEFAULT_PARAMS.copy(),
                54650363,
                "[강의자료] 테스팅 개념과 필요성"
            )
        ]
    )
    def test_get_student_lecture_material_list(self, course_client, lecture_params, expected_first_id, expected_first_title):
        """[Positive] 학습자가 특정 과목의 단원을 선택했을 때, 해당 단원에 포함된 강의 자료 목록이 정상적으로 출력되는지 검증하는 시나리오"""
        
        response = course_client.get(
            path="lecture_page",
            params=lecture_params
        )
        
        assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
        
        materials_list = response.json()
        
        assert isinstance(materials_list, list), "응답 데이터가 배열 형식이 아닙니다."
        assert len(materials_list) > 0, "조회 결과 강의 자료 목록이 비어 있습니다."
        
        first_item = materials_list[0]
        assert "id" in first_item, "자료 객체 내에 'id' 필드가 누락되었습니다."
        assert "lecture_id" in first_item, "자료 객체 내에 'lecture_id' 필드가 누락되었습니다."
        assert "material_id" in first_item, "자료 객체 내에 'material_id' 필드가 누락되었습니다."
        assert "title" in first_item, "자료 객체 내에 'title' 필드가 누락되었습니다."
        
        assert first_item.get("material_id") == expected_first_id, \
            f"첫 번째 자료 ID 불일치 (예상: {expected_first_id} / 실제: {first_item.get('material_id')})"
        assert first_item.get("title") == expected_first_title, \
            f"첫 번째 자료 제목 불일치 (예상: {expected_first_title} / 실제: {first_item.get('title')})"

    def test_get_materials_invalid_lecture_id(self, course_client):
        """[Negative] 1번: 유효하지 않은 filter_lecture_id 주입 시 200 OK와 함께 빈 배열([])이 반환되는지 검증"""
        params = DEFAULT_PARAMS.copy()
        params["filter_lecture_id"] = 99999999
        
        response = course_client.get(path="lecture_page", params=params)
        
        assert response.status_code == HTTP_OK, f"잘못된 lecture_id 입력 시 200 OK 응답 정책 위배. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터 포맷이 배열 형식이 아닙니다."
        assert len(data) == 0, f"존재하지 않는 단원 ID임에도 데이터가 반환되었습니다. 개수: {len(data)}"
        print(f"\n[INFO] 1번 검증 완료. 빈 배열 '[]' 반환 정합성 확인.")

    def test_get_materials_optional_filter_is_opened(self, course_client):
        """[Negative] 2번: filter_is_opened에 'false' 주입 시 optional 취급되어 positive와 동일하게 정상 출력되는지 검증"""
        params = DEFAULT_PARAMS.copy()
        params["filter_is_opened"] = "false"
        
        response = course_client.get(path="lecture_page", params=params)
        
        assert response.status_code == HTTP_OK, f"filter_is_opened='false' 주입 시 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터 포맷이 배열 형식이 아닙니다."
        assert len(data) > 0, "선택적 파라미터 예외 주입 시에도 정상적으로 강의 자료 목록 데이터가 노출되어야 합니다."
        print(f"\n[INFO] 2번 검증 완료. 유연한 파라미터 처리 및 정상 데이터 노출 확인.")

    @pytest.mark.parametrize("missing_param", ["skip", "count"])
    def test_get_materials_missing_skip_and_count(self, course_client, missing_param):
        """[Negative] 3번 명세 피드백 반영: 필수 파라미터인 skip과 count를 각각 독립적으로 생략했을 때 422 에러 및 사유 메시지 검증"""
        params = DEFAULT_PARAMS.copy()
        
        params.pop(missing_param)
        
        response = course_client.get(path="lecture_page", params=params)
        
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"{missing_param} 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."
        
        response_text = response.text
        assert "missing" in response_text.lower() or "field required" in response_text.lower(), \
            f"응답 본문에 필수 필드 누락 사유(missing)가 표시되지 않았습니다: {response_text}"
        print(f"\n[INFO] 3번 피드백 대응 검증 완료 ({missing_param} 누락). 에러 텍스트 검수 성공.")

    def test_get_materials_boundary_count_limit(self, course_client):
        """[Negative] 4번: 실제 자료 행 수(23개)보다 작은 count=10 주입 시 딱 10개만 리미트되어 반환되는지 검증"""
        params = DEFAULT_PARAMS.copy()
        params["count"] = 10
        
        response = course_client.get(path="lecture_page", params=params)
        
        assert response.status_code == HTTP_OK, f"count 제약 변경 시에도 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터 포맷이 배열 형식이 아닙니다."
        assert len(data) == 10, f"count를 10으로 제한했으나, 반환된 데이터 개수가 다릅니다. 실제 반환 개수: {len(data)}"
        print(f"\n[INFO] 4번 검증 완료. 페이징 상한선(count=10) 제약에 따른 10개 표출 제어 완료.")

    def test_get_materials_invalid_course_id(self, course_client):
        """[Negative] 5번: 포스트맨 교차 검증 기반 데이터 반영 - 스키마 범위를 초과하는 유령 elice_course_id 주입 시 500 에러 유도 검증"""
        params = DEFAULT_PARAMS.copy()
        params["elice_course_id"] = 7678281414
        
        response = course_client.get(path="lecture_page", params=params)
        
        assert response.status_code == HTTP_INTERNAL_SERVER_ERROR, f"잘못된 규격의 과목 ID 주입 시 500 에러 유도 실패. 상태코드: {response.status_code}"
        
        response_json = response.json()
        assert response_json.get("code") == "server_error", "에러 코드가 'server_error'가 아닙니다."
        print(f"\n[INFO] 5번 검증 완료. 포스트맨 교차 검증 사양 완벽 일치 (500 Internal Server Error 및 server_error 코드 검수 성공).")