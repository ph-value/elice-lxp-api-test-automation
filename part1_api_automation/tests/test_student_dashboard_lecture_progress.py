import pytest
from part1_api_automation.constants import HTTP_OK

# 데이터와 로직을 분리하기 위한 테스트 데이터 정의
@pytest.mark.parametrize(
    "student_id, query_params, expected_titles",
    [
        (
            8906993,
            {
                "classroom_id": "11968486-1a7b-4105-8ae3-b397ea4f54a7",
                "course_id": 767828,
                "filter_parent_lecture_id": None,
                "offset": 0,
                "count": 40
            },
            
            [
                "01 테스팅 개념",
                "02 테스팅 프로세스",
                "03 테스트 설계 및 관리",
                "04 SDLC 정의",
                "05 SDLC 단계별 QA 역할",
                "챕터 테스트"
            ]
        )
    ]
)
def test_get_student_dashboard_lecture_progress(dashboard_client, student_id, query_params, expected_titles):
    """
    [Positive] 학습자 특정 과목 > 학습 현황 페이지에서 마지막 섹션(수업별 학습 현황 > 강의 단원 별 평균 학습 진행률, 평균 실습 자료 점수, 테스트 점수 현황) 조회 하는 시나리오
    """
    
    # 1. API 호출 수행
    response = dashboard_client.get(
        path=f"/student/{student_id}/lecture",
        params=query_params
    )
    
    # 2. 1차 검증: HTTP 응답 상태 코드 확인
    assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
    
    res_json = response.json()
    
    # 3. 2차 검증: 데이터 타입이 리스트(배열) 형태인지 확인
    assert isinstance(res_json, list), "응답 데이터가 배열(List) 형식이 아닙니다."
    
    # 4. 3차 검증: 타이틀 존재 여부 및 동적 지표(진도율/점수)의 데이터 유효성 안전 검사
    for title in expected_titles:
        # 응답 데이터에서 타이틀이 일치하는 강의 오브젝트 찾기
        matched_lecture = next(
            (item for item in res_json if item.get("lecture", {}).get("title") == title), 
            None
        )
        
        # [검증 A] 해당 수업이 목록에 누락 없이 존재하는지 확인
        assert matched_lecture is not None, f"응답 데이터에서 수업 [{title}]를 찾을 수 없습니다."
        
        # 동적 값 추출 (진도율, 실습 점수, 테스트 점수)
        progress = matched_lecture.get("learning_progress")
        practice = matched_lecture.get("practice_score")
        test = matched_lecture.get("test_score")
        
        # [검증 B] 평균 학습 진행률 유효성 검사 (항상 필수 문자열이며, 숫자로 변환 시 0 ~ 100 사이여야 함)
        assert progress is not None, f"[{title}]의 학습 진행률 데이터가 누락되었습니다."
        try:
            float_progress = float(progress)
            assert 0.0 <= float_progress <= 100.0, f"[{title}]의 학습 진행률이 범위를 벗어났습니다 ({progress}%)"
        except ValueError:
            pytest.fail(f"[{title}]의 학습 진행률이 올바른 숫자 형식이 아닙니다 ({progress})")
            
        # [검증 C] 평균 실습 자료 점수 유효성 검사 (Null 가능, 값 존재 시 0 ~ 100 사이여야 함)
        if practice is not None:
            try:
                float_practice = float(practice)
                assert 0.0 <= float_practice <= 100.0, f"[{title}]의 실습 점수가 범위를 벗어났습니다 ({practice}점)"
            except ValueError:
                pytest.fail(f"[{title}]의 실습 점수가 올바른 숫자 형식이 아닙니다 ({practice})")
                
        # [검증 D] 테스트 점수 유효성 검사 (Null 가능, 값 존재 시 0 ~ 100 사이여야 함)
        if test is not None:
            try:
                float_test = float(test)
                assert 0.0 <= float_test <= 100.0, f"[{title}]의 테스트 점수가 범위를 벗어났습니다 ({test}점)"
            except ValueError:
                pytest.fail(f"[{title}]의 테스트 점수가 올바른 숫자 형식이 아닙니다 ({test})")