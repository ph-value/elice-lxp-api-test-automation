import random
 
import pytest
 
from part1_api_automation.constants import *
from utils.api_schedule import (
    create_schedule,
    delete_schedule,
    get_schedule,
)
 
CREATE_DT_START = "2026-06-01T10:00:00.000Z"
CREATE_DT_END = "2026-06-01T11:00:00.000Z"
DT_START_GE = "2026-05-17T15:00:00.000Z"
DT_START_LE = "2026-06-30T14:59:59.999Z"
SCHEDULE_COUNT = 50
NON_EXISTENT_SCHEDULE_ID = "99999999"
 
 
def _make_summary() -> str:
    """테스트 데이터 식별용 랜덤값 포함 summary 생성 예: QA_TEST_12345678"""
    return f"QA_TEST_{random.randint(10000000, 99999999)}"
 
 
@pytest.fixture()
def created_schedule_id(classroom_client, educator_classroom_id):
    summary = _make_summary()

    create_response = create_schedule(classroom_client, {
        "classroom_id": educator_classroom_id,
        "summary": summary,
        "dt_start": CREATE_DT_START,
        "dt_end": CREATE_DT_END,
    })
    assert create_response.status_code == HTTP_OK, f"일정 생성 실패: {create_response.text}"

    list_response = get_schedule(classroom_client, {
        "classroom_id": educator_classroom_id,
        "dt_start_ge": DT_START_GE,
        "dt_start_le": DT_START_LE,
        "count": SCHEDULE_COUNT,
    })
    assert list_response.status_code == HTTP_OK, f"일정 목록 조회 실패: {list_response.text}"

    schedule_id = next(
        (s["id"] for s in list_response.json() if s["summary"] == summary),
        None,
    )
    assert schedule_id, f"생성된 일정을 목록에서 찾을 수 없습니다. summary: {summary}"
    print(f"생성된 일정 schedule_id: {schedule_id}")

    yield schedule_id

    # teardown: 테스트 성공/실패 관계없이 항상 데이터 정리
    try:
        delete_response = delete_schedule(classroom_client, schedule_id, educator_classroom_id)
        if delete_response.status_code == HTTP_OK:
            print(f"\nteardown: 일정 삭제 완료 schedule_id: {schedule_id}")
        else:
            print(f"\nteardown: 일정 삭제 실패 schedule_id: {schedule_id} / {delete_response.status_code}")
    except Exception as e:
        print(f"\nteardown: 일정 삭제 오류 schedule_id: {schedule_id} / {e}")
 
 
# [교육자] 수업 일정 생성/삭제 - POST /schedule · DELETE /schedule/{schedule_id}        
class TestEducatorCreateAndDeleteSchedulePositive:
    """정상 생성 및 삭제 - 교육자"""

    def test_educator_create_and_delete_schedule(self, classroom_client, educator_classroom_id):
        """
        [Positive] 교육자 권한으로 수업 일정 생성 후 삭제 API를 호출한다.
        사전 생성된 일정의 schedule_id로 요청했을 때 200 OK가 반환되는지 검증한다.
        """
        schedule_id = None
        is_deleted = False

        try:
            # 1. 일정 생성
            summary = _make_summary()
            create_response = create_schedule(classroom_client, {
                "classroom_id": educator_classroom_id,
                "summary": summary,
                "dt_start": CREATE_DT_START,
                "dt_end": CREATE_DT_END,
            })
            assert create_response.status_code == HTTP_OK, f"일정 생성 실패: {create_response.text}"

            # 2. 목록 조회 후 schedule_id 확보
            list_response = get_schedule(classroom_client, {
                "classroom_id": educator_classroom_id,
                "dt_start_ge": DT_START_GE,
                "dt_start_le": DT_START_LE,
                "count": SCHEDULE_COUNT,
            })
            assert list_response.status_code == HTTP_OK, f"일정 목록 조회 실패: {list_response.text}"

            schedule_id = next(
                (s["id"] for s in list_response.json() if s["summary"] == summary),
                None,
            )
            assert schedule_id, f"생성된 일정을 목록에서 찾을 수 없습니다. summary: {summary}"
            print(f"\n생성된 일정 schedule_id: {schedule_id}")

            # 3. 삭제
            response = delete_schedule(classroom_client, schedule_id, educator_classroom_id)

            print(f"삭제된 schedule_id: {schedule_id}")
            print(f"응답: {response.status_code}")

            assert response.status_code == HTTP_OK
            is_deleted = True
            assert response.headers[CONTENT_TYPE].startswith("application/json")
        finally:
            if schedule_id and not is_deleted:
                cleanup_response = delete_schedule(classroom_client, schedule_id, educator_classroom_id)
                print(
                    f"\nteardown: positive 테스트 일정 정리 schedule_id: {schedule_id} / "
                    f"{cleanup_response.status_code}"
                )
 
 
# [교육자] 수업 일정 생성 - POST /schedule
class TestEducatorCreateScheduleNegative:
    """필수 파라미터 누락 - 교육자"""
 
    # 수업 일정 생성 - 필수 파라미터 누락
    @pytest.mark.parametrize(
        "missing_param, base_body",
        [
            (
                CLASSROOM_ID,
                {"summary": "QA_TEST", "dt_start": CREATE_DT_START, "dt_end": CREATE_DT_END},
            ),
            (
                "summary",
                {"dt_start": CREATE_DT_START, "dt_end": CREATE_DT_END},
            ),
            (
                "dt_start",
                {"summary": "QA_TEST", "dt_end": CREATE_DT_END},
            ),
            (
                "dt_end",
                {"summary": "QA_TEST", "dt_start": CREATE_DT_START},
            ),
        ],
        ids=["missing_classroom_id", "missing_summary", "missing_dt_start", "missing_dt_end"],
    )
    def test_educator_create_schedule_missing_required_param(
        self, classroom_client, educator_classroom_id, missing_param, base_body
    ):
        """
        [Negative] 교육자 권한으로 수업 일정 생성 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        if missing_param != CLASSROOM_ID:
            body = {CLASSROOM_ID: educator_classroom_id, **base_body}
        else:
            body = base_body
 
        response = create_schedule(classroom_client, body)
 
        # DEBUG
        print(f"\n[{missing_param} 누락] 응답: {response.status_code}")
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
 
 
class TestEducatorCreateSchedulePermission:
    """권한 검증 - 학습자 접근 제어"""
 
    # 수업 일정 생성 - 학습자 classroom_id로 시도
    def test_educator_create_schedule_forbidden_as_student(self, classroom_client, classroom_id):
        """
        [Permission] 학습자 classroom_id로 수업 일정 생성 API를 호출한다.
        학습자 클래스에 요청했을 때 403 Forbidden이 반환되는지 검증한다.
        """
        response = create_schedule(classroom_client, {
            "classroom_id": classroom_id,
            "summary": _make_summary(),
            "dt_start": CREATE_DT_START,
            "dt_end": CREATE_DT_END,
        })
 
        # DEBUG
        print(f"\n[학습자 권한] 응답: {response.status_code}")
 
        assert response.status_code == HTTP_FORBIDDEN
 
 
# [교육자] 수업 일정 삭제 - DELETE /schedule/{schedule_id}
class TestEducatorDeleteScheduleNegative:
    """필수 파라미터 누락 / 존재하지 않는 ID - 교육자"""
 
    # 수업 일정 삭제 - classroom_id 누락
    def test_educator_delete_schedule_missing_classroom_id(self, classroom_client, created_schedule_id):
        """
        [Negative] classroom_id를 누락하고 수업 일정 삭제 API를 호출한다.
        422 Unprocessable Entity가 반환되는지 검증한다.
        """
        response = classroom_client.request("DELETE", f"/schedule/{created_schedule_id}", json={})
 
        # DEBUG
        print(f"\n[classroom_id 누락] 응답: {response.status_code}")
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
 
    # 수업 일정 삭제 - 존재하지 않는 schedule_id
    def test_educator_delete_schedule_not_found(self, classroom_client, educator_classroom_id):
        """
        [Negative] 존재하지 않는 schedule_id로 수업 일정 삭제 API를 호출한다.
        422 Unprocessable Entity가 반환되는지 검증한다.
        """
        response = delete_schedule(classroom_client, NON_EXISTENT_SCHEDULE_ID, educator_classroom_id)
 
        # DEBUG
        print(f"\n[존재하지 않는 ID] 응답: {response.status_code}")
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
 
 
class TestEducatorDeleteSchedulePermission:
    """권한 검증 - 학습자 접근 제어"""
 
    # 수업 일정 삭제 - 학습자 classroom_id로 시도
    def test_educator_delete_schedule_forbidden_as_student(self, classroom_client, classroom_id, created_schedule_id):
        """
        [Permission] 학습자 classroom_id로 수업 일정 삭제 API를 호출한다.
        학습자 클래스에 요청했을 때 403 Forbidden이 반환되는지 검증한다.
        """
        response = delete_schedule(classroom_client, created_schedule_id, classroom_id)
 
        # DEBUG
        print(f"\n[학습자 권한] 응답: {response.status_code}")
 
        assert response.status_code == HTTP_FORBIDDEN
