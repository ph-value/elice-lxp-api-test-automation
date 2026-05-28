import pytest

from part1_api_automation.utils.api_client import ApiClient


@pytest.fixture(autouse=True)
def reset_api_client_concurrency_state():
    """
    동시성 제한 세마포어는 ApiClient 클래스 변수라 테스트 간에 공유됩니다.
    각 테스트가 기본 상한 1에서 시작하도록 공유 상태를 초기화합니다.
    """
    ApiClient._configure_concurrency_limit(1)
    ApiClient._last_request_started_at = None
    yield
    ApiClient._configure_concurrency_limit(1)
    ApiClient._last_request_started_at = None


def test_max_concurrent_requests_can_be_loaded_from_env(monkeypatch):
    """
    API_MAX_CONCURRENT_REQUESTS 환경변수로 동시 활성 요청 수 상한을 조정할 수 있는지 검증합니다.
    """
    monkeypatch.setenv("API_MAX_CONCURRENT_REQUESTS", "2")

    client = ApiClient("https://example.com", min_request_interval=0)

    assert client.max_concurrent_requests == 2
    assert ApiClient._max_concurrent_requests == 2


def test_max_concurrent_requests_rejects_zero_env_value(monkeypatch):
    """
    동시 활성 요청 수 상한은 최소 1이어야 하므로 0 이하 값은 설정 단계에서 차단합니다.
    """
    monkeypatch.setenv("API_MAX_CONCURRENT_REQUESTS", "0")

    with pytest.raises(ValueError, match="API_MAX_CONCURRENT_REQUESTS"):
        ApiClient("https://example.com", min_request_interval=0)
