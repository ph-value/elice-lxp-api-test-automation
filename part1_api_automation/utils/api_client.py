import os
from typing import Any
from urllib.parse import urlparse
import requests
from part1_api_automation.constants import QATRACK

class ApiClient:
    def __init__(
        self,
        base_url: str,
        authorization: str | None = None,
        org_name_short: str = QATRACK,
        timeout: float = 10.0,
    ) -> None:
        if not base_url:
            raise ValueError("base_url 값이 필요합니다.")

        if timeout <= 0:
            raise ValueError("timeout은 0보다 커야 합니다.")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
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

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        json: Any | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        return self.session.request(
            method=method,
            url=self._build_url(path),
            params=params,
            data=data,
            json=json,
            headers=headers,
            timeout=self.timeout,
        )

    def _build_default_headers(
        self,
        authorization: str | None,
        org_name_short: str,
    ) -> dict[str, str]:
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
        return f"{self.base_url}/{path.lstrip('/')}"

    @staticmethod
    def _get_timeout_from_env(timeout_env: str, default: float) -> float:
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
