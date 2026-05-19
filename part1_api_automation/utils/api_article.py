from utils.api_client import ApiClient
 
 
def get_articles(client: ApiClient, classroom_id: str, skip: int, count: int):
    params = {
        "skip": skip,
        "count": count,
    }
    return client.get(f"/classroom/{classroom_id}/article", params=params)
 
 
def get_articles_missing_param(client: ApiClient, classroom_id: str, params: dict):
    return client.get(f"/classroom/{classroom_id}/article", params=params)