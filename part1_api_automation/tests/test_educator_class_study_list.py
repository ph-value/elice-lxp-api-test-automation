import pytest
from part1_api_automation.constants import HTTP_OK, CONTENT_TYPE

class TestEducatorGetCourseListPositive:

    def test_get_educator_class_study_list(self, classroom_client, educator_classroom_id):
        """
        [Positive] 교육자가 클래스 진입 후 학습 과목 목록을 조회하는 시나리오
        """
        
        # 1. 쿼리 파라미터 설정
        params = {
            "skip": 0, 
            "count": 40
        }

        # 2. API 요청 송신 및 데이터 수신
        response = classroom_client.get(
            path=f"classroom/{educator_classroom_id}/course", 
            params=params
        )

        # 3. HTTP 상태 코드 및 JSON 응답 헤더 정합성 검증
        assert response.status_code == HTTP_OK, f"상태코드 에러: {response.status_code}"
        assert response.headers[CONTENT_TYPE].startswith("application/json"), "응답 데이터 포맷이 JSON이 아닙니다."
        
        # 4. 데이터 구조 검증 및 본문 파싱
        data = response.json()
        assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."
        assert len(data) > 0, "조회된 과목이 하나도 없습니다."

        # 5. 필수 필드 검증
        for course in data:
            assert "title" in course, "과목 데이터 구조 내에 'title' 필드가 누락되었습니다."

        # 6. 실시간 데이터 검수용 표준 출력 레이어
        print("\n" + "="*50)
        print(f"[INFO] Classroom ID: {educator_classroom_id}")
        print(f"[INFO] 현재 조회된 실시간 총 과목 개수: {len(data)}개")
        print("="*50)
        for course in data:
            print(f"[INFO] 과목 목록: {course.get('title')}")
        print("="*50)