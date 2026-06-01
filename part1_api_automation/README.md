# part1_api_automation 실행 가이드

`part1_api_automation`은 Elice LXP의 학생, 교육자, 공통 API를 권한별·시나리오별로 검증하는 pytest 기반 API 자동화 테스트입니다.

## 사전 준비

- Python 3.11 이상을 권장합니다.
- 명령어는 `part1_api_automation` 디렉터리에서 실행합니다.
- 테스트 대상 URL, 계정 정보, 클래스 ID는 환경변수로 주입합니다.
- 민감 정보가 포함된 `.env`, 계정, 토큰, 비밀번호는 Git에 커밋하지 않습니다.

## 의존성 설치

가상환경을 생성하고 `part1_api_automation/requirements.txt`를 설치합니다.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
cd part1_api_automation
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
cd part1_api_automation
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

## 환경변수 설정

로컬 실행 시 `part1_api_automation/.env` 파일을 생성하고 다음 값을 설정합니다.

```env
BASE_URL_CLASSROOM=https://...
BASE_URL_REST=https://...
BASE_URL_COURSE=https://...
BASE_URL_DASHBOARD=https://...
CLASSROOM_ID=...
EDUCATOR_CLASSROOM_ID=...
LOGIN_EMAIL=...
LOGIN_PASSWORD=...
API_TIMEOUT=15
API_MIN_REQUEST_INTERVAL=0.5
API_MAX_CONCURRENT_REQUESTS=1
```

## 테스트 실행

전체 테스트를 실행합니다.

```powershell
pytest
```

특정 테스트 파일만 실행할 수 있습니다.

```powershell
pytest tests/test_student_class_home.py
```

특정 테스트 클래스나 함수만 실행할 수 있습니다.

```powershell
pytest tests/test_educator_class_home.py::TestEducatorClassHomeCoursePermission
```

## 리포트 생성

HTML 리포트와 JUnit 리포트를 함께 생성합니다.

```powershell
pytest --html=part1_api_automation/reports/report.html --self-contained-html --junitxml=reports/junit.xml
```

생성 결과:

- `reports/report.html`
- `reports/junit.xml`

pytest-html 리포트에는 테스트 설명과 실패 시 API 요청/응답 정보가 첨부됩니다. 

민감한 헤더, 토큰, 비밀번호, 주요 ID 값은 리포트 생성 단계에서 마스킹합니다.

## 테스트 범위

| 구분 | 주요 테스트 |
|---|---|
| 학생 API | 클래스 홈, 학습 과목 목록, 학습 단원 목록, 대시보드 진도, 강의 상세, 강의 자료 목록 |
| 교육자 API | 클래스 홈, 학습 과목 목록, 과목 소개, 강의 상세, 강의 자료 목록, 수업 일정 생성·삭제 |
| 공통 API | 게시글, 클래스 홈 대시보드, 수업 일정 목록·날짜별 조회 |
| 권한 검증 | 무권한 클래스 접근, 학습자/교육자 권한 차이, 타인 게시글 수정 제한 |

## 운영 서비스 보호 기준

- 병렬 실행을 사용하지 않고 pytest 기본 순차 실행을 기준으로 합니다.
- `ApiClient`에서 `API_MAX_CONCURRENT_REQUESTS` 기준의 동시 활성 요청 수 상한을 강제합니다. 기본값은 1이며, 향후 스레드 기반 병렬 API 호출이 추가되더라도 단일 Python 프로세스 안에서 요청이 여러 개 쌓이지 않도록 보호합니다.
- `ApiClient`에서 `API_MIN_REQUEST_INTERVAL` 기준의 요청 간 최소 간격을 강제해 순간 호출량을 제한합니다. 기본값은 0.5초입니다.
- Part 1 API 자동화는 부하 테스트나 장애 회복성 검증이 아니라 Production 환경 대상 기능 검증을 목적으로 합니다.
- API 클라이언트는 no-retry 정책을 따릅니다. `5xx` 응답을 자동 재호출하지 않고 그대로 노출해, 서버 불안정 상황에서 반복 호출이 발생하지 않도록 했습니다.
- 테스트 중 `500 Internal Server Error` 또는 실제 서비스 접속 지연이 확인되면 실행을 즉시 중단하고 보고합니다.
- 모든 요청에는 `API_TIMEOUT`을 적용해 지연 응답 상황에서 테스트가 무기한 대기하지 않도록 했습니다.
- 전체 API 테스트는 `part1_api_automation/**/*`에 변경 사항이 있고 dev 브랜치를 대상으로 하는 Merge Request가 생성된 경우에만 GitLab CI에서 실행되도록 제한합니다.
- 이 저장소는 Part 1 API 자동화와 Part 2 부하 테스트 결과 분석으로 구성되어 있으며, Part 2는 성능 테스트 결과를 분석하는 영역이므로 pytest 기반 API 자동화 실행 대상과 연관이 없습니다.
- 테스트 코드 개발 중에는 변경 중인 테스트 파일 또는 관련 테스트 함수만 부분 실행합니다.
- 쓰기, 수정, 삭제 요청은 테스트 데이터에 한해 실행합니다.
- 운영 환경을 대상으로 실행할 때는 승인된 계정과 클래스 ID만 사용합니다.

## 참고

- 테스트 수집 규칙은 `pytest.ini`에 정의되어 있습니다.
- 공통 fixture와 pytest-html 리포트 설정은 `conftest.py`에서 관리합니다.
- GitLab CI에서는 `part1_api_automation/reports/`를 테스트 산출물로 보관합니다.
