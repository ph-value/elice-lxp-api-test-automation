from utils.api_client import ApiClient
 
 
def get_course_info(client: ApiClient, org: str, course_id: int):
    """GET /org/{org}/course/get/ - 과목 소개 조회"""
    params = {"course_id": course_id}
    return client.get(f"/org/{org}/course/get/", params=params)