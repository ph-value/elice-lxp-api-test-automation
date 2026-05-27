import html
import inspect
import json
import os
import re
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pytest_metadata.plugin import metadata_key

from part1_api_automation.utils.api_client import ApiClient


SENSITIVE_KEYWORDS = (
    "authorization",
    "cookie",
    "password",
    "sessionkey",
    "token",
)
SENSITIVE_FIELD_NAMES = {
    "classroom_id",
    "course_id",
    "educator_classroom_id",
    "email",
    "phone",
}
UUID_PATTERN = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
MAX_REPORT_TEXT_LENGTH = 5000
API_CLIENT_FIXTURE_SUFFIX = "_client"
CI_METADATA_PREFIXES = ("CI_", "GITLAB_")
CI_METADATA_KEYS = {"CI"}


def configure_report_metadata(config) -> None:
    metadata = config.stash[metadata_key]
    _remove_ci_metadata(metadata)
    metadata["Project"] = "elice-lxp-api-test-automation"
    metadata["Test Type"] = "API"
    metadata["Base URL Classroom"] = os.getenv("BASE_URL_CLASSROOM", "")
    metadata["Base URL REST"] = os.getenv("BASE_URL_REST", "")
    metadata["Org"] = os.getenv("ELICE_ORG_NAME_SHORT", "")


def add_report_extras(item, report, pytest_html) -> None:
    extras = getattr(report, "extras", [])

    docstring = _get_test_docstring(item)
    if docstring:
        extras.append(pytest_html.extras.html(_to_docstring_html(docstring)))

    if report.failed:
        extras.extend(_build_api_exchange_extras(item, pytest_html))

    report.extras = extras


def remove_empty_or_hidden_capture_output(data: list[str], hide_capture_output: bool) -> None:
    if data == ["No log output captured."]:
        data.clear()
        return

    if not hide_capture_output:
        return

    data[:] = [entry for entry in data if not _is_capture_section(entry)]


def _remove_ci_metadata(metadata) -> None:
    for key in list(metadata):
        if key in CI_METADATA_KEYS or key.startswith(CI_METADATA_PREFIXES):
            metadata.pop(key, None)


def _build_api_exchange_extras(item, pytest_html) -> list[Any]:
    extras = []

    for fixture_name, fixture_value in item.funcargs.items():
        if not fixture_name.endswith(API_CLIENT_FIXTURE_SUFFIX):
            continue
        if not isinstance(fixture_value, ApiClient):
            continue
        if not fixture_value.last_exchange:
            continue

        exchange = _mask_sensitive(fixture_value.last_exchange)
        extras.append(pytest_html.extras.html(_to_report_html(fixture_name, exchange)))

    return extras


def _is_capture_section(entry: str) -> bool:
    return any(
        section_name in entry
        for section_name in (
            "Captured stdout",
            "Captured stderr",
            "Captured log",
        )
    )


def _mask_sensitive(value: Any) -> Any:
    if isinstance(value, dict):
        masked = {}
        for key, nested_value in value.items():
            key_text = str(key).lower()
            if _is_sensitive_key(key_text):
                masked[key] = "<masked>"
            elif key_text == "url" and isinstance(nested_value, str):
                masked[key] = _mask_url(nested_value)
            else:
                masked[key] = _mask_sensitive(nested_value)
        return masked

    if isinstance(value, list):
        return [_mask_sensitive(item) for item in value]

    return value


def _is_sensitive_key(key: str) -> bool:
    return key in SENSITIVE_FIELD_NAMES or any(keyword in key for keyword in SENSITIVE_KEYWORDS)


def _mask_url(url: str) -> str:
    parts = urlsplit(url)
    masked_query = []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if _is_sensitive_key(key.lower()):
            masked_query.append((key, "<masked>"))
        else:
            masked_query.append((key, UUID_PATTERN.sub("<masked>", value)))

    path = UUID_PATTERN.sub("<masked>", parts.path)
    query = urlencode(masked_query)
    return urlunsplit((parts.scheme, parts.netloc, path, query, parts.fragment))


def _to_report_text(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    if len(text) <= MAX_REPORT_TEXT_LENGTH:
        return text

    return f"{text[:MAX_REPORT_TEXT_LENGTH]}\n... <truncated>"


def _to_report_html(fixture_name: str, value: Any) -> str:
    escaped_text = html.escape(_to_report_text(value))
    escaped_title = html.escape(f"{fixture_name} request/response")
    return (
        "<details open>"
        f"<summary>{escaped_title}</summary>"
        "<pre style='white-space: pre-wrap; word-break: break-word; "
        "max-height: 520px; overflow: auto; padding: 12px; "
        "border: 1px solid #d0d7de; border-radius: 6px; "
        "background: #f6f8fa;'>"
        f"{escaped_text}"
        "</pre>"
        "</details>"
    )


def _get_test_docstring(item) -> str:
    docstring = getattr(item.function, "__doc__", None)
    if not docstring:
        return ""

    return inspect.cleandoc(docstring)


def _to_docstring_html(docstring: str) -> str:
    escaped_text = html.escape(docstring)
    return (
        "<details open>"
        "<summary>Test description</summary>"
        "<pre style='white-space: pre-wrap; word-break: break-word; "
        "padding: 12px; border: 1px solid #d0d7de; "
        "border-radius: 6px; background: #ffffff;'>"
        f"{escaped_text}"
        "</pre>"
        "</details>"
    )
