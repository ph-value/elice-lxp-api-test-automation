from part1_api_automation.constants import *


SUMMARY_DATE_START = "2026-05-18"
SUMMARY_DATE_END = "2026-05-18"
TODAY_DATE = "2026-05-18"


# 클래스 홈-대시보드-수업 일정-일주일
class TestClassHomeDashboardScheduleSummaryPositive:
    """정상 조회 - 학습자/교육자 공통"""

    # 수업 일정-일주일 조회
    def test_get_class_home_dashboard_schedule_summary(self, classroom_client, classroom_id):
        """
        [Positive] 클래스 홈 대시보드의 수업 일정-일주일 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 수업 일정 데이터가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: classroom_id,
            DATE_START: SUMMARY_DATE_START,
            DATE_END: SUMMARY_DATE_END,
        }

        response = classroom_client.get("/schedule/summary", params=params)

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
        summary = response.json()
        assert isinstance(summary, dict)
        assert isinstance(summary.get("days"), list)

# 클래스 홈-대시보드-수업 일정-오늘
class TestClassHomeDashboardScheduleTodayPositive:
    """정상 조회 - 학습자/교육자 공통"""

    # 수업 일정-오늘 조회
    def test_get_class_home_dashboard_schedule_today(self, classroom_client, classroom_id):
        """
        [Positive] 클래스 홈 대시보드의 수업 일정-오늘 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 수업 일정 데이터가 반환되는지 검증한다.
        """
        params = {
            CLASSROOM_ID: classroom_id,
            DATE: TODAY_DATE,
        }

        response = classroom_client.get("/schedule/by_date", params=params)

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        schedules_by_date = response.json()
        assert isinstance(schedules_by_date, list)

        # DEBUG : 오늘의 일정 출력
        for schedule_by_date in schedules_by_date:
            print("\n오늘의 일정 출력:")
            for schedule in schedule_by_date.get("schedules", []):
                print(schedule.get("summary"))

