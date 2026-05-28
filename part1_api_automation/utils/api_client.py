import os
import threading
import time
from typing import Any
from urllib.parse import urlparse
import requests
from part1_api_automation.constants import STUDENT_ORG_NAME_SHORT

class ApiClient:
    # 모든 ApiClient 인스턴스가 하나의 호출 간격 기준을 공유합니다.
    _rate_limit_lock = threading.Lock()
    _last_request_started_at: float | None = None

    def __init__(
        self,
        base_url: str,
        authorization: str | None = None,
        org_name_short: str = STUDENT_ORG_NAME_SHORT,
        timeout: float = 10.0,
        min_request_interval: float | None = None,
    ) -> None:
        if not base_url:
            raise ValueError("base_url 값이 필요합니다.")

        if timeout <= 0:
            raise ValueError("timeout은 0보다 커야 합니다.")

        # 운영 서비스 보호를 위해 기본 요청 간 최소 간격을 환경변수로 제어합니다.
        if min_request_interval is None:
            min_request_interval = self._get_non_negative_float_from_env(
                "API_MIN_REQUEST_INTERVAL",
                default=0.5,
            )

        if min_request_interval < 0:
            raise ValueError("min_request_interval은 0 이상이어야 합니다.")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.min_request_interval = min_request_interval
        self.last_exchange: dict[str, Any] | None = None
        self.session = requests.Session()
        # Session 재사용과 공통 인증/조직 헤더 주입을 한 곳에서 관리합니다.
        self.session.headers.update(
            self._build_default_headers(
                authorization=authorization,
                org_name_short=org_name_short,
            )
        )

    def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        return self.request("GET", path, params=params, headers=headers)

    def post(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        json: Any | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        return self.request("POST", path, params=params, data=data, json=json, headers=headers)

    def delete(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        return self.request("DELETE", path, params=params, headers=headers)

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        json: Any | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        # 실제 네트워크 호출 직전에 rate limit을 통과시킵니다.
        self._wait_for_rate_limit()
        response = self.session.request(
            method=method,
            url=self._build_url(path),
            params=params,
            data=data,
            json=json,
            headers=headers,
            timeout=self.timeout,
        )
        self.last_exchange = self._build_exchange(response, params=params, data=data, json=json)
        return response

    def _build_exchange(
        self,
        response: requests.Response,
        params: dict[str, Any] | None,
        data: dict[str, Any] | None,
        json: Any | None,
    ) -> dict[str, Any]:
        # pytest-html 리포트에 첨부할 마지막 요청/응답 정보를 구성합니다.
        try:
            response_body: Any = response.json()
        except ValueError:
            response_body = response.text

        return {
            "request": {
                "method": response.request.method,
                "url": response.request.url,
                "headers": dict(response.request.headers),
                "params": params,
                "data": data,
                "json": json,
            },
            "response": {
                "status_code": response.status_code,
                "elapsed_ms": round(response.elapsed.total_seconds() * 1000, 2),
                "headers": dict(response.headers),
                "body": response_body,
            },
        }

    def _build_default_headers(
        self,
        authorization: str | None,
        org_name_short: str,
    ) -> dict[str, str]:
        # API 호출에 공통으로 필요한 기본 헤더를 생성합니다.
        headers = {
            "Host": urlparse(self.base_url).netloc,
            "User-Agent": "PostmanRuntime/7.54.0",
            "Accept": "*/*",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "x-elice-org-name-short": org_name_short,
        }

        if authorization:
            headers["Authorization"] = authorization

        return headers

    def _build_url(self, path: str) -> str:
        # base_url의 끝 slash와 path의 시작 slash 차이를 흡수해 URL을 안정적으로 조합합니다.
        return f"{self.base_url}/{path.lstrip('/')}"

    def _wait_for_rate_limit(self) -> None:
        if self.min_request_interval <= 0:
            return

        # 마지막 요청 시작 시각을 기준으로 부족한 간격만큼 대기합니다.
        with self._rate_limit_lock:
            now = time.monotonic()
            if self._last_request_started_at is not None:
                elapsed = now - self._last_request_started_at
                wait_seconds = self.min_request_interval - elapsed
                if wait_seconds > 0:
                    time.sleep(wait_seconds)
                    now = time.monotonic()

            ApiClient._last_request_started_at = now

    @staticmethod
    def _get_timeout_from_env(timeout_env: str, default: float) -> float:
        # API_TIMEOUT처럼 반드시 0보다 커야 하는 시간 설정을 읽습니다.
        timeout_value = os.getenv(timeout_env)
        if not timeout_value:
            return default

        try:
            timeout = float(timeout_value)
        except ValueError as exc:
            raise ValueError(f"{timeout_env} 환경변수는 숫자로 설정해주세요.") from exc

        if timeout <= 0:
            raise ValueError(f"{timeout_env} 환경변수는 0보다 큰 숫자로 설정해주세요.")

        return timeout

    @staticmethod
    def _get_non_negative_float_from_env(env_name: str, default: float) -> float:
        # API_MIN_REQUEST_INTERVAL처럼 0을 허용하는 시간 설정을 읽습니다.
        env_value = os.getenv(env_name)
        if not env_value:
            return default

        try:
            value = float(env_value)
        except ValueError as exc:
            raise ValueError(f"{env_name} 환경변수는 숫자로 설정해주세요.") from exc

        if value < 0:
            raise ValueError(f"{env_name} 환경변수는 0 이상의 숫자로 설정해주세요.")

        return value
