# pytest-html 기반 API 테스트 리포트 가이드

## 문서 목적

이 문서는 API 테스트 리포트의 생성 방식, 포함 정보, 확인 기준, 민감 정보 처리 기준을 이해하기 위한 가이드입니다.

README가 프로젝트 전체 실행 방법을 설명한다면, 이 문서는 `pytest-html` 기반 리포트의 구성과 관리 기준을 정리합니다.

## 리포트 생성 방법

HTML 리포트는 저장소 루트 디렉터리에서 생성합니다.

```powershell
pytest part1_api_automation/tests --html=part1_api_automation/reports/report.html --self-contained-html
```

captured stdout, stderr, log 영역을 제외한 리포트는 다음 옵션을 함께 사용해 생성합니다.

```powershell
pytest part1_api_automation/tests --html=part1_api_automation/reports/report.html --self-contained-html --show-capture=no
```

JUnit 리포트까지 함께 생성하려면 다음 명령을 사용합니다.

```powershell
pytest part1_api_automation/tests --junitxml=part1_api_automation/reports/junit.xml --html=part1_api_automation/reports/report.html --self-contained-html
```

생성된 리포트는 다음 경로에서 확인합니다.

```text
part1_api_automation/reports/report.html
part1_api_automation/reports/junit.xml
```

GitLab CI에서는 `part1_api_automation` 디렉터리로 이동한 뒤 다음 명령을 실행합니다.

```bash
python -m pytest --junitxml=reports/junit.xml --html=reports/report.html --self-contained-html
```

CI 실행 전 `part1_api_automation/reports` 디렉터리를 생성하고, 실행 후 해당 디렉터리를 artifact로 보관합니다.

## 리포트 확인 기준

리포트의 테스트별 상세 정보는 다음 항목으로 구성됩니다.

- 테스트 결과: passed, failed, skipped, error
- 실패한 테스트의 assertion message
- 실패 지점의 traceback
- 테스트 실행 시간
- 테스트 메서드 docstring 기반 설명(docstring이 있는 경우)
- 실패한 API 테스트의 request/response 상세 정보

## API 테스트 리포트에 포함되는 정보

API 테스트 리포트는 테스트 결과와 실패 분석 정보를 포함합니다.

모든 테스트에 포함되는 정보는 다음과 같습니다.

- 테스트 케이스 이름
- 테스트 실행 결과
- 테스트 메서드 docstring 기반 설명
- 테스트 실행 시간

실패한 API 테스트에 추가되는 정보는 다음과 같습니다.

- assertion error message와 traceback
- 마지막 API 요청의 method, URL, headers, params, data, json
- 마지막 API 응답의 status code, elapsed_ms, headers, body

## 테스트 설명 표시 기준

테스트 메서드에 작성한 docstring은 HTML 리포트의 `Test description` 섹션에 표시됩니다.

docstring 표시 기준은 다음과 같습니다.

- 성공, 실패와 관계없이 모든 테스트에 표시합니다.
- docstring이 없는 테스트에는 `Test description` 섹션을 표시하지 않습니다.

## 요청/응답 정보 첨부 기준

요청/응답 정보는 다음 기준으로 첨부합니다.

- 실패한 API 테스트에는 요청 정보와 응답 정보를 함께 남깁니다.
- 성공한 테스트에는 요청/응답 정보를 첨부하지 않습니다.
- 요청/응답 정보는 테스트 함수에서 사용한 fixture 중 이름이 `_client`로 끝나고 `ApiClient` 인스턴스인 fixture를 대상으로 수집합니다.
- 각 `ApiClient`의 `last_exchange`에 저장된 마지막 요청/응답 정보를 첨부합니다.
- 응답 body가 너무 크면 5,000자까지만 표시하고 이후 내용은 `<truncated>`로 표시합니다.
- 동일 테스트에서 여러 API 클라이언트 fixture를 사용하는 경우, 각 클라이언트 fixture에 남아 있는 마지막 요청/응답 정보를 각각 첨부합니다.

리포트에 첨부되는 request/response JSON 문자열은 최대 5,000자까지 표시하며, 초과분은 `... <truncated>` 문구로 대체합니다. 이 제한은 `pytest_html_report.py`의 `MAX_REPORT_TEXT_LENGTH` 값으로 관리합니다.

권장 형식은 다음과 같습니다.

```text
Request
- method
- url
- headers
- params
- data
- json

Response
- status_code
- elapsed_ms
- headers
- body
```

현재 프로젝트의 API 요청은 주로 `ApiClient`를 통해 실행되며, 리포트용 요청/응답 캡처는 공통 client와 `pytest_runtest_makereport` hook에서 관리합니다.

request/response 정보는 링크 파일이 아니라 테스트 상세 화면의 접이식 HTML 블록으로 표시됩니다.

## 실행 환경 메타데이터

리포트 메타데이터에는 pytest-html/pytest-metadata 기본 항목이 포함될 수 있으며, 프로젝트 식별을 위해 다음 항목을 추가합니다.

메타데이터 항목은 다음과 같습니다.

- `Project`: `elice-lxp-api-test-automation`
- `Test Type`: `API`

`conftest.py`의 `pytest_configure`에서 `configure_report_metadata()`를 호출해 위 값을 설정합니다. 리포트 공유 시 불필요한 CI 환경 정보가 노출되지 않도록 `CI`, `CI_` prefix, `GITLAB_` prefix 메타데이터는 제거합니다.

인증 토큰, 비밀번호, 세션키, 개인 계정 정보, base URL, 조직 식별자는 메타데이터에 포함하지 않습니다.

## 민감 정보 마스킹 기준

리포트 공유를 고려해 민감 정보는 마스킹합니다.

다음 값은 리포트에 원문으로 남기지 않습니다.

- `Authorization`
- `Cookie`
- `Set-Cookie`
- `password`
- `sessionkey`
- `token` 계열 필드
- `classroom_id`
- `educator_classroom_id`
- `course_id`
- `email`
- `phone`
- access token, refresh token
- URL path 또는 query string에 포함된 UUID 형태의 내부 식별자

마스킹 예시는 다음과 같습니다.

```text
Authorization: <masked>
password: <masked>
sessionkey: <masked>
classroom_id: <masked>
```

리포트에 request body 또는 response body를 첨부할 때도 동일한 기준을 적용합니다. URL query string에 민감 필드가 포함된 경우에도 값을 마스킹합니다.

마스킹 후 URL 예시는 다음과 같습니다.

```text
https://api-classroom.elice.io/schedule/by_date?classroom_id=%3Cmasked%3E&date=2026-05-18
```

응답 헤더의 `Date`, `Content-Type`, `Server`, `CF-RAY` 등은 기본 마스킹 대상에 포함하지 않습니다. 외부 공유 범위가 넓은 경우 response headers 축소를 별도 검토합니다.

마스킹 로직은 `part1_api_automation/utils/pytest_html_report.py`의 `_mask_sensitive()`와 `_mask_url()`에서 관리합니다.

## 산출물 관리 기준

리포트 파일 관리 기준은 다음과 같습니다.

- 리포트는 `part1_api_automation/reports/` 경로에 생성합니다.
- `reports/` 디렉터리는 `.gitignore`에 포함되어 Git 추적 대상에서 제외합니다.
- GitLab CI에서는 `part1_api_automation/reports/`를 artifact로 보관합니다.
- artifact 보관 기간은 7일입니다.
- GitLab JUnit 테스트 리포트는 `part1_api_automation/reports/junit.xml`을 사용합니다.
- 오래된 로컬 리포트가 최신 실행 결과로 오해될 수 있으므로, 공유 전 파일 생성 시각을 확인합니다.

CI 자동 실행 기준은 다음과 같습니다.

- dev 브랜치를 대상으로 하는 Merge Request에서 `part1_api_automation/**/*` 변경이 있을 때 실행합니다.
- GitLab Web UI에서 수동으로 실행한 pipeline에서도 실행합니다.
- dev 대상 Merge Request이지만 `part1_api_automation/**/*` 변경이 없으면 skip job이 실행됩니다.

## 향후 확장 방향

향후 확장 항목은 다음과 같습니다.

- binary 또는 파일 응답에 대한 별도 첨부 기준 정리
- 외부 공유용 리포트에서 response headers 축소
- 여러 API를 호출하는 테스트의 요청/응답 이력 관리
