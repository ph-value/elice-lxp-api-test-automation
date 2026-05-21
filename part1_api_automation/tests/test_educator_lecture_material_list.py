import os
import pytest
from part1_api_automation.constants import HTTP_OK

# 데이터와 로직을 분리하기 위한 테스트 데이터 정의
@pytest.mark.parametrize(
    "target_org, lecture_params, expected_titles",
    [
        (
            "qaproject",
            {
                "filter_lecture_id": 6729648,
                "skip": 0,
                "count": 40,
                "elice_course_id": 776181
            },
            ["세 버섯 정렬하기", "회중시계", "달리기 순위", "등불 끄기"]
        )
    ]
)
def test_get_algorithm_lecture_material_list(rest_client, target_org, lecture_params, expected_titles):
    """
    [Positive] 교육자 권한으로 특정 강의의 자료 목록을 정상적으로 조회하는지 검증하는 시나리오
    """
    # 환경 변수 기반 URL 설정 (기본값 제공)
    base_url = os.getenv("BASE_URL_COURSE", "https://api-course.elice.io")
    full_url = f"{base_url}/lecture_page"
    
    # 다른 테스트에 영향을 주지 않기 위해 원본 세션 헤더 백업
    original_headers = dict(rest_client.session.headers)
    dynamic_auth = None
    context_headers = {}
    
    # 프레임워크 내부 세션에서 인증 토큰 및 필수 조직 헤더 추출
    for key, value in original_headers.items():
        if key.lower() == "authorization":
            dynamic_auth = value
            continue
        if any(keyword in key.lower() for keyword in ["org", "elice", "role", "x-", "account"]):
            context_headers[key] = value

    try:
        # 방화벽(WAF) 차단 우회를 위해 기존 세션 헤더 초기화 및 청정 헤더 구성
        rest_client.session.headers.clear()
        clean_headers = {
            "User-Agent": "PostmanRuntime/7.39.0",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive"
        }
        
        # 추출한 인증 토큰 및 필수 컨텍스트 헤더 재주입
        if dynamic_auth:
            clean_headers["Authorization"] = dynamic_auth
        if context_headers:
            clean_headers.update(context_headers)
            
        # .env 수정을 우회하기 위해 타겟 조직 헤더 강제 주입
        clean_headers["x-elice-org-name-short"] = target_org
        rest_client.session.headers.update(clean_headers)
        
        # 보정된 세션 헤더 규격으로 API 요청 송신
        response = rest_client.session.get(url=full_url, params=lecture_params)
        
        # 1차 검증: HTTP 응답 상태 코드 확인
        assert response.status_code == HTTP_OK, f"API 호출 실패 (Status Code: {response.status_code})"
        
        # 응답 바디 파싱 및 검증용 타이틀 목록 추출
        materials_list = response.json()
        actual_titles = [material.get("title") for material in materials_list]
        
        # 실시간 실행 결과 확인을 위한 표준 데이터 출력
        print(f"\n[INFO] Target Organization: {target_org}")
        print(f"[INFO] Fetched Materials Count: {len(actual_titles)}")
        print(f"[INFO] Retrieved Titles: {actual_titles}")

        # 2차 검증: 데이터 타입, 개수, 타이틀 명칭 정합성 전수 검사
        assert isinstance(materials_list, list), "응답 데이터가 배열 형식이 아닙니다."
        assert len(materials_list) == len(expected_titles), "조회된 강의 자료 개수가 일치하지 않습니다."
        assert actual_titles == expected_titles, "조회된 강의 자료의 타이틀 목록이 기대값과 일치하지 않습니다."

    finally:
        # 후속 테스트 케이스 오염 방지를 위한 원본 세션 헤더 완전 복원
        rest_client.session.headers.clear()
        rest_client.session.headers.update(original_headers)