from utils.api_client import ApiClient

def get_schedule(client: ApiClient, classroom_id: str, dt_start_ge: str, dt_start_le: str, count: int):
    params = {
        "classroom_id": classroom_id,
        "dt_start_ge": dt_start_ge,
        "dt_start_le": dt_start_le,
        "count": count,
    }
    return client.get("/schedule", params=params)
 
 
def get_schedule_missing_param(client: ApiClient, params: dict):
    return client.get("/schedule", params=params)
 
 
def get_schedule_by_date(client: ApiClient, classroom_id: str, date: str):
    params = {
        "classroom_id": classroom_id,
        "date": date,
    }
    return client.get("/schedule/by_date", params=params)
 
 
def get_schedule_by_date_missing_param(client: ApiClient, params: dict):
    return client.get("/schedule/by_date", params=params)
 
 
def create_schedule(client: ApiClient, classroom_id: str, summary: str, dt_start: str, dt_end: str):
    body = {
        "classroom_id": classroom_id,
        "summary": summary,
        "dt_start": dt_start,
        "dt_end": dt_end,
    }
    return client.request("POST", "/schedule", json=body)
 
 
def create_schedule_missing_param(client: ApiClient, body: dict):
    return client.request("POST", "/schedule", json=body)


def delete_schedule(client: ApiClient, schedule_id: str, classroom_id: str):
    body = {"classroom_id": classroom_id}
    return client.request("DELETE", f"/schedule/{schedule_id}", json=body)