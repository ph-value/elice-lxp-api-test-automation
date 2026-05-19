# elice-lxp-api-test-automation

Elice LXP API 테스트 자동화와 부하 테스트 결과 분석 자료를 관리하는 저장소입니다.

## 개요

이 저장소는 두 영역으로 구성되어 있습니다.

- `part1_api_automation`: Python, pytest, requests 기반 API 자동화 테스트
- `part2_load_analysis`: JMeter 실행 결과와 팀별 부하 테스트 결과 데이터

API 자동화 테스트는 클래스 홈 대시보드의 수업 일정 조회 API를 대상으로 하며, 인증 토큰과 조직 정보를 환경변수로 주입해 실행합니다.

## 사용 기술

- Python
- pytest
- requests
- python-dotenv
- pytest-html

## 주요 파일

```text
part1_api_automation/
  conftest.py
  pytest.ini
  requirements.txt
  tests/
    test_student_class_home.py
  utils/
    api_client.py

part2_load_analysis/
  data/
    team2_results/
    team3_results/
  analysis/
  jmeter_draft/
  reports/
```

## API 자동화 테스트

`part1_api_automation/tests/test_student_class_home.py`에는 학생 권한으로 클래스 홈 대시보드의 오늘 수업 일정 API를 호출하는 테스트가 포함되어 있습니다.

테스트는 다음 내용을 확인합니다.

- `/schedule/by_date` API 응답 상태 코드가 `200`인지 확인
- 응답 `Content-Type`이 JSON 형식인지 확인
- 응답 본문에서 수업 일정 요약 정보를 출력

API 호출은 `part1_api_automation/utils/api_client.py`의 `ApiClient`를 통해 수행합니다. 기본 헤더에는 `Authorization`, `x-elice-org-name-short`, `User-Agent` 등이 포함됩니다.

## 환경변수

테스트 실행 전 `part1_api_automation/.env` 파일을 만들고 필요한 값을 설정합니다.

```env
BASE_URL_CLASSROOM=https://example.com
CLASSROOM_ID=12345
ELICE_ORG_NAME_SHORT=example-org
STUDENT_TOKEN=Bearer student-token
EDUCATOR_TOKEN=Bearer educator-token
API_TIMEOUT=15
```

`STUDENT_TOKEN` 또는 `EDUCATOR_TOKEN`이 없으면 `AUTHORIZATION` 값을 공통 토큰으로 사용할 수 있습니다.

```env
AUTHORIZATION=Bearer token
```

민감 정보가 포함된 `.env` 파일은 Git 추적 대상에서 제외됩니다.

## 설치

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

## 실행

`part1_api_automation` 디렉터리에서 pytest를 실행합니다.

```powershell
cd part1_api_automation
pytest
```

HTML 리포트가 필요하면 다음 명령을 사용합니다.

```powershell
pytest tests/ --html=reports/report.html
```

`pytest.ini` 설정에 따라 테스트 파일은 `tests` 디렉터리의 `test_*.py` 패턴을 기준으로 수집됩니다.

## 부하 테스트 결과 자료

`part2_load_analysis/data`에는 팀별 부하 테스트 결과 파일이 보관되어 있습니다.

- `team2_results`: CSV, XML 형식의 테스트 결과와 요약 파일
- `team3_results`: CSV, XLSX 형식의 테스트 결과와 요약 파일

`analysis`, `jmeter_draft`, `reports` 디렉터리는 부하 테스트 분석 자료, JMeter 관련 파일, 리포트 산출물을 구분해 관리하는 위치입니다.

## 주의사항

- 운영 환경을 대상으로 테스트할 때는 승인된 계정과 토큰만 사용합니다.
- 쓰기, 수정, 삭제 요청은 테스트 데이터에 한해 실행합니다.
- 부하 테스트는 운영 환경에서 임의로 실행하지 않습니다.
- `.env`, 토큰, 계정 정보 등 민감 정보는 커밋하지 않습니다.
- 재생성 가능한 테스트 산출물과 캐시는 `.gitignore` 기준에 따라 Git에서 제외합니다.
