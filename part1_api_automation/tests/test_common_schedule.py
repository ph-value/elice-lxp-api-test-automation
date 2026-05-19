import pytest

from part1_api_automation.constants import *
from utils.api_schedule import (
    get_schedule,
    get_schedule_missing_param,
    get_schedule_by_date,
    get_schedule_by_date_missing_param,
)
 
 
DT_START_GE = "2026-05-17T15:00:00.000Z"
DT_START_LE = "2026-05-23T14:59:59.999Z"
BY_DATE = "2026-05-18"
 

# [공통] 수업 일정 목록 조회 - GET /schedule
class TestCommonGetSchedulePositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 수업 일정 목록 조회 - 학습자
    def test_common_get_schedule_as_student(self, classroom_client, classroom_id):
        """
        [Positive] 학습자 권한으로 수업 일정 목록 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 일정 목록이 반환되는지 검증한다.
        """
        response = get_schedule(classroom_client, classroom_id, DT_START_GE, DT_START_LE, COUNT)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        schedules = response.json()
        assert isinstance(schedules, list)
        for schedule in schedules:
            assert "summary" in schedule
            assert "dt_start" in schedule
            assert "dt_end" in schedule
 
        # DEBUG : 수업 일정 목록 출력
        for schedule in schedules:
            print(f"\n수업 일정 목록 출력: {schedule.get('summary')}")
 
    # 수업 일정 목록 조회 - 교육자
    def test_common_get_schedule_as_educator(self, classroom_client, educator_classroom_id):
        """
        [Positive] 교육자 권한으로 수업 일정 목록 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 일정 목록이 반환되는지 검증한다.
        """
        response = get_schedule(classroom_client, educator_classroom_id, DT_START_GE, DT_START_LE, COUNT)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        schedules = response.json()
        assert isinstance(schedules, list)
        for schedule in schedules:
            assert "summary" in schedule
            assert "dt_start" in schedule
            assert "dt_end" in schedule
 
        # DEBUG : 수업 일정 목록 출력
        for schedule in schedules:
            print(f"\n수업 일정 목록 출력: {schedule.get('summary')}")
 
 
class TestCommonGetScheduleNegative:
    """필수 파라미터 누락 - 학습자/교육자 공통"""
 
    # 수업 일정 목록 조회 - 필수 파라미터 누락
    @pytest.mark.parametrize("client_fixture", ["classroom_client", "classroom_client"])
    @pytest.mark.parametrize(
        "missing_param, base_params",
        [
            (
                CLASSROOM_ID,
                {"dt_start_ge": DT_START_GE, "dt_start_le": DT_START_LE, COUNT: COUNT},
            ),
            (
                "dt_start_ge",
                {"dt_start_le": DT_START_LE, COUNT: COUNT},
            ),
            (
                "dt_start_le",
                {"dt_start_ge": DT_START_GE, COUNT: COUNT},
            ),
            (
                COUNT,
                {"dt_start_ge": DT_START_GE, "dt_start_le": DT_START_LE},
            ),
        ],
        ids=["missing_classroom_id", "missing_dt_start_ge", "missing_dt_start_le", "missing_count"],
    )
    def test_common_get_schedule_missing_required_param(
        self, request, client_fixture, missing_param, base_params, classroom_id, educator_classroom_id
    ):
        """
        [Negative] 학습자/교육자 권한으로 수업 일정 목록 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        client = request.getfixturevalue(client_fixture)
 
        if missing_param != CLASSROOM_ID:
            cid = educator_classroom_id if client_fixture == "classroom_client" else classroom_id
            params = {CLASSROOM_ID: cid, **base_params}
        else:
            params = base_params
 
        response = get_schedule_missing_param(client, params)
 
        assert response.status_code == 422
 

    """정상 조회 - 학습자/교육자 공통"""
 
    # 날짜별 수업 일정 조회 - 학습자
    def test_common_get_schedule_by_date_as_student(self, classroom_client, classroom_id):
        """
        [Positive] 학습자 권한으로 날짜별 수업 일정 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 해당 날짜 일정 목록이 반환되는지 검증한다.
        """
        response = get_schedule_by_date(classroom_client, classroom_id, BY_DATE)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        # DEBUG : 날짜별 일정 출력
        for schedule_by_date in response.json():
            print("\n날짜별 일정 출력:")
            for schedule in schedule_by_date.get("schedules", []):
                print(schedule.get("summary"))
 
 

# [공통] 날짜별 일정 조회 - GET /schedule/by_date
class TestCommonGetScheduleByDatePositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 날짜별 수업 일정 조회 - 학습자
    def test_common_get_schedule_by_date_as_student(self, classroom_client, classroom_id):
        """
        [Positive] 학습자 권한으로 날짜별 수업 일정 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 해당 날짜 일정 목록이 반환되는지 검증한다.
        """
        response = get_schedule_by_date(classroom_client, classroom_id, BY_DATE)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        # DEBUG : 날짜별 일정 출력
        for schedule_by_date in response.json():
            print("\n날짜별 일정 출력:")
            for schedule in schedule_by_date.get("schedules", []):
                print(schedule.get("summary"))
 
    # 날짜별 수업 일정 조회 - 교육자
    def test_common_get_schedule_by_date_as_educator(self, classroom_client, educator_classroom_id):
        """
        [Positive] 교육자 권한으로 날짜별 수업 일정 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 해당 날짜 일정 목록이 반환되는지 검증한다.
        """
        response = get_schedule_by_date(classroom_client, educator_classroom_id, BY_DATE)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        # DEBUG : 날짜별 일정 출력
        for schedule_by_date in response.json():
            print("\n날짜별 일정 출력:")
            for schedule in schedule_by_date.get("schedules", []):
                print(schedule.get("summary"))
 
 
class TestCommonGetScheduleByDateNegative:
    """필수 파라미터 누락 - 학습자/교육자 공통"""
 
    # 날짜별 수업 일정 조회 - 필수 파라미터 누락
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    @pytest.mark.parametrize(
        "missing_param, base_params",
        [
            (CLASSROOM_ID, {DATE: BY_DATE}),
            (DATE, {}),
        ],
        ids=["missing_classroom_id", "missing_date"],
    )
    def test_common_get_schedule_by_date_missing_required_param(
        self, request, classroom_client, cid_fixture, missing_param, base_params
    ):
        """
        [Negative] 학습자/교육자 권한으로 날짜별 수업 일정 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
 
        if missing_param != CLASSROOM_ID:
            params = {CLASSROOM_ID: cid, **base_params}
        else:
            params = base_params
 
        response = get_schedule_by_date_missing_param(classroom_client, params)
 
        assert response.status_code == 422