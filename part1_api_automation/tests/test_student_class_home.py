def test_get_class_home_dashboard_schedule_today(student_client, classroom_id):
    """클래스 홈-대시보드-수업 일정-오늘 API 호출 확인."""
    params = {
        "classroom_id": classroom_id,
        "date": "2026-05-18",
    }

    response = student_client.get("/schedule/by_date", params=params)

    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")

    for schedule_by_date in response.json():
        for schedule in schedule_by_date.get("schedules", []):
            print(schedule.get("summary"))
