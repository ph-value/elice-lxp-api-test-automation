import pytest
from part1_api_automation.constants import (
    STUDENT_ORG_NAME_SHORT,
    HEADER_ORG_NAME_SHORT,
    HTTP_OK,
    HTTP_FORBIDDEN
)


class TestStudentDashboardLectureProgress:
    """수업 별 학습 현황 조회 API의 정상(Positive) 및 권한(Permission) 통합 테스트 클래스"""

    @pytest.fixture(autouse=True)
    def setup_params(self, student_id):
        """실제 작동이 검증된 백 데이터 기반의 경로 및 파라미터 세팅"""
        self.path = f"/student/{student_id}/lecture"
        self.query_params = {
            "classroom_id": "11968486-1a7b-4105-8ae3-b397ea4f54a7",
            "course_id": 767828,
            "filter_parent_lecture_id": None,
            "offset": 0,
            "count": 40
        }
        self.expected_titles = [
            "01 테스팅 개념",
            "02 테스팅 프로세스",
            "03 테스트 설계 및 관리",
            "04 SDLC 정의",
            "05 SDLC 단계별 QA 역할",
            "챕터 테스트"
        ]

    def test_get_student_lecture_progress_success(self, dashboard_client):
        """[Positive] 학습자 본인의 자격으로 수업 별 학습 현황_평균 학습 진행률_평균 실습 자료 점수_ 테스트 점수를 확인하는 시나리오"""
        response = dashboard_client.get(
            headers={HEADER_ORG_NAME_SHORT: STUDENT_ORG_NAME_SHORT},
            path=self.path,
            params={**self.query_params}
        )

        assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
        
        res_json = response.json()
        assert isinstance(res_json, list), "응답 데이터가 배열(List) 형식이 아닙니다."

        for title in self.expected_titles:
            matched_lecture = next(
                (item for item in res_json if item.get("lecture", {}).get("title") == title), 
                None
            )
            assert matched_lecture is not None, f"응답 데이터에서 수업 [{title}]를 찾을 수 없습니다."
            
            progress = matched_lecture.get("learning_progress")
            practice = matched_lecture.get("practice_score")
            test = matched_lecture.get("test_score")
            
            assert progress is not None, f"[{title}]의 학습 진행률 데이터가 누락되었습니다."
            try:
                float_progress = float(progress)
                assert 0.0 <= float_progress <= 100.0, f"[{title}]의 학습 진행률이 범위를 벗어났습니다 ({progress}%)"
            except ValueError:
                pytest.fail(f"[{title}]의 학습 진행률이 올바른 숫자 형식이 아닙니다 ({progress})")
                
            if practice is not None:
                try:
                    float_practice = float(practice)
                    assert 0.0 <= float_practice <= 100.0, f"[{title}]의 실습 점수가 범위를 벗어났습니다 ({practice}점)"
                except ValueError:
                    pytest.fail(f"[{title}]의 실습 점수가 올바른 숫자 형식이 아닙니다 ({practice})")
                    
            if test is not None:
                try:
                    float_test = float(test)
                    assert 0.0 <= float_test <= 100.0, f"[{title}]의 테스트 점수가 범위를 벗어났습니다 ({test}점)"
                except ValueError:
                    pytest.fail(f"[{title}]의 테스트 점수가 올바른 숫자 형식이 아닙니다 ({test})")


    def test_get_lecture_progress_forbidden_for_non_dashboard_client(self, course_client):
        """[Permission-NotFound] 대시보드 권한이 없는 코스 클라이언트(course_client) 진입 시 원천 차단(404) 검증"""
        response = course_client.get(
            headers={HEADER_ORG_NAME_SHORT: STUDENT_ORG_NAME_SHORT},
            path=self.path,
            params={**self.query_params}
        )


        assert response.status_code == 404, \
            f"타 도메인 클라이언트의 수업 별 현황 조회 접근이 차단되지 않았습니다. 실제 코드: {response.status_code}"
        print(f"\n[INFO] Permission 검증 성공: 타 도메인 클라이언트의 수업 별 현황 조회 시도 차단(404 Not Found).")

    def test_get_lecture_progress_unauthorized_without_token(self, dashboard_client):
        """[Permission-Unauthorized] 인증 토큰(Authorization)이 유실된 유령 유저 접근 시 403 Forbidden 차단 검증"""
        original_auth = dashboard_client.session.headers.pop("Authorization", None)

        try:
            response = dashboard_client.get(
                headers={HEADER_ORG_NAME_SHORT: STUDENT_ORG_NAME_SHORT},
                path=self.path,
                params={**self.query_params}
            )
            assert response.status_code == HTTP_FORBIDDEN, \
                f"토큰이 누락된 사용자의 수업 별 현황 조회가 차단되지 않았습니다. 실제 코드: {response.status_code}"
            print(f"\n[INFO] Permission 검증 성공: 토큰 누락 유저의 수업 별 현황 조회 시도 차단({HTTP_FORBIDDEN} Forbidden).")
        finally:
            if original_auth:
                dashboard_client.session.headers["Authorization"] = original_auth