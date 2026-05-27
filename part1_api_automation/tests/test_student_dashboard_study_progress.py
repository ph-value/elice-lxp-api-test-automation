import pytest
from part1_api_automation.constants import (
    STUDENT_ORG_NAME_SHORT,
    HEADER_ORG_NAME_SHORT,
    HTTP_OK,
    HTTP_FORBIDDEN
)


class TestStudentDashboardStudyProgress:
    """학습자 과목 진도 조회 API의 정상(Positive) 및 권한(Permission) 통합 테스트 클래스"""

    @pytest.fixture(autouse=True)
    def setup_params(self):
        """실제 작동이 검증된 백 데이터 기반의 경로 및 파라미터 세팅"""
        self.course_id = 767828
        self.path = f"/course/{self.course_id}"
        self.query_params = {
            "classroom_id": "11968486-1a7b-4105-8ae3-b397ea4f54a7"
        }

    def test_get_student_study_progress_success(self, dashboard_client):
        """[Positive] 학습자 본인의 자격으로 해당 과목 평균 실습 자료 점수, 테스트 점수를 확인하는 시나리오"""
        response = dashboard_client.get(
            headers={HEADER_ORG_NAME_SHORT: STUDENT_ORG_NAME_SHORT},
            path=self.path,
            params=self.query_params
        )

        assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
        
        res_json = response.json()
        assert isinstance(res_json, dict), "응답 데이터가 딕셔너리 형식이 아닙니다."
        
        percentage_metrics = ["learning_progress", "practice_score", "test_score"]
        for metric in percentage_metrics:
            val = res_json.get(metric)
            if val is not None:
                try:
                    float_val = float(val)
                    assert 0.0 <= float_val <= 100.0, f"[{metric}] 지표가 백분율 범위를 벗어났습니다 ({val})"
                except ValueError:
                    pytest.fail(f"[{metric}] 지표가 올바른 숫자 형식이 아닙니다 ({val})")
                    
        count_metrics = ["submit_cnt", "test_completed_cnt"]
        for metric in count_metrics:
            val = res_json.get(metric)
            assert val is not None, f"[{metric}] 데이터가 누락되었습니다."
            assert isinstance(val, int) and val >= 0, f"[{metric}] 데이터가 음수이거나 정수 형식이 아닙니다 ({val})"


    def test_get_study_progress_forbidden_for_non_dashboard_client(self, course_client):
        """[Permission-Forbidden] 대시보드 권한이 없는 코스 클라이언트(course_client) 진입 시 원천 차단(403) 검증"""
        response = course_client.get(
            headers={HEADER_ORG_NAME_SHORT: STUDENT_ORG_NAME_SHORT},
            path=self.path,
            params=self.query_params
        )

        assert response.status_code == HTTP_FORBIDDEN, \
            f"타 도메인 클라이언트의 진도 조회 접근이 차단되지 않았습니다. 실제 코드: {response.status_code}"
        print(f"\n[INFO] Permission 검증 성공: 타 도메인 클라이언트 진도 조회 시도 차단({HTTP_FORBIDDEN} Forbidden).")

    def test_get_study_progress_unauthorized_without_token(self, dashboard_client):
        """[Permission-Unauthorized] 인증 토큰(Authorization)이 유실된 유령 유저 접근 시 403 Forbidden 차단 검증"""

        original_auth = dashboard_client.session.headers.pop("Authorization", None)

        try:
            response = dashboard_client.get(
                headers={HEADER_ORG_NAME_SHORT: STUDENT_ORG_NAME_SHORT},
                path=self.path,
                params=self.query_params
            )
            assert response.status_code == HTTP_FORBIDDEN, \
                f"토큰이 누락된 사용자의 진도 조회가 차단되지 않았습니다. 실제 코드: {response.status_code}"
            print(f"\n[INFO] Permission 검증 성공: 토큰 누락 유저의 진도 조회 시도 차단({HTTP_FORBIDDEN} Forbidden).")
        finally:
            if original_auth:
                dashboard_client.session.headers["Authorization"] = original_auth