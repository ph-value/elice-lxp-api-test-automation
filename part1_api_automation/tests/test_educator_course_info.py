import pytest
 
from part1_api_automation.constants import *
from utils.api_course import get_course_info
 
 
COURSE_ID = 776194
INVALID_COURSE_ID = 99999999
INVALID_ORG = "invalidorg"
 
# [교육자] 과목 소개 조회 - GET /org/{org}/course/get/
class TestEducatorGetCourseInfoPositive:
    """정상 조회 - 교육자"""
 
    # 과목 소개 조회 - 교육자
    def test_educator_get_course_info(self, rest_client):
        """
        [Positive] 교육자 권한으로 과목 소개 조회 API를 호출한다.
        유효한 course_id 전달했을 때 200 OK와 과목 소개 데이터가 반환되는지 검증한다.
        """
        response = get_course_info(rest_client, EDUCATOR_ORG_NAME_SHORT, COURSE_ID)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_OK

        course = response.json()["course"]

        # 기본 필드 존재 여부
        assert "id" in course
        assert "title" in course
        assert "short_description" in course
        assert "organization_id" in course

        # 요청한 course_id와 일치하는지
        assert course["id"] == COURSE_ID

        # 강의 목록 존재 여부
        assert "lectures" in course
        assert isinstance(course["lectures"], list)
        assert len(course["lectures"]) > 0

        # 강의 필드 검증
        for lecture in course["lectures"]:
            assert "id" in lecture
            assert "title" in lecture
            assert "lecture_type" in lecture
 
        # DEBUG
        print(f"\n과목 소개 조회 성공 / course_id: {COURSE_ID}")
 
 
class TestEducatorGetCourseInfoNegative:
    """Negative - 교육자"""
 
    # 과목 소개 조회 - 유효하지 않은 course_id
    def test_educator_get_course_info_invalid_course_id(self, rest_client):
        """
        [Negative] 존재하지 않는 course_id로 과목 소개 조회 API를 호출한다.
        HTTP 200이나 응답 바디 _result.status_code가 400인지 검증한다.
        """
        response = get_course_info(rest_client, EDUCATOR_ORG_NAME_SHORT, INVALID_COURSE_ID)
 
        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST
 
        # DEBUG
        print(f"\n[유효하지 않은 course_id] 응답: {response.status_code}")
 
    # 과목 소개 조회 - course_id 누락
    def test_educator_get_course_info_missing_course_id(self, rest_client):
        """
        [Negative] course_id를 누락하고 과목 소개 조회 API를 호출한다.
        HTTP 200이나 응답 바디 _result.status_code가 400인지 검증한다.
        """
        response = rest_client.get(f"/org/{EDUCATOR_ORG_NAME_SHORT}/course/get/")
 
        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST
 
        # DEBUG
        print(f"\n[course_id 누락] 응답: {response.status_code}")
    
    # 과목 소개 조회 - 잘못된 org    
    def test_educator_get_course_info_wrong_org(self, rest_client):
        """
        [Negative] 잘못된 org로 과목 소개 조회 API를 호출한다.
        """
        response = get_course_info(rest_client, STUDENT_ORG_NAME_SHORT, COURSE_ID)

        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST

        print(f"\n[잘못된 org: {STUDENT_ORG_NAME_SHORT}] 응답: {response.status_code}")

    # 과목 소개 조회 - 존재하지 않는 org
    def test_educator_get_course_info_invalid_org(self, rest_client):
        """
        [Negative] 존재하지 않는 org로 과목 소개 조회 API를 호출한다.
        """
        response = get_course_info(rest_client, INVALID_ORG, COURSE_ID)

        assert response.status_code == HTTP_NOT_FOUND
        
        # DEBUG
        print(f"\n[존재하지 않는 org] 응답: {response.status_code}")
