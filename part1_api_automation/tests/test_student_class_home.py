from part1_api_automation.constants import CLASSROOM_ID, DATE, CONTENT_TYPE, HTTP_OK


def test_get_class_home_dashboard_schedule_today(student_client, classroom_id):
    """클래스 홈-대시보드-수업 일정-오늘 API 호출 확인."""
    params = {
        CLASSROOM_ID: classroom_id,
        DATE: "2026-05-18",
    }

    response = student_client.get("/schedule/by_date", params=params)

    assert response.status_code == HTTP_OK
    assert response.headers[CONTENT_TYPE].startswith("application/json")

    # DEBUG : 강의실 명 출력
    for schedule_by_date in response.json():
        for schedule in schedule_by_date.get("schedules", []):
            print(schedule.get("summary"))
