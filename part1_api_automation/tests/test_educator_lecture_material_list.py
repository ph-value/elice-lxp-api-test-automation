import pytest
from part1_api_automation.constants import (
    EDUCATOR_ORG_NAME_SHORT, 
    HEADER_ORG_NAME_SHORT, 
    HTTP_OK, 
    HTTP_UNPROCESSABLE_ENTITY, 
    CONTENT_TYPE
)

# 명세서 기반 공용 상태 코드 정의 (500 서버 에러 검증용)
HTTP_INTERNAL_SERVER_ERROR = 500

DEFAULT_PARAMS = {
    "filter_lecture_id": 6729648,
    "skip": 0,
    "count": 40,
    "elice_course_id": 776181
}


class TestEducatorLectureMaterialList:
    """교육자 권한 기준의 강의 자료 목록 조회 기능의 정상 및 예외 시나리오 통합 테스트 클래스"""

    @pytest.mark.parametrize(
        "target_org, lecture_params, expected_titles",
        [
            (
                EDUCATOR_ORG_NAME_SHORT,
                DEFAULT_PARAMS.copy(),
                ["세 버섯 정렬하기", "회중시계", "달리기 순위", "등불 끄기"]
            )
        ]
    )
    def test_get_algorithm_lecture_material_list(self, course_client, target_org, lecture_params, expected_titles):
        """[Positive] 교육자 권한으로 특정 강의의 자료 목록을 정상적으로 조회하는지 검증하는 시나리오"""

        response = course_client.get(
            headers={
                HEADER_ORG_NAME_SHORT: target_org,
            },
            path="/lecture_page",
            params=lecture_params
        )
        
        assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
        
        materials_list = response.json()
        actual_titles = [material.get("title") for material in materials_list]

        assert isinstance(materials_list, list), "응답 데이터가 배열 형식이 아닙니다."
        assert len(materials_list) == len(expected_titles), "조회된 강의 자료 개수가 일치하지 않습니다."
        assert actual_titles == expected_titles, "조회된 강의 자료의 타이틀 목록이 기대값과 일치하지 않습니다."

    def test_get_materials_invalid_lecture_id(self, course_client):
        """[Negative] 1번: 유효하지 않은 filter_lecture_id 주입 시 500 에러 유도 검증"""
        params = DEFAULT_PARAMS.copy()
        params["filter_lecture_id"] = 6729648123
        
        response = course_client.get(
            headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT},
            path="/lecture_page",
            params=params
        )
        
        assert response.status_code == HTTP_INTERNAL_SERVER_ERROR, f"잘못된 lecture_id 주입 시 500 에러 유도 실패. 상태코드: {response.status_code}"
        print(f"\n[INFO] 1번 검증 완료. 잘못된 lecture_id 입력에 따른 500 서버 에러 제어 성공.")

    @pytest.mark.parametrize("missing_param", ["skip", "count"])
    def test_get_materials_missing_skip_and_count(self, course_client, missing_param):
        """[Negative] 2번 명세 피드백 반영: 필수 파라미터인 skip과 count를 각각 독립 생략했을 때 422 에러 및 missing 메시지 검증"""
        params = DEFAULT_PARAMS.copy()

        params.pop(missing_param)
        
        response = course_client.get(
            headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT},
            path="/lecture_page",
            params=params
        )
        
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"{missing_param} 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."
        
        response_text = response.text
        assert "missing" in response_text.lower() or "field required" in response_text.lower(), \
            f"응답 본문에 필수 필드 누락 사유(missing)가 표시되지 않았습니다: {response_text}"
        print(f"\n[INFO] 2번 피드백 대응 검증 완료 ({missing_param} 누락). 422 및 사유 확인 완료.")

    def test_get_materials_boundary_count_limit(self, course_client):
        """[Negative] 3번 명세: 실제 강의 자료 수(4개)보다 작은 count=2 주입 시 딱 2개만 반환되는지 검증"""
        params = DEFAULT_PARAMS.copy()
        params["count"] = 2
        
        response = course_client.get(
            headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT},
            path="/lecture_page",
            params=params
        )
        
        assert response.status_code == HTTP_OK, f"count 제약 변경 시에도 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터 포맷이 배열 형식이 아닙니다."
        assert len(data) == 2, f"count를 2로 제한했으나, 반환된 데이터 개수가 다릅니다. 실제 반환 개수: {len(data)}"
        print(f"\n[INFO] 3번 검증 완료. 교육자용 count=2 적용에 따른 페이징 데이터 2개 출력 검수 완료.")

    def test_get_materials_invalid_course_id(self, course_client):
        """[Negative] 4번 명세: 유효하지 않은 elice_course_id 주입 시 500 서버 에러 유도 검증"""
        params = DEFAULT_PARAMS.copy()
        params["elice_course_id"] = 7761811414
        
        response = course_client.get(
            headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT},
            path="/lecture_page",
            params=params
        )
        
        assert response.status_code == HTTP_INTERNAL_SERVER_ERROR, f"잘못된 elice_course_id 주입 시 500 에러 유도 실패. 상태코드: {response.status_code}"
        
        response_json = response.json()
        assert response_json.get("code") == "server_error", "에러 코드가 'server_error'가 아닙니다."
        print(f"\n[INFO] 4번 검증 완료. 시스템 예외 핸들러 작동 및 500 에러 유도 검수 성공.")