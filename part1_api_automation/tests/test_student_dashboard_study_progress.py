import pytest
from part1_api_automation.constants import HTTP_OK

# 데이터와 로직을 분리하기 위한 테스트 데이터 정의
@pytest.mark.parametrize(
    "course_id, query_params",
    [
        (
            767828,
            {
                "classroom_id": "11968486-1a7b-4105-8ae3-b397ea4f54a7"
            }
        )
    ]
)
def test_get_student_dashboard_study_progress(dashboard_client, course_id, query_params):
    """
    [Positive] 학습자 특정 과목 > 학습 현황 페이지에서 1,2,3번째 섹션(학습 진행률, 평균 실습 자료 점수, 평균 테스트 점수, 실습 자료 점수, 테스트 점수 현황 조회 시나리오
    """
    
    # 1. API 호출 수행
    response = dashboard_client.get(
        path=f"/course/{course_id}",
        params=query_params
    )
    
    # 2. 1차 검증: HTTP 응답 상태 코드 확인
    assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
    
    # 응답 바디 파싱
    res_json = response.json()
    
    # 3. 2차 검증: 데이터 구조 확인
    assert isinstance(res_json, dict), "응답 데이터가 딕셔너리 형식이 아닙니다."
    
    # 4. 3차 검증: 백분율(%) 기반 동적 지표 유효성 안전 검사 (Null 가능 처리)
    percentage_metrics = ["learning_progress", "practice_score", "test_score"]
    for metric in percentage_metrics:
        val = res_json.get(metric)
        
        # 값이 존재할 때만 형식 및 범위 검사 수행 (Null인 경우 패스)
        if val is not None:
            try:
                float_val = float(val)
                assert 0.0 <= float_val <= 100.0, f"[{metric}] 지표가 백분율 범위를 벗어났습니다 ({val})"
            except ValueError:
                pytest.fail(f"[{metric}] 지표가 올바른 숫자 형식이 아닙니다 ({val})")
                
    # 5. 4차 검증: 카운트(개수/횟수) 기반 동적 지표 유효성 안전 검사
    count_metrics = ["submit_cnt", "test_completed_cnt"]
    for metric in count_metrics:
        val = res_json.get(metric)
        
        # 개수 데이터는 필수값이며, 0 이상의 정수(int)여야 함
        assert val is not None, f"[{metric}] 데이터가 누락되었습니다."
        assert isinstance(val, int) and val >= 0, f"[{metric}] 데이터가 음수이거나 정수 형식이 아닙니다 ({val})"