import pytest
from part1_api_automation.constants import (
    EDUCATOR_ORG_NAME_SHORT, 
    CONTENT_TYPE, 
    HTTP_OK, 
    HTTP_UNPROCESSABLE_ENTITY
)

DEFAULT_COURSE_ID = 776181
INVALID_ELICE_COURSE_ID = 99999999  # 존재하지 않는 임의의 과목 ID
EXPECTED_CHAPTERS = [
    "[Test] 알고리즘 테스트 체험용 문항"
]


@pytest.fixture
def target_course_id():
    """정상/예외 시나리오 전반에서 기존 기본 과목 ID(DEFAULT_COURSE_ID)를 일관되게 주입하기 위한 공용 픽스처"""
    return DEFAULT_COURSE_ID


class TestEducatorCourseChaptersList:
    """교육자 기준의 학습 단원 목록 조회 기능의 정상 및 예외 시나리오 통합 테스트 클래스"""

    def test_get_educator_course_chapters_list(self, course_client, educator_classroom_id, target_course_id):
        """[Positive] 교육자가 특정 클래스를 선택하여 해당 학습 단원 목록을 조회하는 시나리오"""
        
        # 1. API 호출을 위한 쿼리 파라미터 구성
        params = {
            "filter_is_opened": "true",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        
        # 2. 교육자 권한 검증을 위한 커스텀 헤더 정의
        custom_headers = {
            "X-Elice-Classroom-Id": str(educator_classroom_id),
            "X-Elice-Org-Name-Short": EDUCATOR_ORG_NAME_SHORT
        }
        
        # 3. 요청 수행
        response = course_client.get(path="/lecture", params=params, headers=custom_headers)
        
        # 디버깅 로그
        print(f"\n호출된 URL: {response.url}")
        if response.status_code != HTTP_OK:
            print(f"응답 본문: {response.text}")
            
        # 4. 검증 단계 1: 상태 코드 확인 (글로벌 상수 사용)
        assert response.status_code == HTTP_OK, f"요청 실패! 상태 코드: {response.status_code}"
        
        # 5. 검증 단계 2: 응답 데이터 구조 검증
        chapters = response.json()
        assert isinstance(chapters, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(chapters) > 0, "데이터가 없습니다. Classroom ID가 과목과 매칭되지 않을 수 있습니다."

        # 실제 응답받은 단원명 리스트 추출
        titles = [chapter['title'] for chapter in chapters]
        
        # expected_chapters를 이용한 실제 단원명 포함 여부 검증
        for target in EXPECTED_CHAPTERS:
            assert any(target in t for t in titles), f"목록에 '{target}' 단원이 없습니다."
            print(f"확인 완료: {target}")

        print(f"\n데이터 조회 성공! 첫 번째 단원명: {chapters[0].get('title')}")

    @pytest.mark.parametrize("missing_param", ["skip", "count"])
    def test_get_chapters_missing_skip_and_count(self, course_client, educator_classroom_id, target_course_id, missing_param):
        """[Negative] 1번: 필수 파라미터인 skip과 count를 각각 하나씩 독립 누락시켰을 때 422 에러 및 사유 본문 검증"""
        
        params = {
            "filter_is_opened": "true",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        params.pop(missing_param)
        
        custom_headers = {
            "X-Elice-Classroom-Id": str(educator_classroom_id),
            "X-Elice-Org-Name-Short": EDUCATOR_ORG_NAME_SHORT
        }

        response = course_client.get(path="/lecture", params=params, headers=custom_headers)

        # 공용 글로벌 상수 적용하여 422 에러 검증
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"{missing_param} 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."

        response_text = response.text
        assert "missing" in response_text.lower() or "field required" in response_text.lower(), \
            f"응답 본문에 필수 필드 누락 사유(missing)가 표시되지 않았습니다: {response_text}"

        print(f"\n[INFO] 1번 검증 완료 ({missing_param} 개별 생략 대응). 응답 내용: {response_text}")

    def test_get_chapters_invalid_filter_is_opened(self, course_client, educator_classroom_id, target_course_id):
        """[Negative] 2번: filter_is_opened 값에 'false' 주입 시 서버가 불리언 파싱하여 200 OK와 함께 결과를 정상 표시하는지 검증"""
        params = {
            "filter_is_opened": "false",  
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        
        custom_headers = {
            "X-Elice-Classroom-Id": str(educator_classroom_id),
            "X-Elice-Org-Name-Short": EDUCATOR_ORG_NAME_SHORT
        }

        response = course_client.get(path="/lecture", params=params, headers=custom_headers)

        assert response.status_code == HTTP_OK, f"filter_is_opened='false' 주입 시 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        assert isinstance(response.json(), list), "응답 데이터가 리스트 형식이 아닙니다."
        
        print(f"\n[INFO] 2번 검증 완료. 200 OK 유연 파싱 확인.")

    def test_get_chapters_boundary_filter_depth_zero(self, course_client, educator_classroom_id, target_course_id):
        """[Negative] 3번: filter_depth를 최소 제약 경계선 미달인 '0' 입력 시 422 에러 및 Boundary 조건 메시지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 0,  # 하한선 미달 값
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        
        custom_headers = {
            "X-Elice-Classroom-Id": str(educator_classroom_id),
            "X-Elice-Org-Name-Short": EDUCATOR_ORG_NAME_SHORT
        }

        response = course_client.get(path="/lecture", params=params, headers=custom_headers)

        # 공용 글로벌 상수 적용하여 422 에러 검증
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"filter_depth=0 입력 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        response_text = response.text
        assert "greater than or equal to 1" in response_text.lower() or "filter_depth" in response_text.lower() or "greater_than_equal" in response_text.lower(), \
            f"응답 본문에 최소 경계선(1 이상) 규격 안내 에러가 누락되었습니다: {response_text}"
            
        print(f"\n[INFO] 3번 검증 완료. 경계선 차단막 확인: {response_text}")

    def test_get_chapters_boundary_filter_depth_two(self, course_client, educator_classroom_id, target_course_id):
        """[Negative] 4번: filter_depth를 '2'로 입력할 경우 아무런 값도 표시되지 않는 빈 배열([])만 반환하는지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 2,  # 대분류 단원이 아닌 예외 depth
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        
        custom_headers = {
            "X-Elice-Classroom-Id": str(educator_classroom_id),
            "X-Elice-Org-Name-Short": EDUCATOR_ORG_NAME_SHORT
        }

        response = course_client.get(path="/lecture", params=params, headers=custom_headers)

        assert response.status_code == HTTP_OK, f"filter_depth=2 주입 시 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) == 0, f"depth=2 주입 시 빈 리스트여야 하나 데이터가 존재합니다. 개수: {len(data)}"
        
        print(f"\n[INFO] 4번 검증 완료. 빈 배열 '[]' 반환 검수 성공.")

    def test_get_chapters_invalid_elice_course_id(self, course_client, educator_classroom_id):
        """[Negative] 5번: 존재하지 않는 유령 elice_course_id 입력 시 데이터가 노출되지 않고 안전하게 빈 배열([])만 표시되는지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": INVALID_ELICE_COURSE_ID  # 존재하지 않는 ID
        }
        
        custom_headers = {
            "X-Elice-Classroom-Id": str(educator_classroom_id),
            "X-Elice-Org-Name-Short": EDUCATOR_ORG_NAME_SHORT
        }

        response = course_client.get(path="/lecture", params=params, headers=custom_headers)

        assert response.status_code == HTTP_OK, f"존재하지 않는 course_id 조회 시 200 OK 응답 정책에 위배됩니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) == 0, f"존재하지 않는 과목 ID 조회임에도 빈 리스트가 아닙니다. 개수: {len(data)}"

        print(f"\n[INFO] 5번 검증 완료. 유령 ID 방어 로직 빈 배열 '[]' 반환 검수 성공.")