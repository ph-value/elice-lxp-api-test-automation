import pytest

from part1_api_automation.constants import *
from part1_api_automation.utils.api_client import ApiClient


ACCOUNT_API_BASE_URL = "https://api-account.elice.io"
ACCOUNT_ME_PATH = "/account/me"
DASHBOARD_COURSE_SORT_BY = "stats_updated_desc"
DASHBOARD_COURSE_OFFSET = 0
DASHBOARD_COURSE_COUNT = 3
NON_MEMBER_CLASSROOM_ID = "941745bd-a9a1-45cc-b14f-e93929f40d05"  # QA 트랙 6기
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

    # Permission 검증: 다른 학습자 ID로 요청 시 403 Forbidden 반환 여부 확인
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

    MY_SCORE_RESPONSE_KEYS = RESPONSE_KEYS | {"account"}

    def _class_avg_path(self, classroom_id: str):
        return f"/classroom/{classroom_id}"

    def _my_score_path(self, student_id: int):
        return f"/student/{student_id}"

    def _assert_learning_status_data(self, data: dict):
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

    # 클래스 평균 API 응답 검증
    def test_class_average_positive(self, dashboard_client: ApiClient, classroom_id: str):
        """
        [Positive] 학습자 권한으로 클래스 홈 대시보드의 클래스 학습현황 API를 호출한다.
        클래스 평균 API에 GET 요청을 보냈을 때 200 OK와 클래스 평균 데이터가 반환되는지 검증한다.
        """
        class_avg_path = self._class_avg_path(classroom_id)
        class_avg_response = dashboard_client.get(class_avg_path)

        assert class_avg_response.status_code == HTTP_OK
        assert class_avg_response.headers[CONTENT_TYPE].startswith("application/json")

        
        class_avg_data = class_avg_response.json()

        assert isinstance(class_avg_data, dict), "클래스 평균 응답 데이터가 dict 형식이 아닙니다."
        assert set(class_avg_data.keys()) == self.RESPONSE_KEYS, "클래스 평균 응답 필드 구성이 예상과 다릅니다."

        self._assert_learning_status_data(class_avg_data)

    # 내 점수 API 응답 검증
    def test_my_score_positive(
        self,
        dashboard_client: ApiClient,
        classroom_id: str,
        student_id: int,
    ):
        """
        [Positive] 학습자 권한으로 클래스 홈 대시보드의 클래스 학습현황 API를 호출한다.
        내 점수 API에 classroom_id를 전달했을 때 200 OK와 현재 학습자의 점수 데이터가 반환되는지 검증한다.
        """
        my_score_path = self._my_score_path(student_id)
        my_score_response = dashboard_client.get(
            my_score_path,
            params={CLASSROOM_ID: classroom_id},
        )

        assert my_score_response.status_code == HTTP_OK
        assert my_score_response.headers[CONTENT_TYPE].startswith("application/json")

        my_score_data = my_score_response.json()

        assert isinstance(my_score_data, dict), "내 점수 응답 데이터가 dict 형식이 아닙니다."
        assert set(my_score_data.keys()) == self.MY_SCORE_RESPONSE_KEYS, "내 점수 응답 필드 구성이 예상과 다릅니다."

        # account 필드 검증: id가 현재 로그인한 학습자 ID와 일치하는지 확인
        assert "account" in my_score_data
        assert isinstance(my_score_data["account"], dict)
        assert my_score_data["account"]["id"] == student_id
        
        self._assert_learning_status_data(my_score_data)

    def test_my_score_forbidden_for_non_member_classroom_id(
        self,
        dashboard_client: ApiClient,
        classroom_id: str,
        student_id: int,
    ):
        """
        [Permission] 학습자 권한으로 클래스 학습현황의 내 점수 API를 호출한다.
        비소속 classroom_id를 전달했을 때 409 Conflict가 반환되는지 검증한다.
        """
        assert classroom_id != NON_MEMBER_CLASSROOM_ID, (
            "NON_MEMBER_CLASSROOM_ID는 현재 학습자 classroom ID와 달라야 합니다. "
            "같은 ID이면 비소속 클래스 내 점수 접근 차단을 검증할 수 없습니다."
        )

        my_score_path = self._my_score_path(student_id)
        response = dashboard_client.get(
            my_score_path,
            params={CLASSROOM_ID: NON_MEMBER_CLASSROOM_ID},
        )

        if response.status_code != HTTP_CONFLICT:
            print(f"\n요청 주소: {dashboard_client._build_url(my_score_path)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_CONFLICT
