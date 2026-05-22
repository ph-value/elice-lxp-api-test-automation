from utils.api_client import ApiClient
 
 
def get_articles(client: ApiClient, classroom_id: str, skip: int, count: int):
    params = {
        "skip": skip,
        "count": count,
    }
    return client.get(f"/classroom/{classroom_id}/article", params=params)
 
 
def get_articles_missing_param(client: ApiClient, classroom_id: str, params: dict):
    return client.get(f"/classroom/{classroom_id}/article", params=params)
 
 
def get_article_detail(client: ApiClient, org: str, board_article_id: int):
    params = {
        "board_article_id": board_article_id,
    }
    return client.get(f"/org/{org}/board/article/get/", params=params)
 
 
def create_or_update_article(
    client: ApiClient,
    org: str,
    title: str,
    content: str,
    is_secret: bool,
    classroom_id: str,
    board_article_id: int | None = None,
):
    
    #POST /org/{org}/board/article/edit/ - 게시글 신규 작성 또는 수정
    #board_article_id 없으면 신규 작성, 있으면 수정
    
    data = {
        "title": title,
        "content": content,
        "is_secret": is_secret,
        "classroom_id": classroom_id,
    }
    if board_article_id is not None:
        data["board_article_id"] = board_article_id
 
    return client.request("POST", f"/org/{org}/board/article/edit/", data=data)

def delete_article(client: ApiClient, org: str, board_article_id: int):
    data = {"board_article_id": board_article_id}
    return client.request("POST", f"/org/{org}/board/article/delete/", data=data)