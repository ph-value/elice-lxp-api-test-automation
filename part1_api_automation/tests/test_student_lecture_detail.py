import json
import pytest
from part1_api_automation.constants import HTTP_OK

MATERIAL_PDF_ID = 54650363
EXPECTED_TITLE = "[강의자료] 테스팅 개념과 필요성"
EXPECTED_RESULT_STATUS = "ok"

def test_get_student_material_pdf_detail(rest_client):
    """[Positive] 학습자가 특정 강의 자료(PDF)를 조회하여 파일 주소 및 상세 콘텐츠를 확인하는 시나리오"""
    
    # 1. 쿼리 파라미터 설정
    params = {
        "material_pdf_id": MATERIAL_PDF_ID
    }
    
    # 2. 엔드포인트
    path = "/org/qatrack/material_pdf/get/"
    
    # 3. API 요청 실행
    response = rest_client.get(path=path, params=params)
    
    # 4. HTTP 상태 코드 검증
    assert response.status_code == HTTP_OK, f"요청 실패! 상태 코드: {response.status_code}"
    
    res_data = response.json()
    
    # 5. API 결과 Status 검증 (_result 객체 구조 전수 검증)
    result_obj = res_data.get("_result", {})
    assert result_obj.get("status") == EXPECTED_RESULT_STATUS, f"API 결과 상태 부적합 (실제: {result_obj.get('status')})"
    assert result_obj.get("status_code") == HTTP_OK, f"API 내부 응답 코드 에러 (실제: {result_obj.get('status_code')})"
    
    # 6. 메인 데이터 객체(material_pdf) 존재 여부 검증
    assert "material_pdf" in res_data, "응답 데이터에 'material_pdf' 객체가 존재하지 않습니다."
    material_pdf = res_data.get("material_pdf")
    
    # 7. 강의 자료 메타데이터(ID, 타이틀) 검증
    assert material_pdf.get("id") == MATERIAL_PDF_ID, f"강의 자료 ID 불일치 (예상: {MATERIAL_PDF_ID} / 실제: {material_pdf.get('id')})"
    
    actual_title = material_pdf.get("title")
    assert actual_title == EXPECTED_TITLE, f"강의 제목 불일치! (예상: {EXPECTED_TITLE} / 실제: {actual_title})"
    
    # 8. 핵심 리소스(PDF 다운로드 첨부파일 URL) 정상 유무 검증
    assert "attachment" in material_pdf, "강의 자료 응답 내에 'attachment' 객체가 누락되었습니다."
    attachment = material_pdf.get("attachment") or {}
    pdf_url = attachment.get("url", "")
    assert pdf_url.startswith("https://"), f"올바른 CDN 스토리지 URL 주소가 아닙니다. (실제: {pdf_url})"
    
    print("\n" + "="*40 + " [POSTMAN RESPONSE BODY] " + "="*40)
    print(json.dumps(res_data, indent=4, ensure_ascii=False))
    print("=" * 105)