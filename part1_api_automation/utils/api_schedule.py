from utils.api_client import ApiClient

def get_schedule(client: ApiClient, classroom_id: str, dt_start_ge: str, dt_start_le: str, count: int):
    """GET /schedule - 수업 일정 목록 조회."""
    params = {
        "classroom_id": classroom_id,
        "dt_start_ge": dt_start_ge,
        "dt_start_le": dt_start_le,
        "count": 10, # 여기 확인해보기
    }
    return client.get("/schedule", params=params)
 
 
def get_schedule_missing_param(client: ApiClient, params: dict):
    """GET /schedule - 파라미터 일부 누락 요청 (Negative 테스트용)."""
    return client.get("/schedule", params=params)
 
 
def get_schedule_by_date(client: ApiClient, classroom_id: str, date: str):
    """GET /schedule/by_date - 날짜별 수업 일정 조회."""
    params = {
        "classroom_id": classroom_id,
        "date": date,
    }
    return client.get("/schedule/by_date", params=params)
 
 
def get_schedule_by_date_missing_param(client: ApiClient, params: dict):
    """GET /schedule/by_date - 파라미터 일부 누락 요청 (Negative 테스트용)."""
    return client.get("/schedule/by_date", params=params)
 
 
def create_schedule(client: ApiClient, classroom_id: str, summary: str, dt_start: str, dt_end: str):
    """POST /schedule - 수업 일정 생성."""
    body = {
        "classroom_id": classroom_id,
        "summary": summary,
        "dt_start": dt_start,
        "dt_end": dt_end,
    }
    return client.request("POST", "/schedule", json=body)
 
 
def create_schedule_missing_param(client: ApiClient, body: dict):
    """POST /schedule - 파라미터 일부 누락 요청 (Negative 테스트용)."""
    return client.request("POST", "/schedule", json=body)