import random
import pytest
 
from part1_api_automation.constants import *
from utils.api_article import (
    get_articles,
    get_article_detail,
    create_or_update_article,
    get_articles_missing_param,
)
 

BOARD_ID = 10142
EDUCATOR_BOARD_ID = 10140
 
 
def _make_title() -> str:
    """테스트 데이터 식별용 랜덤값 포함 title 생성 예: [QA TEST] 12345678"""
    return f"[QA TEST] {random.randint(10000000, 99999999)}"
 
 
@pytest.fixture(scope="module")
def student_created_article_id(rest_client, org_name_short, classroom_id):
    """학습자 권한으로 게시글 신규 작성 후 board_article_id 반환"""
    response = create_or_update_article(
        rest_client,
        org=org_name_short,
        title=_make_title(),
        content="테스트 내용",
        is_secret=False,
        board_id=BOARD_ID,
        classroom_id=classroom_id,
    )
    assert response.status_code == HTTP_OK, f"게시글 작성 실패: {response.text}"
    board_article_id = response.json().get("board_article_id")
    assert board_article_id, f"응답에 board_article_id가 없습니다: {response.json()}"
    return board_article_id
 
 
@pytest.fixture(scope="module")
def educator_created_article_id(rest_client, org_name_short, educator_classroom_id):
    """교육자 권한으로 게시글 신규 작성 후 board_article_id 반환"""
    response = create_or_update_article(
        rest_client,
        org=org_name_short,
        title=_make_title(),
        content="테스트 내용",
        is_secret=False,
        board_id=EDUCATOR_BOARD_ID,
        classroom_id=educator_classroom_id,
    )
    assert response.status_code == HTTP_OK, f"게시글 작성 실패: {response.text}"
    board_article_id = response.json().get("board_article_id")
    assert board_article_id, f"응답에 board_article_id가 없습니다: {response.json()}"
    return board_article_id
 

# [공통] 게시글 목록 조회 - GET /classroom/{classroom_id}/article
class TestCommonGetArticlePositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 게시글 목록 조회 - 학습자
    def test_common_get_article_as_student(self, classroom_client, classroom_id):
        """
        [Positive] 학습자 권한으로 게시글 목록 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 게시글 목록이 반환되는지 검증한다.
        """
        response = get_articles(classroom_client, classroom_id, skip=0, count=10)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        articles = response.json()
        assert isinstance(articles, list)
        for article in articles:
            assert "id" in article
            assert "title" in article
            assert "user" in article
            assert "created" in article
 
        # DEBUG : 게시글 목록 출력
        for article in articles:
            print(f"\n게시글 목록 출력: {article.get('title')}")
 
    # 게시글 목록 조회 - 교육자
    def test_common_get_article_as_educator(self, classroom_client, educator_classroom_id):
        """
        [Positive] 교육자 권한으로 게시글 목록 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 게시글 목록이 반환되는지 검증한다.
        """
        response = get_articles(classroom_client, educator_classroom_id, skip=0, count=10)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        articles = response.json()
        assert isinstance(articles, list)
        for article in articles:
            assert "id" in article
            assert "title" in article
            assert "user" in article
            assert "created" in article
 
        # DEBUG : 게시글 목록 출력
        for article in articles:
            print(f"\n게시글 목록 출력: {article.get('title')}")
            
            
class TestCommonGetArticleNegative:
    """필수 파라미터 누락 - 학습자/교육자 공통"""
 
    # 게시글 목록 조회 - 필수 파라미터 누락
    @pytest.mark.parametrize("cid_fixture", ["classroom_id", "educator_classroom_id"])
    @pytest.mark.parametrize(
        "missing_param, base_params",
        [
            ("skip", {"count": 10}),
            ("count", {"skip": 0}),
        ],
        ids=["missing_skip", "missing_count"],
    )
    def test_common_get_article_missing_required_param(
        self, request, classroom_client, cid_fixture, missing_param, base_params
    ):
        """
        [Negative] 학습자/교육자 권한으로 게시글 목록 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 422 Unprocessable Entity가 반환되는지 검증한다.
        """
        cid = request.getfixturevalue(cid_fixture)
 
        response = get_articles_missing_param(classroom_client, cid, base_params)
 
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY
 
# [공통] 게시글 신규 작성 - POST /org/{org}/board/article/edit/
class TestCommonCreateArticlePositive:
    """정상 신규 작성 - 학습자/교육자 공통"""
 
    # 게시글 신규 작성 - 학습자
    def test_common_create_article_as_student(self, student_created_article_id):
        """
        [Positive] 학습자 권한으로 게시글 신규 작성 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 board_article_id가 반환되는지 검증한다.
        """
        assert student_created_article_id is not None
 
        # DEBUG : 생성된 게시글 ID 출력
        print(f"\n생성된 게시글 ID (학습자): {student_created_article_id}")
 
    # 게시글 신규 작성 - 교육자
    def test_common_create_article_as_educator(self, educator_created_article_id):
        """
        [Positive] 교육자 권한으로 게시글 신규 작성 API를 호출한다.
        필수 파라미터를 모두 전달했을 때 200 OK와 board_article_id가 반환되는지 검증한다.
        """
        assert educator_created_article_id is not None
 
        # DEBUG : 생성된 게시글 ID 출력
        print(f"\n생성된 게시글 ID (교육자): {educator_created_article_id}")
 
 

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
                "board_id_and_classroom_id",
                {"title": "[QA TEST] 제목", "content": "테스트 내용", "is_secret": False},
            ),
        ],
        ids=["missing_title", "missing_content", "missing_is_secret", "missing_board_id_and_classroom_id"],
    )
    def test_common_create_article_missing_required_param(
        self, rest_client, org_name_short, classroom_id, missing_param, base_data
    ):
        """
        [Negative] 학습자 권한으로 게시글 작성 API를 호출한다.
        필수 파라미터를 하나씩 누락했을 때 케이스 1~3은 _result.status_code 400,
        케이스 4(board_id, classroom_id 둘 다 누락)는 _result.status_code 409이 반환되는지 검증한다.
        """
        if missing_param != "board_id_and_classroom_id":
            data = {
                "board_id": BOARD_ID,
                "classroom_id": classroom_id,
                **base_data,
            }
            response = rest_client.request("POST", f"/org/{org_name_short}/board/article/edit/", data=data)
 
            assert response.status_code == HTTP_OK
            result = response.json()["_result"]
            assert result["status_code"] == HTTP_BAD_REQUEST
        else:
            data = base_data
            response = rest_client.request("POST", f"/org/{org_name_short}/board/article/edit/", data=data)
 
            assert response.status_code == HTTP_OK
            result = response.json()["_result"]
            assert result["status_code"] == HTTP_CONFLICT
            

# [공통] 게시글 수정 - POST /org/{org}/board/article/edit/
class TestCommonUpdateArticlePositive:
    """정상 수정 - 학습자/교육자 공통"""
 
    # 게시글 수정 - 학습자
    def test_common_update_article_as_student(self, rest_client, org_name_short, classroom_id, student_created_article_id):
        """
        [Positive] 학습자 권한으로 게시글 수정 API를 호출한다.
        신규 작성된 게시글 ID로 수정 요청했을 때 200 OK가 반환되는지 검증한다.
        """
        response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title=_make_title(),
            content="수정된 내용",
            is_secret=False,
            board_id=BOARD_ID,
            classroom_id=classroom_id,
            board_article_id=student_created_article_id,
        )
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
    # 게시글 수정 - 교육자
    def test_common_update_article_as_educator(self, rest_client, org_name_short, educator_classroom_id, educator_created_article_id):
        """
        [Positive] 교육자 권한으로 게시글 수정 API를 호출한다.
        신규 작성된 게시글 ID로 수정 요청했을 때 200 OK가 반환되는지 검증한다.
        """
        response = create_or_update_article(
            rest_client,
            org=org_name_short,
            title=_make_title(),
            content="수정된 내용",
            is_secret=False,
            board_id=EDUCATOR_BOARD_ID,
            classroom_id=educator_classroom_id,
            board_article_id=educator_created_article_id,
        )
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")


# [공통] 게시글 상세 조회 - GET /org/{org}/board/article/get/
class TestCommonGetArticleDetailPositive:
    """정상 조회 - 학습자/교육자 공통"""
 
    # 게시글 상세 조회 - 학습자
    def test_common_get_article_detail_as_student(self, rest_client, org_name_short, student_created_article_id):
        """
        [Positive] 학습자 권한으로 게시글 상세 조회 API를 호출한다.
        신규 작성된 게시글 ID로 요청했을 때 200 OK와 게시글 상세 데이터가 반환되는지 검증한다.
        """
        response = get_article_detail(rest_client, org_name_short, student_created_article_id)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        article = response.json().get("board_article")
        assert "id" in article
        assert "title" in article
        assert "content" in article
        assert "user" in article
        assert "created_datetime" in article
 
        # DEBUG : 게시글 상세 출력
        print(f"\n게시글 상세 출력: {article.get('title')}")
 
    # 게시글 상세 조회 - 교육자
    def test_common_get_article_detail_as_educator(self, rest_client, org_name_short, educator_created_article_id):
        """
        [Positive] 교육자 권한으로 게시글 상세 조회 API를 호출한다.
        신규 작성된 게시글 ID로 요청했을 때 200 OK와 게시글 상세 데이터가 반환되는지 검증한다.
        """
        response = get_article_detail(rest_client, org_name_short, educator_created_article_id)
 
        assert response.status_code == HTTP_OK
        assert response.headers[CONTENT_TYPE].startswith("application/json")
 
        article = response.json().get("board_article")
        assert "id" in article
        assert "title" in article
        assert "content" in article
        assert "user" in article
        assert "created_datetime" in article
 
        # DEBUG : 게시글 상세 출력
        print(f"\n게시글 상세 출력: {article.get('title')}")
 
  
class TestCommonGetArticleDetailNegative:
    """존재하지 않는 게시글 조회."""
 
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
 

