import json
import pytest
from part1_api_automation.constants import EDUCATOR_ORG_NAME_SHORT, HTTP_OK

MATERIAL_EXERCISE_ID = 55219244
EXPECTED_TITLE = "세 버섯 정렬하기"
EXPECTED_DIFFICULTY_TYPE = 10
EXPECTED_ENV_TYPE = 3
EXPECTED_RESULT_STATUS = "ok"

def test_get_educator_lecture_detail(rest_client):
    """[Positive] 교육자가 특정 클래스 선택하고 해당 클래스에 대한 임의의 단원을 클릭하여 강의 자료를 오픈 하는 시나리오
    특정 실습 자료의 상세 데이터와 화면 요소를 전수 검증하고 전체 응답을 출력합니다."""
    
    # 1. 요청 파라미터 및 경로 설정
    params = {
        "material_exercise_id": MATERIAL_EXERCISE_ID
    }
    path = f"/org/{EDUCATOR_ORG_NAME_SHORT}/material_exercise/get/"
    
    # 2. API 요청 실행
    response = rest_client.get(path=path, params=params)
    
    # 3. HTTP 상태 코드 검증
    assert response.status_code == HTTP_OK, f"요청 실패! 상태 코드: {response.status_code}"
    
    res_data = response.json()
    
    # 4. API 결과 Status 검증 (_result 객체 구조)
    result_obj = res_data.get("_result", {})
    assert result_obj.get("status") == EXPECTED_RESULT_STATUS, f"API 결과 상태가 정상적이지 않습니다. (실제: {result_obj.get('status')})"
    assert result_obj.get("status_code") == HTTP_OK, f"API 내부 응답 코드가 200이 아닙니다. (실제: {result_obj.get('status_code')})"
    
    # 5. 메인 데이터 객체(material_exercise) 존재 여부 검증
    assert "material_exercise" in res_data, "응답 데이터에 'material_exercise' 객체가 존재하지 않습니다."
    material_exercise = res_data.get("material_exercise")
    
    # 6. 메타 데이터 및 사양(Specification) 검증
    assert material_exercise.get("id") == MATERIAL_EXERCISE_ID, f"실습 자료 ID 불일치 (예상: {MATERIAL_EXERCISE_ID} / 실제: {material_exercise.get('id')})"
    assert material_exercise.get("title") == EXPECTED_TITLE, f"실습 자료 제목 불일치 (예상: {EXPECTED_TITLE} / 실제: {material_exercise.get('title')})"
    assert material_exercise.get("difficulty_type") == EXPECTED_DIFFICULTY_TYPE, f"난이도 타입 불일치 (예상: {EXPECTED_DIFFICULTY_TYPE} / 실제: {material_exercise.get('difficulty_type')})"
    assert material_exercise.get("env_type") == EXPECTED_ENV_TYPE, f"환경 타입(C/Python 등) 불일치 (예상: {EXPECTED_ENV_TYPE} / 실제: {material_exercise.get('env_type')})"
    
    # 7. 웹 에디터 인터페이스 활성화 조건 검증
    assert material_exercise.get("is_editor_enabled") is True, "실습 화면 웹 에디터 활성화 여부(is_editor_enabled)가 True가 아닙니다."
    assert material_exercise.get("is_no_submit_grade") is False, "제출 채점 비활성화 옵션이 올바르지 않습니다."

    # 8. 화면 노출용 HTML 본문 및 지시사항 콘텐츠 검증 (핵심 텍스트 포함 여부)
    description = material_exercise.get("description", "")
    instruction_content = material_exercise.get("instruction_content", "")
    
    assert "시간 제한: 테스트 케이스당 1초" in description, "문제 설명에 '시간 제한' 서술이 누락되었습니다."
    assert "메모리 제한: 512MB" in description, "문제 설명에 '메모리 제한' 서술이 누락되었습니다."
    assert "오름차순으로 정렬하여 출력" in description, "문제 본문 핵심 요구사항 문구가 누락되었습니다."
    assert "지시사항" in instruction_content, "하단 가이드 영역에 '지시사항' 타이틀이 누락되었습니다."
    assert "입력 예시 1" in instruction_content, "지시사항 내에 '입력 예시 1' 서식이 누락되었습니다."
    assert "출력 예시 1" in instruction_content, "지시사항 내에 '출력 예시 1' 서식이 누락되었습니다."
    assert "5 3 2" in instruction_content, "테스트 케이스 입력 데이터 예시가 본문에 존재하지 않습니다."
    assert "2 3 5" in instruction_content, "테스트 케이스 출력 데이터 예시가 본문에 존재하지 않습니다."

    print("\n" + "="*40 + " [POSTMAN RESPONSE BODY] " + "="*40)
    print(json.dumps(res_data, indent=4, ensure_ascii=False))
    print("=" * 105)
