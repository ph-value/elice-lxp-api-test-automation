# part1_api_automation 실행 가이드

`part1_api_automation`은 Elice LXP의 학생, 교육자, 공통 API를 권한별·시나리오별로 검증하는 pytest 기반 API 자동화 테스트입니다.

## 목차

- [사전 준비](#사전-준비)
- [의존성 설치](#의존성-설치)
- [환경변수 설정](#환경변수-설정)
- [테스트 실행](#테스트-실행)
- [리포트 생성](#리포트-생성)
- [테스트 범위](#테스트-범위)
- [이슈 리포트](#이슈-리포트)
- [운영 서비스 보호 기준](#운영-서비스-보호-기준)
- [주요 파일 구조](#주요-파일-구조)
- [참고](#참고)

## 사전 준비

- Python 3.11 이상을 권장합니다.
- 명령어는 저장소 루트 디렉터리에서 실행합니다.
- 테스트 대상 URL, 계정 정보, 클래스 ID는 환경변수로 주입합니다.
- 민감 정보가 포함된 `.env`, 계정, 토큰, 비밀번호는 Git에 커밋하지 않습니다.

## 의존성 설치

의존성 설치는 저장소 루트에서 생성한 가상환경을 활성화한 상태를 기준으로 안내합니다.

가상환경을 생성하고 `part1_api_automation/requirements.txt`를 설치합니다.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r part1_api_automation/requirements.txt
```

macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r part1_api_automation/requirements.txt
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
OTHER_STUDENT_ID=...
LOGIN_EMAIL=...
LOGIN_PASSWORD=...
API_TIMEOUT=15
API_MIN_REQUEST_INTERVAL=0.5
API_MAX_CONCURRENT_REQUESTS=1
```

## 테스트 실행

전체 테스트를 실행합니다.

```powershell
pytest part1_api_automation/tests
```

특정 테스트 파일만 실행할 수 있습니다.

```powershell
pytest part1_api_automation/tests/test_student_class_home.py
```

특정 테스트 클래스나 함수만 실행할 수 있습니다.

```powershell
pytest part1_api_automation/tests/test_educator_class_home.py::TestEducatorClassHomeCoursePermission
```

## 리포트 생성

HTML 리포트와 JUnit 리포트를 함께 생성합니다.

```powershell
pytest part1_api_automation/tests --html=part1_api_automation/reports/report.html --self-contained-html --junitxml=part1_api_automation/reports/junit.xml
```

생성 결과:

- `part1_api_automation/reports/report.html`
- `part1_api_automation/reports/junit.xml`

pytest-html 리포트에는 테스트 설명과 실패 시 API 요청/응답 정보가 첨부됩니다. 

민감한 헤더, 토큰, 비밀번호, 주요 ID 값은 리포트 생성 단계에서 마스킹합니다.

pytest-html 리포트 구성, request/response 첨부 기준, 민감 정보 마스킹 기준은 [`docs/pytest-html-reporting.md`](../docs/pytest-html-reporting.md)를 참고합니다.

## 테스트 범위

| 구분 | 주요 테스트 |
|---|---|
| 학생 API | 클래스 홈, 학습 과목 목록, 학습 단원 목록, 대시보드 진도, 강의 상세, 강의 자료 목록 |
| 교육자 API | 클래스 홈, 학습 과목 목록, 과목 소개, 강의 상세, 강의 자료 목록, 수업 일정 생성·삭제 |
| 공통 API | 게시글, 클래스 홈 대시보드, 수업 일정 목록·날짜별 조회 |
| 권한 검증 | 무권한 클래스 접근, 학습자/교육자 권한 차이, 타인 게시글 수정 제한 |

## 이슈 리포트

자동화 테스트 중 확인된 권한 정책 관련 이슈는 GitLab 이슈 리포트에서 상세 재현 절차, 기대 결과, 실제 결과를 확인할 수 있습니다. 관련 내용은 [이슈 리포트 목록](https://kdt-gitlab.elice.io/qa_track/class_04/qa-project2/team_2/elice-lxp-api-test-automation/-/issues)을 참고합니다.

## 운영 서비스 보호 기준

운영 서비스 보호 기준은 저장소 루트 [`README.md`](../README.md)의 `Safety Design (운영 서비스 보호 설계)` 섹션에서 통합 관리합니다. Part 1 API 자동화는 해당 기준에 따라 병렬 실행 제한, 요청 간 최소 간격, no-retry 정책, 테스트 데이터 사용 원칙을 적용합니다.

## 주요 파일 구조

| 경로 | 설명 |
|---|---|
| `part1_api_automation/README.md` | Part 1 API 자동화 테스트 실행 가이드 |
| `part1_api_automation/requirements.txt` | Part 1 테스트 실행에 필요한 Python 의존성 목록 |
| `part1_api_automation/pytest.ini` | pytest 테스트 수집 규칙과 기본 옵션 |
| `part1_api_automation/conftest.py` | 환경변수 로드, 인증 세션 생성, 공통 fixture, pytest-html 리포트 설정 |
| `part1_api_automation/constants.py` | 테스트에서 공유하는 상수 값 |
| `part1_api_automation/tests/` | 학생, 교육자, 공통 권한별 API 자동화 테스트 케이스 |
| `part1_api_automation/utils/` | API 요청 공통 클라이언트와 기능별 API 호출 헬퍼 |
| `part1_api_automation/reports/` | HTML, JUnit 테스트 리포트 산출물 생성 위치 |

## 참고

- 테스트 수집 규칙은 `pytest.ini`에 정의되어 있습니다.
- 공통 fixture와 pytest-html 리포트 설정은 `conftest.py`에서 관리합니다.
- GitLab CI에서는 `part1_api_automation/reports/`를 테스트 산출물로 보관합니다.
