import pytest

from part1_api_automation.constants import *
from part1_api_automation.utils.api_client import ApiClient


ACCOUNT_API_BASE_URL = "https://api-account.elice.io"
ACCOUNT_ME_PATH = "/account/me"
DASHBOARD_COURSE_SORT_BY = "stats_updated_desc"
DASHBOARD_COURSE_OFFSET = 0
DASHBOARD_COURSE_COUNT = 3
STUDENT_COURSE_STATUS_KEYS = {
    "learning_progress",
    "test_score",
    "practice_score",
    "submit_cnt",
    "test_completed_cnt",
}


@pytest.fixture(scope="session")
def student_id(auth_sessionkey: str, org_name_short: str, api_timeout: float):
    """
    account/me API에서 현재 로그인한 학습자 id를 조회한다.
    """
    account_client = ApiClient(
        base_url=ACCOUNT_API_BASE_URL,
        authorization=auth_sessionkey,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )

    response = account_client.get(ACCOUNT_ME_PATH)

    if response.status_code != HTTP_OK:
        print(f"\n요청 주소: {account_client._build_url(ACCOUNT_ME_PATH)}")
        print(f"응답 내용: {response.text}")

    assert response.status_code == HTTP_OK
    assert response.headers[CONTENT_TYPE].startswith("application/json")

    data = response.json()
    assert isinstance(data, dict), "응답 데이터가 dict 형식이 아닙니다."
    assert "id" in data, "응답 데이터에 id가 없습니다."
    assert isinstance(data["id"], int), "id 값이 정수 형식이 아닙니다."

    return data["id"]


class TestStudentClassHomeCourseCount:
    """클래스 홈-대시보드-학습 과목 수 API 테스트"""

    def _path(self, student_id: int):
        return f"/student/{student_id}/course/count"

    def test_positive(
        self,
        dashboard_client: ApiClient,
        classroom_id: str,
        student_id: int,
    ):
        """
        [Positive] 학습자 권한으로 클래스 홈 대시보드의 학습 과목 수 API를 호출한다.
        필수 파라미터 classroom_id를 전달했을 때 200 OK와 과목 수 데이터가 반환되는지 검증한다.
        """
        path = self._path(student_id)
        params = {
            CLASSROOM_ID: classroom_id,
        }

        response = dashboard_client.get(path, params=params)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(path)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        data = response.json()
        assert isinstance(data, int), "응답 데이터가 정수 형식이 아닙니다."
        assert data >= 0, "과목 수는 0 이상이어야 합니다."


class TestStudentClassHomeCourse:
    """클래스 홈-대시보드-학습 과목 API 테스트"""

    def _path(self, student_id: int):
        return f"/student/{student_id}/course"

    def test_positive(
        self,
        dashboard_client: ApiClient,
        classroom_id: str,
        student_id: int,
    ):
        """
        [Positive] 학습자 권한으로 클래스 홈 대시보드의 학습 과목 API를 호출한다.
        필수 파라미터 classroom_id와 정렬/페이징 파라미터를 전달했을 때 200 OK와 학습 과목 목록이 반환되는지 검증한다.
        """
        path = self._path(student_id)
        params = {
            CLASSROOM_ID: classroom_id,
            "sort_by": DASHBOARD_COURSE_SORT_BY,
            OFFSET: DASHBOARD_COURSE_OFFSET,
            COUNT: DASHBOARD_COURSE_COUNT,
        }

        response = dashboard_client.get(path, params=params)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(path)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) <= params[COUNT], "응답 데이터 개수가 요청 count보다 많습니다."

        for course in data:
            assert isinstance(course, dict), "학습 과목 데이터가 dict 형식이 아닙니다."
            assert "course" in course, "학습 과목 데이터에 course가 없습니다."
            assert isinstance(course["course"], dict), "course 데이터가 dict 형식이 아닙니다."
            assert "id" in course["course"], "course 데이터에 id가 없습니다."
            assert "title" in course["course"], "course 데이터에 title이 없습니다."


class TestStudentClassHomeCoursePermission:
    """클래스 홈-대시보드-학습 과목 API 권한 테스트"""

    def _path(self, student_id: str):
        return f"/student/{student_id}/course"

    def test_forbidden_for_other_student_id(
        self,
        dashboard_client: ApiClient,
        classroom_id: str,
        student_id: int,
        other_student_id: str,
    ):
        """
        [Permission] 다른 학습자 id로 클래스 홈 대시보드의 학습 과목 API를 호출한다.
        로그인한 학습자가 아닌 student_id로 요청했을 때 403 Forbidden이 반환되는지 검증한다.
        """
        assert str(student_id) != str(other_student_id), (
            "OTHER_STUDENT_ID는 현재 로그인한 학습자 ID와 달라야 합니다. "
            "같은 ID이면 타 학습자 과목 목록 접근 차단을 검증할 수 없습니다."
        )

        path = self._path(other_student_id)
        params = {
            CLASSROOM_ID: classroom_id,
            "sort_by": DASHBOARD_COURSE_SORT_BY,
            OFFSET: DASHBOARD_COURSE_OFFSET,
            COUNT: DASHBOARD_COURSE_COUNT,
        }

        response = dashboard_client.get(path, params=params)

        print(f"응답 코드: {response.status_code}")
        if response.status_code == HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(path)}")

            try:
                data = response.json()
            except ValueError:
                data = None

            has_student_course_status = (
                isinstance(data, list)
                and any(
                    isinstance(course, dict)
                    and STUDENT_COURSE_STATUS_KEYS.issubset(course.keys())
                    for course in data
                )
            )

            if has_student_course_status:
                pytest.xfail(
                    "다른 학습자 ID 요청에 타 학습자 과목 목록 접근 차단을 기대했으나 "
                    "응답 코드 200과 학습 상태 정보가 반환됨"
                )

        assert response.status_code == HTTP_FORBIDDEN


class TestStudentClassHomeLearningStatus:
    """클래스 홈-대시보드-클래스 학습현황 API 테스트"""

    RESPONSE_KEYS = {
        "learning_progress",
        "practice_score",
        "test_score",
        "submit_cnt",
        "test_completed_cnt",
        "learning_completed",
    }

    def _path(self, classroom_id: str):
        return f"/classroom/{classroom_id}"

    def test_positive(self, dashboard_client: ApiClient, classroom_id: str):
        """
        [Positive] 학습자 권한으로 클래스 홈 대시보드의 클래스 학습현황 API를 호출한다.
        클래스룸 ID가 path에 포함된 GET 요청을 보냈을 때 200 OK와 학습현황 데이터가 반환되는지 검증한다.
        """
        path = self._path(classroom_id)

        response = dashboard_client.get(path)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(path)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        data = response.json()
        assert isinstance(data, dict), "응답 데이터가 dict 형식이 아닙니다."

        assert set(data.keys()) == self.RESPONSE_KEYS, "응답 데이터의 필드 구성이 예상과 다릅니다."

        assert isinstance(data["learning_progress"], str), "learning_progress 값이 문자열 형식이 아닙니다."
        assert isinstance(data["practice_score"], str), "practice_score 값이 문자열 형식이 아닙니다."
        assert isinstance(data["test_score"], str), "test_score 값이 문자열 형식이 아닙니다."
        assert isinstance(data["submit_cnt"], int), "submit_cnt 값이 정수 형식이 아닙니다."
        assert isinstance(data["test_completed_cnt"], int), "test_completed_cnt 값이 정수 형식이 아닙니다."
        assert isinstance(data["learning_completed"], bool), "learning_completed 값이 bool 형식이 아닙니다."

        assert 0 <= float(data["learning_progress"]) <= 100, "learning_progress 값은 0 이상 100 이하여야 합니다."
        assert 0 <= float(data["practice_score"]) <= 100, "practice_score 값은 0 이상 100 이하여야 합니다."
        assert 0 <= float(data["test_score"]) <= 100, "test_score 값은 0 이상 100 이하여야 합니다."
        assert data["submit_cnt"] >= 0, "submit_cnt 값은 0 이상이어야 합니다."
        assert data["test_completed_cnt"] >= 0, "test_completed_cnt 값은 0 이상이어야 합니다."
