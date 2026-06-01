import pytest

from part1_api_automation.constants import *


SUMMARY_DATE_START = "2026-05-18"
SUMMARY_DATE_END = "2026-05-18"
TODAY_DATE = "2026-05-18"


# 클래스 홈-대시보드-수업 일정-일주일
class TestClassHomeDashboardScheduleSummary:
    """클래스 홈 대시보드 수업 일정-일주일 API 검증"""

    PATH = "/schedule/summary"

    # 수업 일정-일주일 조회
    def test_returns_schedule_summary_days_when_required_params_are_valid(
        self,
        classroom_client,
        classroom_id,
    ):
        """
        [Positive] 클래스 홈 대시보드의 수업 일정-일주일 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 수업 일정 데이터가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: classroom_id,
            DATE_START: SUMMARY_DATE_START,
            DATE_END: SUMMARY_DATE_END,
        }

        response = classroom_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
        summary = response.json()
        assert isinstance(summary, dict)
        assert isinstance(summary.get("days"), list)


class TestClassHomeDashboardScheduleSummaryNegative:
    """클래스 홈 대시보드 수업 일정-일주일 API 네거티브 검증"""

    PATH = "/schedule/summary"

    @pytest.mark.parametrize(
        "missing_param, base_params",
        [
            (
                CLASSROOM_ID,
                {
                    DATE_START: SUMMARY_DATE_START,
                    DATE_END: SUMMARY_DATE_END,
                },
            ),
            (
                DATE_START,
                {
                    DATE_END: SUMMARY_DATE_END,
                },
            ),
            (
                DATE_END,
                {
                    DATE_START: SUMMARY_DATE_START,
                },
            ),
        ],
        ids=["missing_classroom_id", "missing_date_start", "missing_date_end"],
    )
    def test_returns_422_when_required_param_is_missing(
        self,
        classroom_client,
        classroom_id,
        missing_param,
        base_params,
    ):
        """
        [Negative] 클래스 홈 대시보드의 수업 일정-일주일 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        if missing_param == CLASSROOM_ID:
            params = base_params
        else:
            params = {
                CLASSROOM_ID: classroom_id,
                **base_params,
            }

        response = classroom_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY

    @pytest.mark.parametrize(
        "invalid_params",
        [
            {
                DATE_START: "abc",
                DATE_END: SUMMARY_DATE_END,
            },
            {
                DATE_START: SUMMARY_DATE_START,
                DATE_END: "2026-13-99",
            },
        ],
        ids=["invalid_date_start", "invalid_date_end"],
    )
    def test_returns_422_when_date_param_is_invalid(
        self,
        classroom_client,
        classroom_id,
        invalid_params,
    ):
        """
        [Negative] 클래스 홈 대시보드의 수업 일정-일주일 API를 호출한다.
        잘못된 날짜 형식을 전달했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: classroom_id,
            **invalid_params,
        }

        response = classroom_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY

    def test_returns_409_when_date_start_is_after_date_end(
        self,
        classroom_client,
        classroom_id,
    ):
        """
        [Negative] 클래스 홈 대시보드의 수업 일정-일주일 API를 호출한다.
        date_start가 date_end보다 클 때 409 Conflict가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: classroom_id,
            DATE_START: "2026-05-19",
            DATE_END: "2026-05-18",
        }

        response = classroom_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_CONFLICT

# 클래스 홈-대시보드-수업 일정-오늘
class TestClassHomeDashboardScheduleToday:
    """클래스 홈 대시보드 수업 일정-오늘 API 검증"""

    PATH = "/schedule/by_date"

    # 수업 일정-오늘 조회
    def test_returns_today_schedule_list_when_required_params_are_valid(
        self,
        classroom_client,
        classroom_id,
    ):
        """
        [Positive] 클래스 홈 대시보드의 수업 일정-오늘 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 수업 일정 데이터가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: classroom_id,
            DATE: TODAY_DATE,
        }

        response = classroom_client.get(self.PATH, params=params)

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        schedules_by_date = response.json()
        assert isinstance(schedules_by_date, list)

        # DEBUG : 오늘의 일정 출력
        for schedule_by_date in schedules_by_date:
            print("\n오늘의 일정 출력:")
            for schedule in schedule_by_date.get("schedules", []):
                print(schedule.get("summary"))


# 클래스 홈-대시보드-게시판
class TestClassHomeDashboardArticle:
    """클래스 홈 대시보드 게시판 API 검증"""

    DASHBOARD_ARTICLE_SORT_BY = "created_desc"
    DASHBOARD_ARTICLE_SKIP = 0
    DASHBOARD_ARTICLE_COUNT = 3
    DASHBOARD_ARTICLE_KEYS = {
        "id",
        "title",
        "user",
        "created",
    }

    def _path(self, classroom_id):
        return f"/classroom/{classroom_id}/article"

    # 게시판 목록 조회
    def test_returns_articles_with_required_fields_when_paging_params_are_valid(
        self,
        classroom_client,
        classroom_id,
    ):
        """
        [Positive] 클래스 홈 대시보드의 게시판 API를 호출한다.
        정렬/페이징 파라미터를 모두 전달했을 때 200 OK와 게시글 목록이 반환되는지 검증한다.
        """
        path = self._path(classroom_id)
        params = {
            "sort_by": self.DASHBOARD_ARTICLE_SORT_BY,
            "skip": self.DASHBOARD_ARTICLE_SKIP,
            COUNT: self.DASHBOARD_ARTICLE_COUNT,
        }

        response = classroom_client.get(path, params=params)

        if response.status_code != HTTP_OK:
            print(f"\n요청 주소: {classroom_client._build_url(path)}")
            print(f"응답 내용: {response.text}")

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        articles = response.json()
        assert isinstance(articles, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(articles) <= self.DASHBOARD_ARTICLE_COUNT, "응답 데이터 개수가 요청 count보다 많습니다."

        for article in articles:
            assert isinstance(article, dict), "게시글 데이터가 dict 형식이 아닙니다."
            assert self.DASHBOARD_ARTICLE_KEYS.issubset(article.keys()), "게시글 데이터에 필수 필드가 없습니다."


class TestClassHomeDashboardArticleNegative:
    """클래스 홈 대시보드 게시판 API 네거티브 검증"""

    DASHBOARD_ARTICLE_SKIP = 0
    DASHBOARD_ARTICLE_COUNT = 3

    def _path(self, classroom_id):
        return f"/classroom/{classroom_id}/article"

    @pytest.mark.parametrize(
        "sort_by",
        [
            "invalid_sort",
            "",
        ],
        ids=["invalid_sort_by", "empty_sort_by"],
    )
    def test_returns_422_when_sort_by_is_invalid(
        self,
        classroom_client,
        classroom_id,
        sort_by,
    ):
        """
        [Negative] 클래스 홈 대시보드의 게시판 API를 호출한다.
        잘못된 sort_by를 전달했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        path = self._path(classroom_id)
        params = {
            "sort_by": sort_by,
            "skip": self.DASHBOARD_ARTICLE_SKIP,
            COUNT: self.DASHBOARD_ARTICLE_COUNT,
        }

        response = classroom_client.get(path, params=params)

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY

    @pytest.mark.parametrize(
        "invalid_params",
        [
            {
                "skip": -1,
                COUNT: DASHBOARD_ARTICLE_COUNT,
            },
            {
                "skip": DASHBOARD_ARTICLE_SKIP,
                COUNT: "abc",
            },
            {
                "skip": DASHBOARD_ARTICLE_SKIP,
                COUNT: -1,
            },
        ],
        ids=["negative_skip", "invalid_count_type", "negative_count"],
    )
    def test_returns_422_when_paging_param_is_invalid(
        self,
        classroom_client,
        classroom_id,
        invalid_params,
    ):
        """
        [Negative] 클래스 홈 대시보드의 게시판 API를 호출한다.
        잘못된 페이징 값을 전달했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        path = self._path(classroom_id)
        params = {
            "sort_by": "created_desc",
            **invalid_params,
        }

        response = classroom_client.get(path, params=params)

        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY


class TestClassHomeDashboardArticleBoundary:
    """클래스 홈 대시보드 게시판 API 경계값 검증"""

    DASHBOARD_ARTICLE_SORT_BY = "created_desc"
    DASHBOARD_ARTICLE_SKIP = 0

    def _path(self, classroom_id):
        return f"/classroom/{classroom_id}/article"

    def test_returns_empty_articles_when_count_is_zero(
        self,
        classroom_client,
        classroom_id,
    ):
        """
        [Boundary] 클래스 홈 대시보드의 게시판 API를 호출한다.
        count=0을 전달했을 때 200 OK와 빈 게시글 목록이 반환되는지 검증한다.
        """
        path = self._path(classroom_id)
        params = {
            "sort_by": self.DASHBOARD_ARTICLE_SORT_BY,
            "skip": self.DASHBOARD_ARTICLE_SKIP,
            COUNT: 0,
        }

        response = classroom_client.get(path, params=params)

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
        assert response.json() == []
