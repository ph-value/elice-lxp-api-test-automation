import random
import pytest
 
from part1_api_automation.constants import *
from part1_api_automation.utils.api_client import ApiClient
from utils.api_article import (
    get_articles,
    get_article_detail,
    create_or_update_article,
    delete_article
)
 
OTHER_USER_BOARD_ARTICLE_ID = 72622
 
def _make_title() -> str:
    """테스트 데이터 식별용 랜덤값 포함 title 생성 예: [QA TEST] 12345678"""
    return f"[QA TEST] {random.randint(10000000, 99999999)}"


def _make_rest_client(rest_api_base_url, auth_sessionkey, org_name_short, api_timeout):
    return ApiClient(
        base_url=rest_api_base_url,
        authorization=auth_sessionkey,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )
 
 
@pytest.fixture(scope="module")
def student_created_article_id(rest_api_base_url, auth_sessionkey, org_name_short, api_timeout, classroom_id):
    """학습자 권한으로 게시글 신규 작성 후 board_article_id 반환"""
    rest_client = _make_rest_client(rest_api_base_url, auth_sessionkey, org_name_short, api_timeout)
    board_article_id = None
    try:
        response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title=_make_title(),
            content="테스트 내용",
            is_secret=False,
            classroom_id=classroom_id,
        )
        assert response.status_code == HTTP_OK, f"게시글 작성 실패: {response.text}"
        board_article_id = response.json().get("board_article_id")
        assert board_article_id, f"응답에 board_article_id가 없습니다: {response.json()}"

        yield board_article_id
    finally:
        # teardown - 모든 테스트 종료 후 삭제
        if board_article_id:
            try:
                delete_response = delete_article(rest_client, org_name_short, board_article_id)
                result = delete_response.json().get("_result", {})
                if result.get("status") == "ok":
                    print(f"\nteardown: 게시글 삭제 완료 board_article_id: {board_article_id}")
                else:
                    print(f"\nteardown: 게시글 삭제 실패 board_article_id: {board_article_id} / {result}")
            except Exception as e:
                print(f"\nteardown: 게시글 삭제 실패 board_article_id: {board_article_id} / {e}")
        rest_client.session.close()
 
 
@pytest.fixture(scope="module")
def educator_created_article_id(rest_api_base_url, auth_sessionkey, org_name_short, api_timeout, educator_classroom_id):
    """교육자 권한으로 게시글 신규 작성 후 board_article_id 반환"""
    rest_client = _make_rest_client(rest_api_base_url, auth_sessionkey, org_name_short, api_timeout)
    board_article_id = None
    try:
        response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title=_make_title(),
            content="테스트 내용",
            is_secret=False,
            classroom_id=educator_classroom_id,
        )
        assert response.status_code == HTTP_OK, f"게시글 작성 실패: {response.text}"
        board_article_id = response.json().get("board_article_id")
        assert board_article_id, f"응답에 board_article_id가 없습니다: {response.json()}"

        yield board_article_id
    finally:
        # teardown - 모든 테스트 종료 후 삭제
        if board_article_id:
            try:
                delete_response = delete_article(rest_client, org_name_short, board_article_id)
                result = delete_response.json().get("_result", {})
                if result.get("status") == "ok":
                    print(f"\nteardown: 게시글 삭제 완료 board_article_id: {board_article_id}")
                else:
                    print(f"\nteardown: 게시글 삭제 실패 board_article_id: {board_article_id} / {result}")
            except Exception as e:
                print(f"\nteardown: 게시글 삭제 실패 board_article_id: {board_article_id} / {e}")
        rest_client.session.close()
 

# [공통] 게시글 목록 조회 - GET /classroom/{classroom_id}/article
class TestCommonGetArticlePositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 게시글 목록 조회 - 학습자/교육자
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    def test_common_get_article(self, request, classroom_client, cid_fixture):
        """
        [Positive] 학습자/교육자 권한으로 게시글 목록 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 게시글 목록이 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        response = get_articles(classroom_client, cid, {"skip": 0, "count": 10})
        
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        articles = response.json()
        assert isinstance(articles, list)
        for article in articles:
            assert "id" in article
            assert "title" in article
            assert "user" in article
            assert "created" in article
 
        # DEBUG 
        for article in articles:
            print(f"\n게시글 목록 출력: {article.get('title')}")
            
            
class TestCommonGetArticleNegative:
    """필수 파라미터 누락 - 학습자/교육자 공통"""
 
    # 게시글 목록 조회 - 필수 파라미터 누락
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    @pytest.mark.parametrize(
        "base_params",
        [
            {"count": 10},
            {"skip": 0}
        ],
        ids=["missing_skip", "missing_count"],
    )
    def test_common_get_article_missing_required_param(
        self, request, classroom_client, cid_fixture, base_params
    ):
        """
        [Negative] 학습자/교육자 권한으로 게시글 목록 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
 
        response = get_articles(classroom_client, cid, base_params)
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
 
 
class TestCommonGetArticleBoundary:
    """경계값 검증 - 학습자/교육자 공통"""
 
    # 게시글 목록 조회 - 경계값 검증
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    @pytest.mark.parametrize(
        "params, expected_status",
        [
            ({"skip": -1, "count": 10}, HTTP_UNPROCESSABLE_ENTITY),
            ({"skip": 0, "count": 0}, HTTP_OK),
            ({"skip": 0, "count": 41}, HTTP_UNPROCESSABLE_ENTITY),
        ],
        ids=["skip_negative", "count_zero", "count_over_max"],
    )
    def test_common_get_article_boundary(self, request, classroom_client, cid_fixture, params, expected_status):
        """
        [Permission/Boundary] 경계값으로 게시글 목록 API를 호출한다.
        케이스 1(skip=-1): 422가 반환되는지 검증한다.
        케이스 2(count=0): 200 또는 빈 목록이 반환되는지 검증한다.
        케이스 3(count=41): 422가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
 
        response = get_articles(classroom_client, cid, params)
 
        # DEBUG 
        print(f"\n[boundary] params={params} 응답: {response.status_code}")
 
        assert response.status_code == expected_status
 

class TestCommonCreateArticleNegative:
    """필수 파라미터 누락 - 학습자/교육자 공통"""
 
    # 게시글 작성 - 필수 파라미터 누락
    @pytest.mark.parametrize(
        "missing_param, base_data",
        [
            (
                "title",
                {"content": "테스트 내용", "is_secret": False},
            ),
            (
                "content",
                {"title": "[QA TEST] 제목", "is_secret": False},
            ),
            (
                "is_secret",
                {"title": "[QA TEST] 제목", "content": "테스트 내용"},
            ),
            (
                "classroom_id",
                {"title": "[QA TEST] 제목", "content": "테스트 내용", "is_secret": False},
            ),
        ],
        ids=["missing_title", "missing_content", "missing_is_secret", "classroom_id"],
    )
    def test_common_create_article_missing_required_param(
        self, rest_client, org_name_short, classroom_id, missing_param, base_data
    ):
        """
        [Negative] 학습자 권한으로 게시글 작성 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 케이스 1~3은 _result.status_code 400,
        케이스 4 classroom_id 누락은 HTTP 200 반환, Response Body 상 status_code=409 반환인지 검증한다.
        """
        if missing_param != "classroom_id":
            data = {
                "classroom_id": classroom_id,
                **base_data,
            }
            response = rest_client.post(f"/org/{org_name_short}/board/article/edit/", data=data)
 
            assert response.status_code == HTTP_OK
            result = response.json()["_result"]
            assert result["status_code"] == HTTP_BAD_REQUEST
        else:
            data = base_data
            response = rest_client.post(f"/org/{org_name_short}/board/article/edit/", data=data)
 
            assert response.status_code == HTTP_OK
            result = response.json()["_result"]
            assert result["status_code"] == HTTP_CONFLICT


# [공통] 게시글 생성/삭제 - POST /org/{org}/board/article/edit/ · POST /org/{org}/board/article/delete/
class TestCommonCreateAndDeleteArticlePositive:
    """정상 생성 및 삭제 - 학습자/교육자 공통"""

    # 게시글 생성 및 삭제 - 학습자/교육자
    @pytest.mark.parametrize(
        "cid_fixture", ["classroom_id", "educator_classroom_id"],
        ids=["student", "educator"],
    )
    def test_common_create_and_delete_article(self, request, rest_client, org_name_short, cid_fixture):
        """
        [Positive] 학습자/교육자 권한으로 게시글 생성 후 삭제 API를 호출한다.
        생성된 board_article_id로 삭제 요청했을 때 200 OK가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)

        # 1. 게시글 생성
        create_response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title=_make_title(),
            content="삭제 테스트용 내용",
            is_secret=False,
            classroom_id=cid,
        )
        assert create_response.status_code == HTTP_OK, f"게시글 생성 실패: {create_response.text}"
        board_article_id = create_response.json().get("board_article_id")
        assert board_article_id, f"응답에 board_article_id가 없습니다: {create_response.json()}"

        # DEBUG 
        print(f"\n생성된 게시글 ID: {board_article_id}")

        # 2. 게시글 삭제
        delete_response = delete_article(rest_client, org_name_short, board_article_id)

        assert delete_response.status_code == HTTP_OK
        result = delete_response.json()["_result"]
        assert result["status_code"] == HTTP_OK

        # DEBUG 
        print(f"삭제 응답: {delete_response.status_code} / {result['status_code']}")


class TestCommonDeleteArticleNegative:
    """필수 파라미터 누락 / 존재하지 않는 ID - 학습자/교육자 공통"""

    # 게시글 삭제 - board_article_id 누락
    def test_common_delete_article_missing_board_article_id(self, rest_client, org_name_short):
        """
        [Negative] board_article_id를 누락하고 게시글 삭제 API를 호출한다.
        HTTP 200 반환, Response Body 상 status_code=400인지 검증한다.
        """
        response = rest_client.post(f"/org/{org_name_short}/board/article/delete/", data={})

        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST

        # DEBUG 
        print(f"\n[board_article_id 누락] 응답: {response.status_code} / {result['status_code']}")

    # 게시글 삭제 - 존재하지 않는 board_article_id
    def test_common_delete_article_not_found(self, rest_client, org_name_short):
        """
        [Negative] 존재하지 않는 board_article_id로 게시글 삭제 API를 호출한다.
        HTTP 200 반환, Response Body 상 status_code=400인지 검증한다.
        """
        response = delete_article(rest_client, org_name_short, 99999999)

        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST

        # DEBUG
        print(f"\n[존재하지 않는 ID] 응답: {response.status_code} / {result['status_code']}")


# [공통] 게시글 수정 - POST /org/{org}/board/article/edit/
class TestCommonUpdateArticlePositive:
    """정상 수정 - 학습자/교육자 공통"""

    # 게시글 수정 - 학습자/교육자
    @pytest.mark.parametrize(
        "cid_fixture, aid_fixture",
        [
            ("classroom_id", "student_created_article_id"),
            ("educator_classroom_id", "educator_created_article_id"),
        ],
        ids=["student", "educator"],
    )
    def test_common_update_article(self, request, rest_client, org_name_short, cid_fixture, aid_fixture):
        """
        [Positive] 학습자/교육자 권한으로 게시글 수정 API를 호출한다.
        신규 작성된 게시글 ID로 수정 요청했을 때 200 OK가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
        article_id = request.getfixturevalue(aid_fixture)

        response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title=_make_title(),
            content="수정된 내용",
            is_secret=False,
            classroom_id=cid,
            board_article_id=article_id,
        )

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
        
        # DEBUG
        print(f"\n수정된 게시글 ID: {article_id} / 응답: {response.status_code}")


class TestCommonUpdateArticlePermission:
    """권한 검증 - 타인 게시글 수정 시도"""
 
    # 게시글 수정 - 타인 게시글 수정 시도
    def test_common_update_article_forbidden_other_user(self, rest_client, org_name_short, classroom_id):
        """
        [Permission] 타인이 작성한 게시글 ID로 수정 API를 호출한다.
        타인의 게시글 수정 시도 시 HTTP 200, Response Body 상 status_code=400 반환되는지 검증한다.
        """
        response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title="수정 시도",
            content="수정 시도 내용",
            is_secret=False,
            classroom_id=classroom_id,
            board_article_id=OTHER_USER_BOARD_ARTICLE_ID,
        )
 
        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST
        
        # DEBUG
        print(f"\n[타인 게시글 수정 시도] 응답: {response.status_code} / {result['status_code']}")


# [공통] 게시글 상세 조회 - GET /org/{org}/board/article/get/
class TestCommonGetArticleDetailPositive:
    """정상 조회 - 학습자/교육자 공통"""

    # 게시글 상세 조회 - 학습자/교육자
    @pytest.mark.parametrize("aid_fixture", ["student_created_article_id", "educator_created_article_id"])
    def test_common_get_article_detail(self, request, rest_client, org_name_short, aid_fixture):
        """
        [Positive] 학습자/교육자 권한으로 게시글 상세 조회 API를 호출한다.
        신규 작성된 게시글 ID로 요청했을 때 200 OK와 게시글 상세 데이터가 반환되는지 검증한다.
        """
        article_id = request.getfixturevalue(aid_fixture)
        response = get_article_detail(rest_client, org_name_short, article_id)

        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")

        article = response.json().get("board_article")
        assert "id" in article
        assert "title" in article
        assert "content" in article
        assert "user" in article
        assert "created_datetime" in article

        # DEBUG
        print(f"\n게시글 상세 출력: {article.get('title')}")
 
  
class TestCommonGetArticleDetailNegative:
    """존재하지 않는 게시글 조회"""
 
    # 게시글 상세 조회 - 존재하지 않는 ID
    def test_common_get_article_detail_not_found(self, rest_client, org_name_short):
        """
        [Negative] 존재하지 않는 board_article_id로 게시글 상세 조회 API를 호출한다.
        HTTP 200이나 응답 바디 _result.status_code가 400인지 검증한다.
        """
        response = get_article_detail(rest_client, org_name_short, 99999999)
 
        assert response.status_code == HTTP_OK
        result = response.json()["_result"]
        assert result["status_code"] == HTTP_BAD_REQUEST
