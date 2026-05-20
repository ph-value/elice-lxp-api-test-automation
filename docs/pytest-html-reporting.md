# pytest-html 기반 API 테스트 리포트 가이드

## 문서 목적

이 문서는 API 테스트 리포트의 생성 방식, 포함 정보, 확인 기준, 민감 정보 처리 기준을 이해하기 위한 가이드입니다.

README가 프로젝트 전체 실행 방법을 설명한다면, 이 문서는 `pytest-html` 기반 리포트의 구성과 관리 기준을 정리합니다.

## 리포트 생성 방법

HTML 리포트는 `part1_api_automation` 디렉터리에서 생성합니다.

```powershell
cd part1_api_automation
pytest --html=reports/report.html --self-contained-html
```

captured stdout, stderr, log 영역을 제외한 리포트는 다음 옵션을 함께 사용해 생성합니다.

```powershell
pytest --html=reports/report.html --self-contained-html --show-capture=no
```

생성된 리포트는 다음 경로에서 확인합니다.

```text
part1_api_automation/reports/report.html
```

## 리포트 확인 기준

리포트의 테스트별 상세 정보는 다음 항목으로 구성됩니다.

- 테스트 결과: passed, failed, skipped, error
- 실패한 테스트의 assertion message
- 실패 지점의 traceback
- 테스트 실행 시간
- 테스트 메서드 docstring 기반 설명
- 실패한 API 테스트의 request/response 상세 정보

## API 테스트 리포트에 포함되는 정보

API 테스트 리포트는 테스트 결과와 실패 분석 정보를 포함합니다.

모든 테스트에 포함되는 정보는 다음과 같습니다.

- 테스트 케이스 이름
- 테스트 실행 결과
- 테스트 메서드 docstring 기반 설명
- 테스트 실행 시간

실패한 API 테스트에 추가되는 정보는 다음과 같습니다.

- assertion error message
- 요청 method
- 요청 URL
- query params
- request body
- response status code
- response body

## 테스트 설명 표시 기준

테스트 메서드에 작성한 docstring은 HTML 리포트의 `Test description` 섹션에 표시됩니다.

docstring 표시 기준은 다음과 같습니다.

- 성공, 실패와 관계없이 모든 테스트에 표시합니다.
- docstring이 없는 테스트에는 `Test description` 섹션을 표시하지 않습니다.


## 요청/응답 정보 첨부 기준

요청/응답 정보는 다음 기준으로 첨부합니다.

- 실패한 API 테스트에는 요청 정보와 응답 정보를 함께 남깁니다.
- 성공한 테스트에는 요청/응답 정보를 첨부하지 않습니다.
- 응답 body가 너무 크면 핵심 필드 또는 일부 내용만 남깁니다.
- binary 응답이나 파일 응답은 본문 전체를 리포트에 포함하지 않습니다.
- 동일 테스트에서 여러 API를 호출하는 경우, 실패 원인과 가장 가까운 요청/응답을 우선 남깁니다.

권장 형식은 다음과 같습니다.

```text
Request
- method
- url
- params
- body

Response
- status_code
- elapsed
- body
```

현재 프로젝트의 API 요청은 주로 `ApiClient`를 통해 실행되며, 리포트용 요청/응답 캡처는 공통 client와 pytest hook에서 관리합니다.

request/response 정보는 링크 파일이 아니라 테스트 상세 화면의 접이식 HTML 블록으로 표시됩니다.

## 실행 환경 메타데이터

리포트에는 테스트 실행 환경을 식별하기 위한 메타데이터를 포함합니다.

메타데이터 항목은 다음과 같습니다.

- 프로젝트명
- 테스트 유형
- 실행 환경
- base URL
- 조직 식별자
- 실행 시각

단, 인증 토큰, 비밀번호, 세션키, 개인 계정 정보는 메타데이터에 포함하지 않습니다.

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
- access token
- refresh token
- 개인 이메일, 전화번호 등 개인정보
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

## 산출물 관리 기준

리포트 파일 관리 기준은 다음과 같습니다.

- 리포트는 `part1_api_automation/reports/` 경로에 생성합니다.
- `reports/` 디렉터리는 Git에 커밋하지 않습니다.
- 공유가 필요한 경우 HTML 파일을 별도 전달하거나 CI artifact로 보관합니다.
- 오래된 리포트가 최신 실행 결과로 오해되지 않도록 파일명 또는 생성 시각을 확인합니다.

## 향후 확장 방향

향후 확장 항목은 다음과 같습니다.

- response body가 큰 경우 요약 또는 일부만 첨부
- CI artifact 업로드 설정 추가
- 외부 공유용 리포트에서 response headers 축소
- 여러 API를 호출하는 테스트의 요청/응답 이력 관리
