import pytest
import time

# 테스트 설정 및 하드코딩 데이터 상수화
BASE_URL = "https://api-classroom.elice.io"
ORG_NAME_SHORT = "qaproject"
TARGET_COURSE_ID = 769163
POLLING_INTERVAL = 10


# 팀장님이 전달해주신 캡처 양식 그대로 마커 적용
@pytest.mark.positive(reason="교육자 새 과목 추가 코드 작성(동작 가능)")
def test_add_course_to_classroom_properly(classroom_client, educator_classroom_id):
    """ [Positive] 교육자가 학습 과목 목록에서 [과목 추가] 옵션을 통해 ‘test’ 템플릿 과목을 새로 추가하는 시나리오이다."""
    
    # URL 및 헤더 정의
    post_url = f"{BASE_URL}/v2/classroom/{educator_classroom_id}/course/bulk"
    get_url = f"{BASE_URL}/classroom/{educator_classroom_id}/course"
    
    # 필수 헤더 병합
    headers = {
        "Authorization": classroom_client.session.headers.get("Authorization"),
        "Content-Type": "application/json",
        "x-elice-org-name-short": ORG_NAME_SHORT
    }
    
    # 1. 비동기 과목 일괄 추가 (POST)
    payload = {"original_course_ids": [TARGET_COURSE_ID]}
    response = classroom_client.session.post(post_url, json=payload, headers=headers)
    
    assert response.status_code in [200, 201], f"Failed to request course creation. Status code: {response.status_code}"
    
    # 비동기 처리 완료 대기
    time.sleep(POLLING_INTERVAL)
    
    # 2. 생성된 과목 목록 확인 (GET)
    params = {"skip": 0, "count": 100}
    get_response = classroom_client.session.get(get_url, headers=headers, params=params)
    assert get_response.json() is not None, "Failed to fetch course list."
    
    # 3. 데이터 검증 및 결과 추출
    data = get_response.json()
    courses = data.get("courses", []) if isinstance(data, dict) else data
    
    course_list_summary = []
    for c in courses:
        course_id = c.get("course_id")
        course_title = c.get("title") or c.get("name") or "Unknown Title"
        course_list_summary.append(f"  - [ID: {course_id}] {course_title}")
    
    assert len(courses) > 0, "The classroom course list is empty."
    new_course = courses[-1]
    final_name = new_course.get("title") or new_course.get("name") or "Unknown"
    
    # 비즈니스 포맷 로그 출력
    print("\n[INFO] Course Creation Test Result")
    print(f"Result: 새 과목이 생성되었습니다. 과목명은 '{final_name}'입니다.")
    print(f"Current Total Courses: {len(courses)}개")
    print("Course List:")
    print("\n".join(course_list_summary))