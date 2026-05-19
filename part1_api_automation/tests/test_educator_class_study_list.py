import pytest
import json
from part1_api_automation.constants import HTTP_OK

# env_data 대신 educator_classroom_id 피스처를 직접 넣습니다.
def test_get_educator_class_study_list(classroom_client, educator_classroom_id):
    """
    시나리오: 교육자 권한으로 클래스의 과목 목록 조회
    """
    
    # 1. 엔드포인트 설정 
    # 팀장님이 만든 educator_classroom_id 피스처를 그대로 사용합니다.
    path = f"classroom/{educator_classroom_id}/course"
    
    # 2. 쿼리 파라미터
    params = {
        "skip": 0, 
        "count": 10
    }

    # 3. API 요청
    response = classroom_client.get(path=path, params=params)

    # 4. [검증 단계]
    assert response.status_code == HTTP_OK, f"❌ 상태코드 에러: {response.status_code}"
    
    data = response.json()
    assert isinstance(data, list), "❌ 응답 데이터가 리스트 형식이 아닙니다."
    assert len(data) > 0, "❌ 조회된 과목이 하나도 없습니다."

    # 과목명 검증
    titles = [course['title'] for course in data]
    expected_titles = [
        "[Test] 알고리즘 테스트 체험용 문항",
        "ComfyUI로 배우는 AI 이미지 생성 입문",
        "엘리스LXP로 나만의 수업 만들기",
        "노코드 업무자동화"
    ]

    for target in expected_titles:
        assert any(target in t for t in titles), f"❌ 목록에 '{target}' 포함된 과목이 없습니다."

    # 5. 결과 출력
    print("\n" + "="*50)
    print(f"✅ [교육자] 과목 목록 조회 및 검증 성공! (총 {len(data)}개)")
    print(f"📍 Classroom ID: {educator_classroom_id}")
    print("="*50)
    print(json.dumps(data, indent=4, ensure_ascii=False))
    print("="*50)