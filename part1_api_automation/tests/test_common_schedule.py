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
SCHEDULE_COUNT = 10

# [공통] 수업 일정 목록 조회 - GET /schedule
class TestCommonGetSchedulePositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 수업 일정 목록 조회 - 학습자/교육자
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    def test_common_get_schedule(self, request, classroom_client, cid_fixture):
        """
        [Positive] 학습자/교육자 권한으로 수업 일정 목록 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 일정 목록이 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        response = get_schedule(classroom_client, cid, DT_START_GE, DT_START_LE, SCHEDULE_COUNT)
 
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
                {"dt_start_ge": DT_START_GE, "dt_start_le": DT_START_LE, COUNT: SCHEDULE_COUNT},
            ),
            (
                "dt_start_ge",
                {"dt_start_le": DT_START_LE, COUNT: SCHEDULE_COUNT},
            ),
            (
                "dt_start_le",
                {"dt_start_ge": DT_START_GE, COUNT: SCHEDULE_COUNT},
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
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
 

class TestCommonGetScheduleBoundary:
    """경계값 검증 - 학습자/교육자 공통"""
 
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])

    # 수업 일정 목록 조회 - dt_start_ge = dt_start_le (동일 시간)
    def test_common_get_schedule_same_dt_start(self, request, classroom_client, cid_fixture):
        """
        [Permission/Boundary] dt_start_ge와 dt_start_le가 동일한 시간일 때 API를 호출한다.
        200 OK 또는 빈 목록이 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        same_dt = "2026-05-18T00:00:00.000Z"
        response = get_schedule_missing_param(classroom_client, {
            CLASSROOM_ID: cid,
            "dt_start_ge": same_dt,
            "dt_start_le": same_dt,
            "count": SCHEDULE_COUNT,
        })
 
        assert response.status_code == HTTP_OK
        assert isinstance(response.json(), list)
 
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
 
    # 수업 일정 목록 조회 - dt_start_ge > dt_start_le (역전)
    def test_common_get_schedule_inverted_dt_start(self, request, classroom_client, cid_fixture):
        """
        [Permission/Boundary] dt_start_ge가 dt_start_le보다 클 때 API를 호출한다.
        409 Conflict가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        response = get_schedule_missing_param(classroom_client, {
            CLASSROOM_ID: cid,
            "dt_start_ge": "2026-05-23T14:59:59.999Z",
            "dt_start_le": "2026-05-17T15:00:00.000Z",
            "count": SCHEDULE_COUNT,
        })
 
        assert response.status_code == HTTP_CONFLICT
 
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
 
    # 수업 일정 목록 조회 - count=0
    def test_common_get_schedule_count_zero(self, request, classroom_client, cid_fixture):
        """
        [Permission/Boundary] count=0으로 API를 호출한다.
        409 Conflict가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        response = get_schedule_missing_param(classroom_client, {
            CLASSROOM_ID: cid,
            "dt_start_ge": DT_START_GE,
            "dt_start_le": DT_START_LE,
            "count": 0,
        })
 
        assert response.status_code == HTTP_CONFLICT
 
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
 
    # 수업 일정 목록 조회 - count 최대값 초과 (50 초과)
    def test_common_get_schedule_count_over_max(self, request, classroom_client, cid_fixture):
        """
        [Permission/Boundary] count가 최대값(50)을 초과했을 때 API를 호출한다.
        409 Conflict가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        response = get_schedule_missing_param(classroom_client, {
            CLASSROOM_ID: cid,
            "dt_start_ge": DT_START_GE,
            "dt_start_le": DT_START_LE,
            "count": 51,
        })
 
        assert response.status_code == HTTP_CONFLICT 

# [공통] 날짜별 일정 조회 - GET /schedule/by_date
class TestCommonGetScheduleByDatePositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 날짜별 수업 일정 조회 - 학습자/교육자
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    def test_common_get_schedule_by_date(self, request, classroom_client, cid_fixture):
        """
        [Positive] 학습자/교육자 권한으로 날짜별 수업 일정 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 해당 날짜 일정 목록이 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        response = get_schedule_by_date(classroom_client, cid, BY_DATE)
 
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
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
        
        
class TestCommonGetScheduleByDateBoundary:
    """경계값 검증 - 학습자/교육자 공통"""
 
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    @pytest.mark.parametrize(
        "invalid_date",
        [
            "2026-13-99",
            "abc",
        ],
        ids=["invalid_date_format", "invalid_date_type"],
    )
 
    # 날짜별 수업 일정 조회 - 잘못된 날짜 형식
    def test_common_get_schedule_by_date_invalid_date(self, request, classroom_client, cid_fixture, invalid_date):
        """
        [Permission/Boundary] 잘못된 날짜 형식으로 날짜별 수업 일정 API를 호출한다.
        케이스 1(2026-13-99): 422 또는 날짜 형식 검증 에러가 반환되는지 검증한다.
        케이스 2(abc): 422 또는 타입 검증 에러가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
 
        response = get_schedule_by_date_missing_param(classroom_client, {
            CLASSROOM_ID: cid,
            DATE: invalid_date,
        })
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY