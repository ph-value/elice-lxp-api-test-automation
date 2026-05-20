# elice-lxp-api-test-automation

## 1. 프로젝트 소개

Elice LXP API 테스트 자동화와 부하 테스트 결과 분석 자료를 관리하는 저장소입니다.

이 저장소는 크게 두 영역으로 구성되어 있습니다.

- `part1_api_automation`: Python, pytest, requests 기반 API 자동화 테스트 입니다.
- `part2_load_analysis`: 부하 테스트 결과 데이터를 분석하여 응답 시간, 처리량, 에러율 등 주요 성능 지표를 확인하고 병목 가능성을 정리하는 파트입니다.

### 사용 기술

- Python
- pytest
- requests
- python-dotenv
- pytest-html

## 2. 테스트 범위

현재 API 자동화 테스트 범위는 `part1_api_automation/tests`에 작성된 테스트를 기준으로 합니다.

- 클래스 홈 대시보드 수업 일정 조회
- 수업 일정 목록 조회
- 날짜별 수업 일정 조회
- 학습 과목 목록 조회
- 필수 파라미터 누락 시 오류 응답 검증


주요 검증 항목은 다음과 같습니다.

- API 응답 상태 코드
- 응답 `Content-Type`
- 응답 body의 기본 자료형
- 응답 body 내 필수 필드 존재 여부
- 필수 파라미터 누락 시 예상 오류 코드 반환 여부

## 3. 프로젝트 구조

```text
elice-lxp-api-test-automation/
  README.md
  docs/
    pytest-html-reporting.md
  part1_api_automation/
    conftest.py
    constants.py
    pytest.ini
    requirements.txt
    tests/
      test_common_class_home.py
      test_common_schedule.py
      test_educator_schedule.py
      test_student_class_study_list.py
    utils/
      api_client.py
      api_schedule.py
  part2_load_analysis/
    data/
      team2_results/
      team3_results/
```

## 4. 설치 방법

Windows PowerShell 기준:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r part1_api_automation\requirements.txt
```

macOS 또는 Linux 기준:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r part1_api_automation/requirements.txt
```

테스트 실행 전 `part1_api_automation/.env` 파일을 만들고 필요한 환경변수를 설정합니다.

```env
BASE_URL_CLASSROOM=https://example.com
BASE_URL_REST=https://example.com
BASE_URL_COURSE=https://example.com
BASE_URL_DASHBOARD=https://example.com
CLASSROOM_ID=12345
EDUCATOR_CLASSROOM_ID=67890
LOGIN_EMAIL=user@example.com
LOGIN_PASSWORD=password
ELICE_ORG_NAME_SHORT=example-org
API_TIMEOUT=15
```

민감 정보가 포함된 `.env` 파일은 Git 추적 대상에서 제외됩니다.

## 5. 실행 방법

`part1_api_automation` 디렉터리에서 pytest를 실행합니다.

```powershell
cd part1_api_automation
pytest
```

특정 테스트 파일만 실행하려면 다음과 같이 실행합니다.

```powershell
pytest tests/test_common_schedule.py
```

`pytest.ini` 설정에 따라 테스트 파일은 `tests` 디렉터리의 `test_*.py` 패턴을 기준으로 수집됩니다.

## 6. 리포트 확인 방법

HTML 리포트가 필요하면 다음 명령을 사용합니다.

```powershell
cd part1_api_automation
pytest --html=reports/report.html --self-contained-html
```

테스트 완료 후 생성된 리포트는 다음 경로에서 확인합니다.

```text
part1_api_automation/reports/report.html
```

`reports/` 디렉터리는 테스트 산출물 경로이며 Git 추적 대상에서 제외됩니다.

pytest-html 기반 리포트 설정, API 테스트 리포트에 포함할 정보, 민감 정보 마스킹 기준은 [`docs/pytest-html-reporting.md`](docs/pytest-html-reporting.md)에 정리되어 있습니다.

## 7. 테스트 설계 기준

테스트 대상 API는 API_spec 문서와 개발자도구 Network 탭에서 확인한 실제 화면 호출 API를 기준으로 선정했습니다.

### 우선순위 판단 기준

- 클래스 홈, 학습 과목, 수업 일정 등 핵심 화면 구성에 필요한 API
- 사용자 역할 또는 권한에 따라 응답 차이가 발생할 수 있는 API
- 필수 파라미터 누락 시 오류 검증이 가능한 API
- 반복 실행해도 운영 데이터에 영향을 주지 않는 조회성 API
- 응답 구조와 주요 필드 검증이 가능한 API

## 8. 결과 요약

Part 1 API 테스트 자동화에서는 주요 화면 흐름에 사용되는 API를 대상으로 정상 요청과 필수 파라미터 누락 케이스를 중심으로 검증했습니다.

테스트 실행 결과는 pytest-html을 통해 HTML 리포트로 생성되며, `reports/report.html`에서 확인할 수 있습니다.

테스트 실행 결과는 다음과 같습니다.

- 총 테스트 케이스 수: 00개
- Passed: 00개
- Failed: 00개
- Skipped: 00개

## 9. 주의사항

본 테스트는 제공된 계정과 테스트 환경을 기준으로 작성되었습니다.  
실행 전 `.env` 또는 설정 파일에 필요한 base URL, 로그인 계정, classroom_id 등의 값이 올바르게 설정되어 있는지 확인해야 합니다.

테스트 실행 시 다음 사항에 주의합니다.

- 실제 운영 데이터에 영향을 줄 수 있는 생성/수정/삭제 API는 자동화 대상에서 제외하거나 별도 확인 후 실행
- 세션키, 계정 정보 등 민감 정보는 코드에 직접 작성하지 않음
- 권한 검증 테스트는 계정 권한과 역할 조건에 따라 결과가 달라질 수 있음
- 테스트 실행 환경에 따라 응답 데이터 개수나 일부 필드 값은 달라질 수 있음

## 10. 개선 예정 사항

현재는 핵심 화면 흐름에 사용되는 조회성 API를 우선으로 자동화했습니다.  
추후에는 테스트 안정성과 검증 범위를 높이기 위해 다음 항목을 개선할 예정입니다.

- 응답 스키마 검증 강화
- 권한별 계정 조건을 분리한 Permission Test 보완
- 테스트 데이터 fixture 분리 및 재사용성 개선
- 실패 케이스 발생 시 요청/응답 로그 저장 방식 개선
- GitLab CI 연동을 통한 테스트 실행 및 HTML 리포트 생성 자동화
- API_spec 문서와 실제 화면 호출 API 간 차이 목록 정리
