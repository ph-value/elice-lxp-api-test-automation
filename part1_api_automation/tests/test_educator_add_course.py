import pytest
import time
from part1_api_automation.constants import EDUCATOR_ORG_NAME_SHORT, HTTP_OK, HEADER_ORG_NAME_SHORT

HTTP_FORBIDDEN = 403
HTTP_NOT_FOUND = 404  # 백엔드 게이트웨이 미인가 엔드포인트 차단 코드 추가

# 테스트 설정 및 하드코딩 데이터 상수화
TARGET_COURSE_ID = 769163
POLLING_INTERVAL = 3
TASK_POLLING_TIMEOUT = 60
DEFAULT_COURSE_LIST_SKIP = 0
DEFAULT_COURSE_LIST_COUNT = 100
DEFAULT_COURSE_FILTER_TITLE = "test"


@pytest.fixture
def get_classroom_courses(classroom_client, educator_classroom_id):
    """클래스룸 과목 목록을 조회한다."""
    def _get_classroom_courses(
        skip: int = DEFAULT_COURSE_LIST_SKIP,
        count: int = DEFAULT_COURSE_LIST_COUNT,
        filter_title: str = DEFAULT_COURSE_FILTER_TITLE,
    ):
        path = f"/classroom/{educator_classroom_id}/course"
        params = {
            "skip": skip,
            "count": count,
            "filter_title": filter_title,
        }

        response = classroom_client.get(
            path=path,
            params=params,
        )

        assert response.status_code == HTTP_OK, f"과목 목록 조회에 실패했습니다. 상태 코드: {response.status_code}"

        data = response.json()
        assert data is not None, "과목 목록 조회 응답 데이터가 비어 있습니다."

        return data.get("courses", []) if isinstance(data, dict) else data

    return _get_classroom_courses


@pytest.fixture
def wait_for_course_attached_task(classroom_client):
    """
    과목 추가 비동기 작업이 완료될 때까지 task 상태를 조회한다.
    POLLING_INTERVAL 간격으로 재조회하며, TASK_POLLING_TIMEOUT 안에 completed 상태가 되어야 한다.
    """
    def _wait_for_course_attached_task(task_id):
        deadline = time.time() + TASK_POLLING_TIMEOUT
        last_task_data = None

        while time.time() < deadline:
            path = f"/task/{task_id}"
            response = classroom_client.get(path=path, headers={
            HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT})
            assert response.status_code == HTTP_OK, f"과목 추가 작업 상태 조회에 실패했습니다. 상태 코드: {response.status_code}"

            last_task_data = response.json()
            task_status = last_task_data.get("status")

            if task_status == "completed":
                return last_task_data

            if task_status == "failed":
                raise AssertionError(f"과목 추가 작업이 실패했습니다. 작업 응답: {last_task_data}")

            time.sleep(POLLING_INTERVAL)

        raise AssertionError(f"과목 추가 작업이 완료되지 않았습니다. 마지막 작업 응답: {last_task_data}")

    return _wait_for_course_attached_task


@pytest.fixture
def cleanup_classroom_courses(classroom_client, educator_classroom_id, get_classroom_courses):
    """테스트 중 생성된 클래스룸 과목을 teardown 단계에서 삭제한다."""
    created_course_ids = []

    def _register_course_for_cleanup(course_id):
        created_course_ids.append(course_id)

    yield _register_course_for_cleanup

    for course_id in created_course_ids:
        delete_course_path = f"/classroom/{educator_classroom_id}/course/{course_id}"
        delete_response = classroom_client.delete(delete_course_path, headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT})
        assert delete_response.status_code in [200, 204], (
            f"생성된 과목 삭제에 실패했습니다. course_id={course_id}, "
            f"상태 코드: {delete_response.status_code}"
        )

        remaining_courses = get_classroom_courses()
        remaining_course_ids = {course.get("course_id") for course in remaining_courses}
        assert course_id not in remaining_course_ids, f"삭제된 과목이 목록에 남아 있습니다. course_id={course_id}"
        print("")
        print(f"Deleted Course ID: {course_id}")


class TestEducatorCourseAction:
    """교육자 과목 추가 및 삭제 기능의 권한 계층별 비즈니스 로직 및 침투 방어 통합 테스트 클래스"""

    def test_add_course_to_classroom_properly(
        self,
        classroom_client,
        educator_classroom_id,
        get_classroom_courses,
        wait_for_course_attached_task,
        cleanup_classroom_courses,
    ):
        """[Positive] 교육자가 학습 과목 목록에서 [과목 추가] 옵션을 통해 'test' 템플릿 과목을 새로 추가하는 시나리오"""
        
        create_course_post_url = f"/v2/classroom/{educator_classroom_id}/course/bulk"

        before_courses = get_classroom_courses()
        before_course_ids = {course.get("course_id") for course in before_courses}
        
        payload = {"original_course_ids": [TARGET_COURSE_ID]}
        response = classroom_client.post(create_course_post_url, json=payload, headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT})
        
        assert response.status_code in [200, 201], f"과목 추가 요청에 실패했습니다. 상태 코드: {response.status_code}"

        task_data = response.json()
        task_id = task_data.get("task_id")
        assert task_id, f"작업 ID가 응답에 없습니다. 응답 본문: {task_data}"

        wait_for_course_attached_task(task_id)
        
        courses = get_classroom_courses()
        after_course_ids = {course.get("course_id") for course in courses}
        created_course_ids = after_course_ids - before_course_ids
        created_courses = [course for course in courses if course.get("course_id") in created_course_ids]
        
        assert len(courses) > 0, f"제목이 '{DEFAULT_COURSE_FILTER_TITLE}'인 과목 목록 클래스룸 목록이 비어 있습니다."
        assert len(created_courses) == 1, (
            "새로 생성된 과목을 정확히 1개로 특정할 수 없습니다. "
            f"teardown 대상 식별을 위해 새로 생성된 과목은 1개여야 합니다. 생성된 과목 ID 목록: {created_course_ids}"
        )

        new_course = created_courses[0]
        created_course_id = new_course.get("course_id")
        cleanup_classroom_courses(created_course_id)
        
        print("\n[INFO] Course Creation Test Result")
        print(f"Created Course ID: {created_course_id}")

    def test_add_course_forbidden_for_non_classroom_client(self, course_client, educator_classroom_id):
        """[Permission-Add] 코스 서비스 권한(course_client)으로 클래스룸 구역 무단 접근 시 게이트웨이 엔드포인트 미존재(404) 차단 확인"""
        create_course_post_url = f"/v2/classroom/{educator_classroom_id}/course/bulk"
        payload = {"original_course_ids": [TARGET_COURSE_ID]}

        response = course_client.post(
            path=create_course_post_url, 
            json=payload, 
            headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT}
        )

        # 실제 백엔드 라우팅 차단 사양(404 Not Found) 반영
        assert response.status_code == HTTP_NOT_FOUND, \
            f"타 서비스 클라이언트의 잘못된 엔드포인트 접근이 차단되지 않았습니다. 상태 코드: {response.status_code}"
        print("\n[INFO] Permission 검증 성공: 타 서비스 클라이언트 진입로 원천 차단(404 Not Found).")

    def test_add_course_unauthorized_without_token(self, classroom_client, educator_classroom_id):
        """[Permission-Add] 인증 토큰 정보가 탈락된 비인가 상태로 과목 추가를 기습 요청할 경우 백엔드 방어 차단(403) 확인"""
        create_course_post_url = f"/v2/classroom/{educator_classroom_id}/course/bulk"
        payload = {"original_course_ids": [TARGET_COURSE_ID]}

        original_auth = classroom_client.session.headers.pop("Authorization", None)

        try:
            response = classroom_client.post(
                path=create_course_post_url, 
                json=payload, 
                headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT}
            )
            assert response.status_code == HTTP_FORBIDDEN, \
                f"토큰이 탈락된 비인가 유저의 과목 생성이 차단되지 않았습니다. 상태 코드: {response.status_code}"
            print("\n[INFO] Permission 검증 성공: 토큰 누락 유저 과목 추가 시도 차단(403 Forbidden).")
        finally:
            if original_auth:
                classroom_client.session.headers["Authorization"] = original_auth

    def test_delete_course_forbidden_for_non_classroom_client(self, course_client, educator_classroom_id):
        """[Permission-Delete] 코스 서비스 권한(course_client)으로 클래스룸 과목 강제 삭제 요청 시 게이트웨이 엔드포인트 미존재(404) 차단 확인"""
        mock_course_id = 99999
        delete_course_path = f"/classroom/{educator_classroom_id}/course/{mock_course_id}"

        response = course_client.delete(
            path=delete_course_path, 
            headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT}
        )

        # 실제 백엔드 라우팅 차단 사양(404 Not Found) 반영
        assert response.status_code == HTTP_NOT_FOUND, \
            f"타 서비스 클라이언트의 잘못된 삭제 엔드포인트 접근이 차단되지 않았습니다. 상태 코드: {response.status_code}"
        print("\n[INFO] Permission 검증 성공: 타 서비스 클라이언트 삭제 진입로 원천 차단(404 Not Found).")

    def test_delete_course_unauthorized_without_token(self, classroom_client, educator_classroom_id):
        """[Permission-Delete] 인증 정보가 전무한 외부 비인가 사용자가 과목 강제 삭제 요청 시 백엔드 방어 차단(403) 확인"""
        mock_course_id = 99999
        delete_course_path = f"/classroom/{educator_classroom_id}/course/{mock_course_id}"

        original_auth = classroom_client.session.headers.pop("Authorization", None)

        try:
            response = classroom_client.delete(
                path=delete_course_path, 
                headers={HEADER_ORG_NAME_SHORT: EDUCATOR_ORG_NAME_SHORT}
            )
            assert response.status_code == HTTP_FORBIDDEN, \
                f"인증 없는 불법 유저의 과목 삭제 요청이 차단되지 않았습니다. 상태 코드: {response.status_code}"
            print("\n[INFO] Permission 검증 성공: 토큰 누락 유저 과목 삭제 시도 차단(403 Forbidden).")
        finally:
            if original_auth:
                classroom_client.session.headers["Authorization"] = original_auth