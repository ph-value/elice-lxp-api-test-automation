import pytest

from part1_api_automation.constants import *
from part1_api_automation.utils.api_client import ApiClient


DASHBOARD_COURSE_OFFSET = 0
DASHBOARD_COURSE_COUNT = 3

# 클래스 학습현황 그래프를 구성하는 두 개의 값: 평균 실습 점수, 평균 테스트 점수
DASHBOARD_HISTOGRAM_STATS_TYPE = "stats_type"
DASHBOARD_HISTOGRAM_STATS_TYPES = ("practice_score", "test_score")
DASHBOARD_HISTOGRAM_INVALID_STATS_TYPES = ("invalid_stats_type", "")

# 현재 세션 사용자가 소속되지 않은 권한 검증용 클래스: QA 트랙 6기
FORBIDDEN_CLASSROOM_ID = "941745bd-a9a1-45cc-b14f-e93929f40d05"
FORBIDDEN_CLASSROOM_NAME = "QA 트랙 6기"


class TestEducatorClassHomeCourseCount:
    """클래스 홈-대시보드-학습 과목 수 API 테스트"""

    PATH = "/course/count"

    def test_positive(
        self,
        dashboard_client: ApiClient,
        educator_classroom_id: str,
    ):
        """
        [Positive] 교육자 권한으로 클래스 홈 대시보드의 학습 과목 수 API를 호출한다.
        필수 파라미터 classroom_id를 전달했을 때 200 OK와 과목 수 데이터가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: educator_classroom_id,
        }

        response = dashboard_client.get(self.PATH, params=params)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(self.PATH)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        data = response.json()
        assert isinstance(data, int), "응답 데이터가 정수 형식이 아닙니다."
        assert data >= 0, "과목 수는 0 이상이어야 합니다."


class TestEducatorClassHomeCourseCountPermission:
    """권한 검증 - 학습 과목 수 조회 접근 제어"""

    PATH = "/course/count"

    @pytest.mark.xfail(
        reason="무권한 classroom_id로 dashboard API 조회 시 403이 기대되나 현재 200이 반환됨",
        strict=True,
    )
    def test_forbidden_without_classroom_permission(
        self,
        dashboard_client: ApiClient,
    ):
        """
        [Permission] 소속되지 않은 classroom_id로 클래스 홈 대시보드의 학습 과목 수 API를 호출한다.
        무권한 클래스에 요청했을 때 403 Forbidden이 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: FORBIDDEN_CLASSROOM_ID,
        }

        response = dashboard_client.get(self.PATH, headers={
            HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT,
        }, params=params)

        print(f"\n[무권한 클래스] 요청 주소: {dashboard_client._build_url(self.PATH)}")
        print(f"[무권한 클래스] 요청 클래스: {FORBIDDEN_CLASSROOM_NAME}")
        print(f"[무권한 클래스] 요청 파라미터: {params}")
        print(f"[무권한 클래스] 응답 코드: {response.status_code}")

        assert response.status_code == HTTP_FORBIDDEN


class TestEducatorClassHomeCourse:
    """클래스 홈-대시보드-학습 과목 API 테스트"""

    PATH = "/course"

    def test_positive(
        self,
        dashboard_client: ApiClient,
        educator_classroom_id: str,
    ):
        """
        [Positive] 교육자 권한으로 클래스 홈 대시보드의 학습 과목 API를 호출한다.
        필수 파라미터 classroom_id와 페이징 파라미터를 전달했을 때 200 OK와 학습 과목 목록이 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: educator_classroom_id,
            OFFSET: DASHBOARD_COURSE_OFFSET,
            COUNT: DASHBOARD_COURSE_COUNT,
        }

        response = dashboard_client.get(self.PATH, params=params)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(self.PATH)}")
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


class TestEducatorClassHomeCoursePermission:
    """권한 검증 - 학습 과목 조회 접근 제어"""

    PATH = "/course"

    @pytest.mark.xfail(
        reason="무권한 classroom_id로 dashboard API 조회 시 403이 기대되나 현재 200이 반환됨",
        strict=True,
    )
    def test_forbidden_without_classroom_permission(
        self,
        dashboard_client: ApiClient,
    ):
        """
        [Permission] 소속되지 않은 classroom_id로 클래스 홈 대시보드의 학습 과목 API를 호출한다.
        무권한 클래스에 요청했을 때 403 Forbidden이 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: FORBIDDEN_CLASSROOM_ID,
            OFFSET: DASHBOARD_COURSE_OFFSET,
            COUNT: DASHBOARD_COURSE_COUNT,
        }

        response = dashboard_client.get(self.PATH, params=params)

        print(f"\n[무권한 클래스] 요청 주소: {dashboard_client._build_url(self.PATH)}")
        print(f"[무권한 클래스] 요청 클래스: {FORBIDDEN_CLASSROOM_NAME}")
        print(f"[무권한 클래스] 요청 파라미터: {params}")
        print(f"[무권한 클래스] 응답 코드: {response.status_code}")

        assert response.status_code == HTTP_FORBIDDEN


class TestEducatorClassHomeHistogram:
    """클래스 홈-대시보드-클래스 학습현황(그래프) API 테스트"""

    PATH = "/histogram"

    @pytest.mark.parametrize("stats_type", DASHBOARD_HISTOGRAM_STATS_TYPES)
    def test_positive(
        self,
        dashboard_client: ApiClient,
        educator_classroom_id: str,
        stats_type: str,
    ):
        """
        [Positive] 교육자 권한으로 클래스 홈 대시보드의 클래스 학습현황 그래프 API를 호출한다.
        classroom_id와 stats_type을 전달했을 때 200 OK와 히스토그램 데이터가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: educator_classroom_id,
            DASHBOARD_HISTOGRAM_STATS_TYPE: stats_type,
        }

        response = dashboard_client.get(self.PATH, params=params)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {dashboard_client._build_url(self.PATH)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        data = response.json()
        assert isinstance(data, (dict, list)), "응답 데이터가 dict 또는 list 형식이 아닙니다."

        if isinstance(data, list):
            for histogram in data:
                assert isinstance(histogram, dict), "히스토그램 데이터가 dict 형식이 아닙니다."


class TestEducatorClassHomeHistogramNegative:
    """클래스 홈-대시보드-클래스 학습현황(그래프) API 네거티브 테스트"""

    PATH = "/histogram"

    @pytest.mark.needs_spec
    def test_missing_stats_type_current_behavior(
        self,
        dashboard_client: ApiClient,
        educator_classroom_id: str,
    ):
        """
        [Needs Spec] stats_type을 누락하고 클래스 학습현황 그래프 API를 호출한다.
        stats_type 필수 여부 및 기본값 정책이 미확정된 현재 동작을 기록한다.
        """
        params = {
            CLASSROOM_ID: educator_classroom_id,
        }

        response = dashboard_client.get(self.PATH, params=params)

        print(f"\n[stats_type 누락] 요청 주소: {dashboard_client._build_url(self.PATH)}")
        print(f"[stats_type 누락] 요청 파라미터: {params}")
        print(f"[stats_type 누락] 응답 코드: {response.status_code}")
        print(f"[stats_type 누락] 응답 내용: {response.text}")

        assert response.status_code == HTTP_OK

    @pytest.mark.parametrize(
        "stats_type",
        DASHBOARD_HISTOGRAM_INVALID_STATS_TYPES,
        ids=["invalid_stats_type", "empty_stats_type"],
    )
    def test_invalid_stats_type(
        self,
        dashboard_client: ApiClient,
        educator_classroom_id: str,
        stats_type: str,
    ):
        """
        [Negative] 잘못된 stats_type으로 클래스 학습현황 그래프 API를 호출한다.
        허용되지 않는 stats_type 값 또는 빈 값을 전달했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: educator_classroom_id,
            DASHBOARD_HISTOGRAM_STATS_TYPE: stats_type,
        }

        response = dashboard_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY

    def test_missing_classroom_id(
        self,
        dashboard_client: ApiClient,
    ):
        """
        [Negative] classroom_id를 누락하고 클래스 학습현황 그래프 API를 호출한다.
        필수 파라미터 classroom_id를 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        params = {
            DASHBOARD_HISTOGRAM_STATS_TYPE: DASHBOARD_HISTOGRAM_STATS_TYPES[0],
        }

        response = dashboard_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY


class TestEducatorClassHomeHistogramPermission:
    """권한 검증 - 클래스 학습현황 그래프 조회 접근 제어"""

    PATH = "/histogram"

    @pytest.mark.xfail(
        reason="무권한 classroom_id로 dashboard API 조회 시 403이 기대되나 현재 200이 반환됨",
        strict=True,
    )
    @pytest.mark.parametrize("stats_type", DASHBOARD_HISTOGRAM_STATS_TYPES)
    def test_forbidden_without_classroom_permission(
        self,
        dashboard_client: ApiClient,
        stats_type: str,
    ):
        """
        [Permission] 소속되지 않은 classroom_id로 클래스 학습현황 그래프 API를 호출한다.
        무권한 클래스에 요청했을 때 403 Forbidden이 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: FORBIDDEN_CLASSROOM_ID,
            DASHBOARD_HISTOGRAM_STATS_TYPE: stats_type,
        }

        response = dashboard_client.get(self.PATH, params=params)

        print(f"\n[무권한 클래스] 요청 주소: {dashboard_client._build_url(self.PATH)}")
        print(f"[무권한 클래스] 요청 클래스: {FORBIDDEN_CLASSROOM_NAME}")
        print(f"[무권한 클래스] 요청 파라미터: {params}")
        print(f"[무권한 클래스] 응답 코드: {response.status_code}")

        assert response.status_code == HTTP_FORBIDDEN
