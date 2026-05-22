import pytest
from part1_api_automation.constants import HTTP_OK

# 데이터와 로직을 분리하기 위한 테스트 데이터 정의
@pytest.mark.parametrize(
    "lecture_params, expected_first_id, expected_first_title",
    [
        (
            {
                "filter_lecture_id": 6652042,
                "filter_is_opened": "true",
                "skip": 0,
                "count": 40,
                "elice_course_id": 767828
            },
            54650363,
            "[강의자료] 테스팅 개념과 필요성"
        )
    ]
)
def test_get_student_lecture_material_list(course_client, lecture_params, expected_first_id, expected_first_title):
    """[Positive] 학습자가 특정 과목의 단원을 선택했을 때, 해당 단원에 포함된 강의 자료 목록이 정상적으로 출력되는지 검증하는 시나리오"""
    

    response = course_client.get(
        path="lecture_page",
        params=lecture_params
    )
    
    # 1차 검증: HTTP 응답 상태 코드 확인
    assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
    
    # 응답 바디 파싱
    materials_list = response.json()
    
    # 2차 검증: 데이터 타입 및 목록 비어있지 않음 검사
    assert isinstance(materials_list, list), "응답 데이터가 배열 형식이 아닙니다."
    assert len(materials_list) > 0, "조회 결과 강의 자료 목록이 비어 있습니다."
    
    # 필수 필드 구조 검증
    first_item = materials_list[0]
    assert "id" in first_item, "자료 객체 내에 'id' 필드가 누락되었습니다."
    assert "lecture_id" in first_item, "자료 객체 내에 'lecture_id' 필드가 누락되었습니다."
    assert "material_id" in first_item, "자료 객체 내에 'material_id' 필드가 누락되었습니다."
    assert "title" in first_item, "자료 객체 내에 'title' 필드가 누락되었습니다."
    
    # 실제 데이터 상수를 활용한 정합성 검증
    assert first_item.get("material_id") == expected_first_id, \
        f"첫 번째 자료 ID 불일치 (예상: {expected_first_id} / 실제: {first_item.get('material_id')})"
    assert first_item.get("title") == expected_first_title, \
        f"첫 번째 자료 제목 불일치 (예상: {expected_first_title} / 실제: {first_item.get('title')})"