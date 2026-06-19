# elice-lxp-api-test-automation

Elice LXP 주요 API의 기능·권한 검증을 자동화하고, 제공된 성능 테스트 데이터를 분석해 1,000명 규모의 Spike Traffic 대응 시나리오 개선안을 정리하기 위한 프로젝트입니다.

## Team 2 Info

- 이혜지(팀장): 
  - Part 1: API 자동화 프로젝트의 공통 실행 구조 설계 및 정리
  - Part 1: 로그인 sessionkey 기반 API 클라이언트 fixture 정리와 공통 상수화 적용
  - Part 1: 클래스 홈 학습 과목, 학습 현황, 수업 일정, 게시판 영역의 조회·경계값·네거티브 시나리오 작성
  - Part 1: pytest-html 리포트 개선 및 GitLab CI 파이프라인 구성
  - Part 1: API 요청 rate limit, 동시성 제한, no-retry 정책 등 운영 서비스 보호 설계 보완
  - Part 1: 팀원 코드 리뷰 및 테스트 시나리오 품질 점검
  - Part 1: "Elice LXP API QA 자동화 기획 및 결과 보고서" 초안 작성
  - Part 2: "성능 테스트 데이터 분석 및 Spike Traffic 시나리오 개선 보고서" 초안 작성
  - Part 2: 1,000명 스파이크 테스트용 JMeter 단계 시나리오의 동적 인증 헤더, 토큰 CSV 흐름 보완
- [김현갑](https://github.com/Hyeongab): 
  - Part 1: 학습자·교육자 학습 과목, 단원, 강의 자료 영역의 검증 시나리오 작성
  - Part 1: 학습 현황 대시보드와 교육자 과목 추가 흐름 검증
  - Part 1: 학습자 클래스 홈 학습 현황과 과목 평균 실습·테스트 점수 권한 검증 보완
  - Part 1: 교육자 과목 추가·삭제, 강의 생성, 강의 자료 목록 조회 시나리오 리팩토링
  - Part 1: 공용 상수, fixture, parametrize 기반으로 학습 과목·단원 테스트 구조 개선
  - Part 1: 필수 파라미터 누락, 잘못된 ID 등 예외 케이스 정리
  - Part 2: 1,000명 스파이크 테스트용 JMeter 단계 시나리오 검토 및 동적 인증 헤더 적용
  - Part 2: "성능 테스트 데이터 분석 및 Spike Traffic 시나리오 개선 보고서" 검수
- [유호선](https://github.com/hsyou1129): 
  - Part 1: 게시판 조회·삭제, 권한, 경계값 검증 시나리오 작성
  - Part 1: 수업 일정 목록 조회, 날짜별 조회, 생성·삭제, 경계값 검증 시나리오 작성
  - Part 1: 과목 소개 조회 시나리오 작성 및 공통 권한 API 테스트 보완
  - Part 1: 게시판·수업 일정 API 호출 헬퍼 통합과 테스트 데이터 정리 흐름 개선
  - Part 1: 삭제 teardown, cleanup 검증, 중복 삭제 제거 등 테스트 안정성 보완
  - Part 2: 부하 테스트 결과 데이터 전처리 및 성능 지표 분석
  - Part 2: TPS, 응답 시간, 안정성 분석 스크립트와 산출물 구조 정리
  - Part 2: CSV 기반 데이터 소스 전환, 기준선 보정, 교차 검증 및 P95 기반 임계점 예측 구현
  - Part 2: "성능 테스트 데이터 분석 및 Spike Traffic 시나리오 개선 보고서" 초안 작성 및 JMeter 시나리오 초안 작성

## 목차

- [Overview](#overview)
- [실행 전 설정](#실행-전-설정)
- [How to Run (Part 1 - API Automation)](#how-to-run-part-1---api-automation)
- [How to Run (Part 2 - Load Analysis)](#how-to-run-part-2---load-analysis)
- [Part 2 Analysis Summary](#part-2-analysis-summary)
- [Bug Report Summary](#bug-report-summary)
- [Safety Design (운영 서비스 보호 설계)](#safety-design-운영-서비스-보호-설계)
- [주요 파일 및 디렉터리](#주요-파일-및-디렉터리)

## Overview

프로젝트는 다음 두 영역으로 구성됩니다.

- `part1_api_automation`: Python, pytest, requests 기반으로 Elice LXP의 학습자·교육자·공통 주요 API를 권한별, 시나리오별로 검증하는 API QA 자동화 영역입니다. 테스트 설계, 실행 구조, 리포트, 운영 서비스 보호 정책은 ["Elice LXP API QA 자동화 기획 및 결과 보고서"](./docs/Part1%20Elice%20LXP%20API%20자동화%20기획%20및%20결과%20보고서.pdf)에 정리했습니다.
- `part2_load_analysis`: 제공된 부하 테스트 결과 데이터를 기반으로 응답 시간, 처리량, 오류율, 안정성 등 성능 지표를 분석하고, 분석 결과를 바탕으로 1,000명 규모의 Spike Traffic 대비 JMeter 시나리오 개선안을 정리하는 영역입니다. 상세 내용은 ["성능 테스트 데이터 분석 및 Spike Traffic 시나리오 개선 보고서"](./docs/Part%202%20성능%20테스트%20데이터%20분석%20및%20Spike%20Traffic%20시나리오%20개선%20보고서.pdf)에 정리했습니다.

## 실행 전 설정

모든 명령은 저장소 루트 디렉터리에서 실행합니다. Python 3.11 이상 사용을 권장합니다.

격리된 Python 환경에서 실행하려면 저장소 루트에서 가상환경을 생성하고 활성화합니다. 가상환경 이름은 예시이며, 필요에 따라 변경할 수 있습니다.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## How to Run (Part 1 - API Automation)

### 환경변수 설정

테스트 실행 전 다음 환경변수를 설정해야 합니다. 

로컬에서는 `part1_api_automation/.env` 파일을 사용할 수 있고, CI에서는 GitLab CI/CD Variables로 주입합니다.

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

민감 정보가 포함된 `.env`, 계정, 토큰, 비밀번호는 Git에 커밋하지 않습니다.

### 테스트 실행

API 자동화 테스트는 저장소 루트 디렉터리에서 실행합니다.

```powershell
pip install -r part1_api_automation/requirements.txt
pytest part1_api_automation/tests
```

### 리포트 생성

HTML 리포트와 JUnit 리포트를 함께 생성하려면 다음 명령을 사용합니다.

```powershell
pytest part1_api_automation/tests --html=part1_api_automation/reports/report.html --self-contained-html --junitxml=part1_api_automation/reports/junit.xml
```

pytest-html 리포트 구성, request/response 첨부 기준, 민감 정보 마스킹 기준은 [`docs/pytest-html-reporting.md`](./docs/pytest-html-reporting.md)를 참고하세요.

상세 내용은 [`part1_api_automation/README.md`](./part1_api_automation/README.md)를 참고하세요.

## 최종 발표 제출 자료

QA 교육 과정 최종 프로젝트 발표 시 제출한 API 자동화 테스트 결과 리포트입니다.  
pytest-html로 생성된 HTML 리포트이며, 테스트 케이스별 실행 결과와 주요 요청/응답 정보를 확인할 수 있습니다.

- API 자동화 테스트 리포트: [`report.html`](./docs/report.html)

> GitHub 화면에서는 HTML 리포트가 직접 렌더링되지 않을 수 있으므로, 파일을 다운로드한 후 브라우저에서 열어 확인해주세요.

## How to Run (Part 2 - Load Analysis)

Part 2는 제공된 부하 테스트 데이터를 통합·정제한 뒤 TPS, 응답 시간, 안정성, 교차 검증 분석 스크립트를 순차 실행합니다.

### 실행 스크립트

Windows와 macOS 환경에서 동일한 흐름으로 검증할 수 있도록 OS별 실행 스크립트를 제공합니다. 

스크립트는 현재 터미널에서 사용 중인 Python 환경에 `part2_load_analysis/requirements.txt`에 정의된 Part 2 전용 의존성을 설치하고 분석 스크립트를 순서대로 실행합니다.

Windows PowerShell:

```powershell
.\part2_load_analysis\run_part2.ps1
```

macOS:

```bash
chmod +x part2_load_analysis/run_part2.sh
./part2_load_analysis/run_part2.sh
```

### 실행 순서

스크립트 내부 실행 순서는 다음과 같습니다.

```text
python -m part2_load_analysis.main
python -m part2_load_analysis.scripts.run_tps
python -m part2_load_analysis.scripts.run_latency
python -m part2_load_analysis.scripts.run_stability
python -m part2_load_analysis.scripts.run_cross_validation
```

### 산출물

분석 산출물은 `part2_load_analysis/output/`에 생성됩니다. 상세 실행 가이드는 [`part2_load_analysis/README.md`](./part2_load_analysis/README.md)를 참고하세요.

## Part 2 Analysis Summary

제공된 QA 2팀·3팀의 부하 테스트 데이터를 기준으로 10명~100명 구간의 평균 응답 시간, TPS, Error Rate, Max Response Time, Std. Dev.를 분석했습니다. 최대 100명 부하 구간에서는 Error Rate 0%를 유지했고, 평균 응답 시간과 최대 응답 시간도 Fail 기준 이내로 확인되어 전반적으로 안정적인 성능을 보였습니다.

다만 `Auth` API는 평균 응답 시간이 약 454\~461ms로 다른 API 대비 3\~4배 높아 주요 병목 후보로 확인되었습니다. 또한 시험 제출 API는 동시 제출 요청이 집중될 경우 Std. Dev.와 Max Response Time이 증가하는 경향이 있어, 고부하 상황에서 DB Lock 경합이나 Deadlock 가능성을 추가로 검증해야 하는 항목으로 분류했습니다.

P95 응답 시간 기반 추세 분석에서는 2팀 데이터 기준 약 193명부터 Warning 기준 초과 가능성이, 약 528명부터 Fail 기준 초과 가능성이 예측되었습니다. 따라서 1,000명 규모의 Spike Traffic 상황은 기존 100명 부하 결과만으로 안정적인 대응을 보장하기 어렵고, 개선된 JMeter 시나리오를 통한 실측 검증이 필요합니다.

1,000명 부하 테스트 시나리오는 [`spike_test_1000users.jmx`](./part2_load_analysis/jmeter_draft/spike_test_1000users.jmx) 파일을 참조하세요.

## Bug Report Summary

자동화 테스트 중 권한 정책 확인이 필요한 주요 접근 제어 이슈를 확인했습니다.

- **무권한 클래스의 교육자 클래스 홈 데이터 접근 가능**
  - 발견 시나리오: 권한이 없는 `classroom_id`로 교육자 클래스 홈의 학습 과목 수, 학습 과목 목록, 학습현황 그래프 API 호출
  - 기대 결과: `403 Forbidden`
  - 실제 결과: `200 OK`와 응답 데이터 반환
  - 영향 범위: 비소속 클래스의 학습 과목 및 학습현황 데이터 노출 가능성
  - 관련 리포트: (비공개 레포지토리로 링크 삭제)
- **다른 학습자의 학습 정보 접근 가능**
  - 발견 시나리오: 학습자 계정으로 다른 학습자 ID의 과목 목록 API 호출
  - 기대 결과: `403 Forbidden`
  - 실제 결과: `200 OK`와 학습 상태 정보 반환
  - 영향 범위: 타 학습자의 과목 목록 및 학습 상태 정보 노출 가능성
  - 관련 리포트: (비공개 레포지토리로 링크 삭제)

해당 동작이 정책상 허용되지 않는 접근이라면 결함 등록과 API 권한 검증 수정이 필요합니다. 현재 테스트에서는 실제 동작을 기록하기 위해 관련 케이스를 `xfail`로 관리합니다.

## Safety Design (운영 서비스 보호 설계)

본 자동화는 운영 서비스에 불필요한 부하나 데이터 변경을 만들지 않도록 다음 원칙으로 설계했습니다.

### 보호 기준

- **동시성 통제**: pytest 기본 실행 방식에 따라 병렬 실행을 사용하지 않으며, `ApiClient`가 `API_MAX_CONCURRENT_REQUESTS` 기준으로 단일 Python 프로세스 안에서 동시에 활성화되는 요청 수를 제한합니다. 기본값은 1입니다.
- **호출 빈도 상한**: `ApiClient`가 실제 요청 직전에 `API_MIN_REQUEST_INTERVAL` 기준으로 요청 간 최소 간격을 강제합니다. 기본값은 0.5초이며, 여러 `ApiClient` 인스턴스가 번갈아 호출되어도 공통 제한을 적용합니다.
- **재시도 정책**: no-retry 정책을 채택합니다. `ApiClient`는 `5xx` 응답을 받더라도 자동 재호출하지 않고 실패 응답을 그대로 노출해, 서버 불안정 상황에서 추가 부하가 발생하지 않도록 합니다.
- **실행 시점**: 이 프로젝트는 Part 1 API 자동화와 Part 2 부하 테스트 결과 분석으로 구성되어 있습니다. pytest 기반 자동화 대상은 `part1_api_automation`이며, `part2_load_analysis`는 성능 테스트 결과를 분석하는 영역이므로 pytest 실행 대상과 연관이 없습니다. GitLab CI 파이프라인은 `part1_api_automation/**/*`에 변경 사항이 있고 dev 브랜치를 대상으로 하는 Merge Request가 생성된 경우에만 전체 API 테스트를 실행하도록 제한합니다. 불필요한 push마다 Production 대상 API 테스트가 반복 실행되지 않도록 하며, 테스트 코드 개발 중에는 변경 중인 테스트 파일 또는 관련 테스트 함수만 부분 실행해 반복 검증이 전체 Production API 호출로 확대되지 않도록 했습니다.

### 설계 근거와 한계

아래 내용은 보호 기준을 코드와 실행 환경 관점에서 보완 설명한 것입니다.
- 모든 API 요청에는 `API_TIMEOUT`을 적용해 응답 지연 상황에서 테스트가 무기한 대기하지 않도록 했습니다. 기본값은 15초이며, 환경변수로 조정할 수 있습니다.
- 모든 API 요청은 `ApiClient.request()`에서 rate limit을 통과한 뒤 실행됩니다. 이 제한은 테스트 케이스별 호출 수가 늘어나거나 여러 base URL용 클라이언트가 함께 사용되더라도 운영 서비스로 향하는 요청 속도를 낮추기 위한 안전장치입니다.
- `API_MIN_REQUEST_INTERVAL`은 요청 시작 간 최소 간격입니다. 기본값 0.5초는 기능 검증 속도를 크게 해치지 않으면서 순간 호출 집중을 줄이기 위한 보수적인 값이며, `0`으로 설정하면 제한을 해제할 수 있습니다.
- `API_MAX_CONCURRENT_REQUESTS`는 동시에 활성화될 수 있는 요청 수 상한입니다. 기본값 1은 현재 순차 실행 정책을 코드 차원에서도 강제하기 위한 값입니다. 현재 pytest 기본 실행에서는 대부분 즉시 통과하지만, 향후 하나의 테스트나 공통 유틸 안에서 `ThreadPoolExecutor`, `threading.Thread` 같은 스레드 기반 병렬 API 호출이 추가될 경우 응답 대기 중인 요청이 여러 개 쌓이지 않도록 보호합니다.
- 이 동시성 제한은 단일 Python 프로세스 안에서 동작합니다. `pytest-xdist`처럼 여러 프로세스로 테스트를 병렬 실행하는 경우에는 프로세스 간 세마포어가 공유되지 않으므로, 해당 실행 방식은 별도 승인과 프로세스 간 제한 장치가 있을 때만 사용해야 합니다.
- Part 1 API 자동화는 부하 테스트나 장애 회복성 검증이 아니라 Production 환경 대상 기능 검증을 목적으로 합니다. 따라서 `5xx` 응답은 운영 서비스 불안정 신호로 간주하고, `ApiClient`는 이를 자동 재시도로 복구하려 하지 않고 그대로 반환합니다. 테스트 중 `500 Internal Server Error` 또는 실제 서비스 접속 지연이 확인되면 실행을 즉시 중단하고 보고합니다.
- no-retry 정책은 일시적인 장애로 테스트가 실패할 가능성을 감수하더라도, 자동화 코드가 장애 상황에서 반복 호출을 만들어 운영 서비스를 더 악화시키지 않도록 하기 위한 선택입니다.
- GitLab CI는 `part1_api_automation/**/*`에 변경 사항이 있고 dev 대상 Merge Request가 생성된 경우에만 전체 테스트를 실행하도록 제한합니다. 이 저장소의 Part 2는 부하 테스트 결과 분석 자료이며 pytest 기반 API 자동화 실행 대상이 아닙니다. 불필요한 push마다 Production 대상 API 테스트가 반복 실행되지 않도록 하며, 테스트 코드 개발 중에는 변경 중인 테스트 파일 또는 관련 테스트 함수만 부분 실행해 반복 검증 과정의 호출량을 줄입니다.
- 인증 정보와 대상 URL은 환경변수로 주입합니다. 코드에 계정, 비밀번호, 토큰을 하드코딩하지 않아 실행 환경별로 접근 범위를 분리할 수 있습니다.
- 쓰기, 수정, 삭제 요청은 테스트 데이터에 한해 실행하는 것을 원칙으로 합니다. 다만 실제 운영 환경을 대상으로 실행하면 데이터 변경 가능성이 있으므로 승인된 계정과 테스트용 데이터가 준비된 경우에만 실행해야 합니다.
- 자동 재시도와 병렬 실행을 의도적으로 사용하지 않아 장애 상황에서 호출 폭증을 만들 가능성을 낮췄습니다. 반대로 대규모 동시성 검증은 이 자동화의 목적이 아니며, 별도의 승인된 부하 테스트 시나리오에서만 수행해야 합니다.

## 주요 파일 및 디렉터리

| 경로 | 설명 |
|---|---|
| `part1_api_automation/README.md` | Part 1 API 자동화 테스트 실행 가이드 |
| `part1_api_automation/tests/` | 학생, 교육자, 공통 권한별 API 자동화 테스트 케이스 |
| `part1_api_automation/utils/` | API 요청 공통 클라이언트와 기능별 API 호출 헬퍼 |
| `part1_api_automation/conftest.py` | 테스트 환경변수 로드, 인증 세션 생성, 공통 fixture 및 pytest-html 리포트 설정 |
| `part1_api_automation/reports/` | API 자동화 테스트 리포트 산출물 생성 위치 |
| `part2_load_analysis/README.md` | Part 2 부하 테스트 결과 분석 실행 가이드 |
| `part2_load_analysis/requirements.txt` | Part 2 데이터 분석 실행에 필요한 전용 Python 의존성 목록 |
| `part2_load_analysis/main.py` | 부하 테스트 원본 데이터를 통합·정제해 병합 데이터를 생성하는 진입점 |
| `part2_load_analysis/data/` | 팀별 부하 테스트 결과 원본 데이터 |
| `part2_load_analysis/src/` | 부하 테스트 결과 로드, 경로 관리, 전처리 로직 |
| `part2_load_analysis/analysis/` | TPS, 응답 시간, 안정성, 교차 검증 그래프 생성 로직 |
| `part2_load_analysis/scripts/` | TPS, 응답 시간, 안정성, 교차 검증 분석 실행 스크립트 |
| `part2_load_analysis/run_part2.ps1` | Windows PowerShell용 Part 2 전체 실행 스크립트 |
| `part2_load_analysis/run_part2.sh` | macOS용 Part 2 전체 실행 스크립트 |
| `part2_load_analysis/output/` | 병합 데이터와 분석 그래프 산출물 생성 위치 |
| `part2_load_analysis/reports/` | 부하 테스트 분석 리포트 |
| `part2_load_analysis/jmeter_draft/` | 1,000명 부하 테스트 시나리오 참조 위치 |
| `.gitlab-ci.yml` | GitLab CI 기반 API 테스트 자동화 설정 |
| `docs/` | 테스트 리포트 안내 등 보조 문서 |
