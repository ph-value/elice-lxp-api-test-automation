from part1_api_automation.constants import *


# 클래스 홈-대시보드-수업 일정-일주일
def test_get_class_home_dashboard_schedule_summary(classroom_client, classroom_id):
    """
    [Positive] 학습자/교육자 권한으로 클래스 홈 대시보드의 수업 일정-일주일 API를 호출한다.
    필수 파라미터 classroom_id를 전달했을 때 200 OK와 수업 일정 데이터가 반환되는지 검증한다.
    """
    params = {
        CLASSROOM_ID: classroom_id,
        DATE_START: "2026-05-18",
        DATE_END: "2026-05-18",
    }

    response = classroom_client.get("/schedule/summary", params=params)

    assert response.status_code == HTTP_OK
    assert response.headers[CONTENT_TYPE].startswith("application/json")

# 클래스 홈-대시보드-수업 일정-오늘
def test_get_class_home_dashboard_schedule_today(classroom_client, classroom_id):
    """
    [Positive] 학습자/교육자 권한으로 클래스 홈 대시보드의 수업 일정-오늘 API를 호출한다.
    필수 파라미터 classroom_id를 전달했을 때 200 OK와 수업 일정 데이터가 반환되는지 검증한다.
    """
    params = {
        CLASSROOM_ID: classroom_id,
        DATE: "2026-05-18",
    }

    response = classroom_client.get("/schedule/by_date", params=params)

    assert response.status_code == HTTP_OK
    assert response.headers[CONTENT_TYPE].startswith("application/json")

    # DEBUG : 오늘의 일정 출력
    for schedule_by_date in response.json():
        print("\n오늘의 일정 출력:")
        for schedule in schedule_by_date.get("schedules", []):
            print(schedule.get("summary"))
