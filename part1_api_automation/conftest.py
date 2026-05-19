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
def classroom_id():
    return _get_required_env("CLASSROOM_ID")

@pytest.fixture(scope="session") # 교육자 classroom_id 추가
def educator_classroom_id():
    return _get_required_env("EDUCATOR_CLASSROOM_ID")


@pytest.fixture(scope="session")
def student_token():
    # 역할별 토큰이 없으면 초기 세팅용 공통 토큰을 사용합니다.
    return _get_required_env("STUDENT_TOKEN", "AUTHORIZATION")


@pytest.fixture(scope="session")
def educator_token():
    # 역할별 토큰이 없으면 초기 세팅용 공통 토큰을 사용합니다.
    return _get_required_env("EDUCATOR_TOKEN", "AUTHORIZATION")


@pytest.fixture(scope="session")
def org_name_short():
    return _get_required_env("ELICE_ORG_NAME_SHORT")


@pytest.fixture(scope="session")
def api_timeout():
    return ApiClient._get_timeout_from_env("API_TIMEOUT", default=15.0)


@pytest.fixture(scope="session")
def student_client(classroom_api_base_url, student_token, org_name_short, api_timeout):
    return ApiClient(
        base_url=classroom_api_base_url,
        authorization=student_token,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )


@pytest.fixture(scope="session")
def educator_client(classroom_api_base_url, educator_token, org_name_short, api_timeout):
    return ApiClient(
        base_url=classroom_api_base_url,
        authorization=educator_token,
        org_name_short=org_name_short,
        timeout=api_timeout,
    )
