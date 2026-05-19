import os
import sys
from pathlib import Path

import pytest
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = Path(__file__).resolve().parent / ".env"

# part1_api_automation/.env 파일의 환경변수를 로드합니다.
load_dotenv(ENV_PATH)

# pytest 실행 위치와 무관하게 프로젝트 패키지를 import할 수 있게 합니다.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from part1_api_automation.utils.api_client import ApiClient


def _get_required_env(*env_names: str) -> str:
    """필수 환경변수를 조회하고, 없으면 명확한 에러를 발생시킵니다."""
    for env_name in env_names:
        env_value = os.getenv(env_name)
        if env_value:
            return env_value

    joined_env_names = " 또는 ".join(env_names)
    raise ValueError(f"{joined_env_names} 환경변수를 설정해주세요.")


@pytest.fixture(scope="session")
def classroom_api_base_url():
    return _get_required_env("BASE_URL_CLASSROOM")


@pytest.fixture(scope="session")
def rest_api_base_url():
    return _get_required_env("BASE_URL_REST")


@pytest.fixture(scope="session")
def course_api_base_url():
    return _get_required_env("BASE_URL_COURSE")


@pytest.fixture(scope="session")
def dashboard_api_base_url():
    return _get_required_env("BASE_URL_DASHBOARD")


@pytest.fixture(scope="session")
def classroom_id():
    return _get_required_env("CLASSROOM_ID")

@pytest.fixture(scope="session") # 교육자 classroom_id 추가
def educator_classroom_id():
    return _get_required_env("EDUCATOR_CLASSROOM_ID")


@pytest.fixture(scope="session")
def student_email():
    return _get_required_env("LOGIN_EMAIL", "STUDENT_EMAIL", "EMAIL")


@pytest.fixture(scope="session")
def student_password():
    return _get_required_env("LOGIN_PASSWORD", "STUDENT_PASSWORD", "PASSWORD")


@pytest.fixture(scope="session")
def org_name_short():
    return _get_required_env("ELICE_ORG_NAME_SHORT")


@pytest.fixture(scope="session")
def api_timeout():
    return ApiClient._get_timeout_from_env("API_TIMEOUT", default=15.0)


# 로그인 API를 호출하여 세션키를 얻는 fixture입니다. 이 세션키는 이후 API 클라이언트에서 인증 헤더로 사용됩니다.
@pytest.fixture(scope="session")
def auth_sessionkey(rest_api_base_url, student_email, student_password, org_name_short, api_timeout):
    auth_client = ApiClient(
        base_url=rest_api_base_url,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )
    response = auth_client.post(
        "/global/auth/login/",
        data={
            "email": student_email,
            "password": student_password,
        },
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    response_json = response.json()
    sessionkey = response_json.get("sessionkey")

    if response.status_code != 200 or not sessionkey:
        raise ValueError(f"로그인 실패: status_code={response.status_code}, response={response_json}")

    return f"Bearer {sessionkey}"


# API 클라이언트 인스턴스를 생성하는 fixture들입니다. Base URL과 인증 정보를 전달하여 ApiClient 객체를 반환합니다
@pytest.fixture(scope="session")
def rest_client(rest_api_base_url, auth_sessionkey, org_name_short, api_timeout):
    return ApiClient(
        base_url=rest_api_base_url,
        authorization=auth_sessionkey,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )


@pytest.fixture(scope="session")
def course_client(course_api_base_url, auth_sessionkey, org_name_short, api_timeout):
    return ApiClient(
        base_url=course_api_base_url,
        authorization=auth_sessionkey,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )


@pytest.fixture(scope="session")
def classroom_client(classroom_api_base_url, auth_sessionkey, org_name_short, api_timeout):
    return ApiClient(
        base_url=classroom_api_base_url,
        authorization=auth_sessionkey,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )


@pytest.fixture(scope="session")
def dashboard_client(dashboard_api_base_url, auth_sessionkey, org_name_short, api_timeout):
    return ApiClient(
        base_url=dashboard_api_base_url,
        authorization=auth_sessionkey,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )
