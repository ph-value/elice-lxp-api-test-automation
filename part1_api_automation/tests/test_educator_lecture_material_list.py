import os
import pytest
from part1_api_automation.conftest import api_timeout, auth_sessionkey, rest_api_base_url
from part1_api_automation.constants import HTTP_OK
from part1_api_automation.utils.api_client import ApiClient

# 데이터와 로직을 분리하기 위한 테스트 데이터 정의
@pytest.mark.parametrize(
    "target_org, lecture_params, expected_titles",
    [
        (
            "qaproject",
            {
                "filter_lecture_id": 6729648,
                "skip": 0,
                "count": 40,
                "elice_course_id": 776181
            },
            ["세 버섯 정렬하기", "회중시계", "달리기 순위", "등불 끄기"]
        )
    ]
)
def test_get_algorithm_lecture_material_list(course_client,auth_sessionkey, api_timeout, target_org, lecture_params, expected_titles):
    """
    [Positive] 교육자 권한으로 특정 강의의 자료 목록을 정상적으로 조회하는지 검증하는 시나리오
    """

    client = ApiClient(
        base_url=course_client.base_url,
        authorization=auth_sessionkey,
        org_name_short=target_org,
        timeout=api_timeout
    )

    response = client.get(
        path="/lecture_page",
        params=lecture_params)
    
    # 1차 검증: HTTP 응답 상태 코드 확인
    assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
    
    # 응답 바디 파싱 및 검증용 타이틀 목록 추출
    materials_list = response.json()
    actual_titles = [material.get("title") for material in materials_list]

    # 2차 검증: 데이터 타입, 개수, 타이틀 명칭 정합성 전수 검사
    assert isinstance(materials_list, list), "응답 데이터가 배열 형식이 아닙니다."
    assert len(materials_list) == len(expected_titles), "조회된 강의 자료 개수가 일치하지 않습니다."
    assert actual_titles == expected_titles, "조회된 강의 자료의 타이틀 목록이 기대값과 일치하지 않습니다."

   