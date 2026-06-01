import pytest
import json
from part1_api_automation.constants import HTTP_OK, HTTP_UNPROCESSABLE_ENTITY, CONTENT_TYPE

DEFAULT_COURSE_ID = "767828"
INVALID_ELICE_COURSE_ID = "99999999" 
EXPECTED_CHAPTERS = [
    "테스팅 개념",
    "테스팅 프로세스",
    "테스트 설계 및 관리",
    "SDLC 정의",
    "SDLC 단계별 QA 역할",
    "챕터 테스트"
]


@pytest.fixture
def target_course_id():
    """정상/예외 시나리오에서 고정된 기본 과목 ID(DEFAULT_COURSE_ID)를 일관되게 주입하기 위한 공용 픽스처"""
    return DEFAULT_COURSE_ID


class TestStudentCourseChaptersList:
    """학습자 기준의 학습 단원 목록 조회 기능의 정상 및 예외 시나리오 통합 테스트 클래스"""

    def test_get_student_course_chapters_list(self, course_client, target_course_id):
        """[Positive] 학습자가 특정 클래스를 선택하여 해당 학습 단원 목록을 조회하는 시나리오"""
        
        # 1. API 요청 파라미터 설정
        params = {
            "filter_is_opened": "true",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        
        # 2. API 호출
        response = course_client.get(path="/lecture", params=params)
        
        # 3. 검증 단계
        assert response.status_code == HTTP_OK, f"상태코드 에러: {response.status_code}"
        
        chapters = response.json() 
        
        assert isinstance(chapters, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(chapters) > 0, "조회된 단원이 하나도 없습니다."

        # 실제 단원명 리스트 추출
        titles = [chapter['title'] for chapter in chapters]
        
        print("\n" + "="*50)
        print(f"검증 대상 과목 ID: {target_course_id}")
        print(f"총 {len(chapters)}개의 단원이 조회되었습니다.")
        print("="*50)

        for target in EXPECTED_CHAPTERS:
            assert any(target in t for t in titles), f"목록에 '{target}' 단원이 없습니다."
            print(f"확인 완료: {target}")

        print("="*50)
        # 첫 번째 단원 데이터 구조 확인용 출력
        if chapters:
            print("샘플 단원 데이터 (첫 번째):")
            print(json.dumps(chapters[0], indent=4, ensure_ascii=False))
            print("="*50)

    @pytest.mark.parametrize("missing_param", ["skip", "count"])
    def test_get_chapters_missing_skip_and_count(self, course_client, target_course_id, missing_param):
        """[Negative] 1번: 필수 파라미터인 skip과 count를 각각 쏙 빼고 요청했을 때 백엔드 422 validation에 걸리는지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }
        # 지정된 파라미터 1개만 확실하게 드랍
        params.pop(missing_param)

        response = course_client.get(path="/lecture", params=params)

        # 공용 글로벌 상수 검증 적용
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"{missing_param} 누락 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."

        response_text = response.text
        assert "missing" in response_text.lower() or "field required" in response_text.lower(), \
            f"응답 본문에 'missing' 관련 에러 메시지가 누락되었습니다: {response_text}"

        print(f"\n[INFO] 1번 검증 완료 ({missing_param} 생략 대응). 응답 내용: {response_text}")

    def test_get_chapters_invalid_filter_is_opened(self, course_client, target_course_id):
        """[Negative] 2번: filter_is_opened 값에 'false' 주입 시 200 OK와 함께 정상 표시되는지 검증"""
        params = {
            "filter_is_opened": "false",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }

        response = course_client.get(path="/lecture", params=params)

        # 포스트맨 실동작 기반 200 OK 정합성 검증 적용
        assert response.status_code == HTTP_OK, f"filter_is_opened='false' 주입 시 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        assert isinstance(response.json(), list), "응답 데이터가 정상적인 리스트 형식이 아닙니다."
        
        print(f"\n[INFO] 2번 검증 완료. 정상 응답(200 OK) 확인.")

    def test_get_chapters_boundary_filter_depth_zero(self, course_client, target_course_id):
        """[Negative] 3번: filter_depth를 하한선 미달인 '0' 입력 시 422 에러 및 Boundary 제약 메시지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 0,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }

        response = course_client.get(path="/lecture", params=params)

        # 공용 글로벌 상수 검증 적용
        assert response.status_code == HTTP_UNPROCESSABLE_ENTITY, f"filter_depth=0 입력 시 422 에러가 발생해야 합니다. 상태코드: {response.status_code}"
        
        response_text = response.text
        assert "greater than or equal to 1" in response_text.lower() or "filter_depth" in response_text.lower() or "greater_than_equal" in response_text.lower(), \
            f"응답 본문에 filter_depth 최소 경계선(1 이상) 안내 에러 메시지가 표시되지 않았습니다: {response_text}"
            
        print(f"\n[INFO] 3번 검증 완료. 경계선 안내 에러 확인: {response_text}")

    def test_get_chapters_boundary_filter_depth_two(self, course_client, target_course_id):
        """[Negative] 4번: filter_depth를 '2'로 입력할 경우 Body 응답에 아무런 값도 표시되지 않는 빈 배열([])인지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 2,
            "skip": 0,
            "count": 40,
            "elice_course_id": target_course_id
        }

        response = course_client.get(path="/lecture", params=params)

        assert response.status_code == HTTP_OK, f"filter_depth=2 주입 시 200 OK 응답이 와야 합니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) == 0, f"depth=2 입력 시 아무 값도 표시되지 않아야 하나 데이터가 존재합니다. 개수: {len(data)}"
        
        print(f"\n[INFO] 4번 검증 완료. 빈 배열 '[]' 반환 데이터 검수 완료.")

    def test_get_chapters_invalid_elice_course_id(self, course_client):
        """[Negative] 5번: 존재하지 않는 유령 elice_course_id 입력 시 안전하게 빈 배열([])만 반환되는지 검증"""
        params = {
            "filter_is_opened": "true",
            "filter_depth": 1,
            "skip": 0,
            "count": 40,
            "elice_course_id": INVALID_ELICE_COURSE_ID
        }

        response = course_client.get(path="/lecture", params=params)

        assert response.status_code == HTTP_OK, f"존재하지 않는 course_id 조회 시 200 OK 응답 정책에 위배됩니다. 상태코드: {response.status_code}"
        
        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) == 0, f"존재하지 않는 과목 ID임에도 데이터가 조회되었습니다. 데이터 개수: {len(data)}"

        print(f"\n[INFO] 5번 검증 완료. 존재하지 않는 ID 방어 로직 빈 배열 '[]' 반환 검수 완료.")