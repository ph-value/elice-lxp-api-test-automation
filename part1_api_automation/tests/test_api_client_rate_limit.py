import pytest

from part1_api_automation.utils import api_client as api_client_module
from part1_api_automation.utils.api_client import ApiClient


@pytest.fixture(autouse=True)
def reset_api_client_rate_limit_state():
    """
    _last_request_started_at은 마지막 요청이 시작된 시각을 저장해 다음 요청의 대기 시간을 계산합니다.
    클래스 변수라 테스트 간에 공유되므로, None으로 초기화해 각 테스트가 "이전 요청 없음" 상태에서 시작하게 합니다.
    값이 남아 있으면 다음 테스트의 첫 요청도 이전 테스트 요청 이후의 경과 시간으로 rate limit을 계산하게 됩니다.
    """
    ApiClient._last_request_started_at = None
    yield
    ApiClient._last_request_started_at = None


def test_wait_for_rate_limit_spaces_request_starts(monkeypatch):
    """
    연속 요청 사이의 경과 시간이 설정된 최소 간격보다 짧으면,
    부족한 시간만큼 대기한 뒤 다음 요청을 시작하는지 검증합니다.
    실제 서버를 호출하지 않고 보호 로직만 고정하기 위한 테스트입니다.
    """
    current_time = [100.0]
    sleep_calls = []

    # monkeypatch로 시간 함수를 임시 대체해 실제 대기 없이 간격 계산만 확인합니다.
    monkeypatch.setattr(api_client_module.time, "monotonic", lambda: current_time[0])

    def fake_sleep(seconds: float) -> None:
        sleep_calls.append(seconds)
        current_time[0] += seconds

    monkeypatch.setattr(api_client_module.time, "sleep", fake_sleep)

    client = ApiClient("https://example.com", min_request_interval=0.5)

    # 첫 호출은 이전 요청이 없으므로 즉시 통과하고, 두 번째 호출은 0.4초를 더 기다려야 합니다.
    client._wait_for_rate_limit()
    current_time[0] += 0.1
    client._wait_for_rate_limit()

    assert sleep_calls == pytest.approx([0.4])
    assert ApiClient._last_request_started_at == pytest.approx(100.5)


def test_min_request_interval_can_be_loaded_from_env(monkeypatch):
    """
    API_MIN_REQUEST_INTERVAL 환경변수로 요청 간 최소 간격을 조정할 수 있는지 검증합니다.
    """
    # monkeypatch.setenv는 이 테스트가 끝나면 환경변수를 원래 상태로 되돌립니다.
    monkeypatch.setenv("API_MIN_REQUEST_INTERVAL", "0.25")

    client = ApiClient("https://example.com")

    assert client.min_request_interval == 0.25


def test_min_request_interval_rejects_negative_env_value(monkeypatch):
    """
    음수 간격은 호출 제한을 무의미하게 만들 수 있으므로 설정 단계에서 차단합니다.
    """
    monkeypatch.setenv("API_MIN_REQUEST_INTERVAL", "-0.1")

    with pytest.raises(ValueError, match="API_MIN_REQUEST_INTERVAL"):
        ApiClient("https://example.com")
