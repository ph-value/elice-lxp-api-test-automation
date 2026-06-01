from utils.api_client import ApiClient
 
 
def get_schedule(client: ApiClient, params: dict):
    return client.get("/schedule", params=params)
 
 
def get_schedule_by_date(client: ApiClient, params: dict):
    return client.get("/schedule/by_date", params=params)
 
 
def create_schedule(client: ApiClient, body: dict):
    return client.post("/schedule", json=body)
 
 
def delete_schedule(client: ApiClient, schedule_id: str, classroom_id: str):
    body = {"classroom_id": classroom_id}
    return client.request("DELETE", f"/schedule/{schedule_id}", json=body)