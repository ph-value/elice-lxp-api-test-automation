import pytest
import json
from part1_api_automation.utils.api_client import ApiClient

def test_get_student_class_study_list(classroom_client: ApiClient, classroom_id: str):
    """
    시나리오: 포스트맨에서 성공한 주소 그대로 학습 과목 목록 조회
    성공 주소: https://api-classroom.elice.io/classroom/{id}/course
    """
    
    # 1. 엔드포인트 설정 (포스트맨과 100% 동일하게 수정)
    # v1이나 list/ 같은 불필요한 경로를 모두 제거했습니다.
    path = f"classroom/{classroom_id}/course"
    
    # 2. 쿼리 파라미터
    params = {
        "skip": 0, 
        "count": 20
    }

    # 3. API 요청
    response = classroom_client.get(path=path, params=params)

    # 실패 시 디버깅을 위해 주소 출력 유지
    if response.status_code != 200:
        print(f"\n❌ 현재 요청 주소: {classroom_client._build_url(path)}")
        print(f"❌ 응답 내용: {response.text}")

    # 4. [검증 1]
    assert response.status_code == 200, f"에러 발생! 상태코드: {response.status_code}"

    # ⭐ 중요: 검증을 시작하기 전에 JSON 데이터를 파싱해서 data 변수에 담아야 합니다!
    data = response.json()
    
    # [검증 2] 응답이 리스트 형태인가?
    assert isinstance(data, list), "응답 데이터가 리스트 형식이 아닙니다."

    # [검증 3] 과목이 최소 1개 이상은 들어있는가?
    assert len(data) > 0, "조회된 과목이 하나도 없습니다."

    # [검증 4] 첫 번째 과목에 필수 정보(id, title)가 포함되어 있는가?
    first_course = data[0]
    assert "id" in first_course, "과목 정보에 id가 없습니다."
    assert "title" in first_course, "과목 정보에 제목(title)이 없습니다."

    # [검증 5] 특정 과목이 실제로 포함되어 있는지 확인 (예: API 테스트 자동화)
    titles = [course['title'] for course in data]
    target_title = "[4기] Ch. 11 API 테스트 자동화"
    assert target_title in titles, f"목록에 '{target_title}' 과목이 없습니다."

    
    # 5. 결과 출력 (포스트맨 데이터가 터미널에 쫙 나옵니다)
    
    print("\n" + "="*50)
    print(f"✅ 학습 과목 목록 조회 성공!")
    print("="*50)
    # JSON 데이터를 들여쓰기 포함해서 예쁘게 출력
    print(json.dumps(data, indent=4, ensure_ascii=False))
    print("="*50)