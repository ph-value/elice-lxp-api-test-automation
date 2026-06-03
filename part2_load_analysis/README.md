# part2_load_analysis 실행 가이드

`part2_load_analysis`는 제공받은 QA 2팀·3팀의 부하 테스트 결과 데이터를 공통 분석 형식으로 정리하고, TPS, 응답 시간, 안정성, 교차 검증 지표를 그래프로 생성하는 데이터 분석 영역입니다.

분석 결과는 1,000명 규모의 Spike Traffic 대응 시나리오 개선안을 정리하기 위한 근거 자료로 사용합니다.

본 문서는 Part 2 분석 영역의 파일 구성, 실행 방법, 데이터 전처리 흐름, 산출물 확인 기준을 안내합니다.

상세 분석 결과와 Spike Traffic 시나리오 개선 방향은 "Part 2 성능 테스트 데이터 분석 및 Spike Traffic 시나리오 개선 보고서"를 참고합니다.

## Overview

Part 2는 다음 분석 흐름으로 구성됩니다.

- 제공받은 QA 2팀·3팀의 부하 테스트 결과 원본 데이터를 로드합니다.
- 요약 데이터와 Raw 데이터를 공통 분석 형식으로 전처리하고 병합합니다.
- TPS, 응답 시간, 오류율, 표준편차, P95/P99 지표를 분석해 그래프를 생성합니다.
- 팀별 분석 결과를 교차 검증하고 P95 응답 시간 기반 임계점을 예측합니다.
- 분석 결과를 바탕으로 1,000명 Spike Traffic 검증용 JMeter 초안을 참조합니다.

## 사전 준비

- Python 3.11 이상을 권장합니다.
- 명령어는 저장소 루트 디렉터리에서 실행합니다.
- Part 2는 제공된 성능 테스트 결과 데이터를 분석하는 영역이며, pytest 기반 API 자동화 실행 대상이 아닙니다.

## 의존성 설치

의존성 설치는 저장소 루트에서 생성한 가상환경을 활성화한 상태를 기준으로 안내합니다.
가상환경을 생성하고 `part2_load_analysis/requirements.txt`를 설치합니다.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r part2_load_analysis/requirements.txt
```

macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r part2_load_analysis/requirements.txt
```

## 빠른 실행

전체 분석 흐름을 한 번에 실행하려면 OS별 실행 스크립트를 사용합니다.

Windows PowerShell:

```powershell
.\part2_load_analysis\run_part2.ps1
```

macOS:

```bash
chmod +x part2_load_analysis/run_part2.sh
./part2_load_analysis/run_part2.sh
```

실행 스크립트는 Part 2 전용 의존성을 설치한 뒤 데이터 병합, TPS 분석, 응답 시간 분석, 안정성 분석, 교차 검증 및 P95 임계점 분석을 순서대로 실행합니다.

## 단계별 실행

개별 분석 단계를 확인하거나 특정 산출물만 다시 생성해야 할 때는 아래 모듈을 저장소 루트에서 실행합니다.

### 1. 데이터 병합: `main.py`

`part2_load_analysis/main.py`는 데이터 전처리 파이프라인의 진입점입니다.

- `data/team2_results/`의 CSV 요약 데이터와 XML Raw 데이터를 로드합니다.
- `data/team3_results/`의 CSV 요약 데이터와 XLSX Raw 데이터를 로드합니다.
- 팀별 API label, Error Rate, 표준편차 등 분석 컬럼을 공통 형식으로 정리합니다.
- 요약 데이터와 Raw 데이터를 병합해 `output/merged_summary.csv`, `output/merged_raw.csv`를 생성합니다.

```powershell
python -m part2_load_analysis.main
```

### 2. TPS 분석: `scripts/run_tps.py`

`part2_load_analysis/scripts/run_tps.py`는 TPS 분석 그래프 생성 진입점입니다.

- `analysis/analyze_tps.py`의 TPS 그래프 생성 함수를 실행합니다.
- API별 요약 데이터와 TOTAL 행을 포함한 데이터를 사용합니다.
- 사용자 수 증가에 따른 TPS 추이, 선형성, 효율성 그래프를 `output/`에 생성합니다.

```powershell
python -m part2_load_analysis.scripts.run_tps
```

### 3. 응답 시간 분석: `scripts/run_latency.py`

`part2_load_analysis/scripts/run_latency.py`는 응답 시간 분석 그래프 생성 진입점입니다.

- `analysis/analyze_latency.py`의 응답 시간 그래프 생성 함수를 실행합니다.
- API별 평균 응답 시간, 전체 평균 응답 시간, 최대 응답 시간, 병목 후보 그래프를 `output/`에 생성합니다.
- 전체 평균 응답 시간 분석에는 TOTAL 행을 포함한 데이터를 사용합니다.

```powershell
python -m part2_load_analysis.scripts.run_latency
```

### 4. 안정성 분석: `scripts/run_stability.py`

`part2_load_analysis/scripts/run_stability.py`는 오류율, 표준편차, P95/P99 분석 그래프 생성 진입점입니다.

- `analysis/analyze_stability.py`의 안정성 그래프 생성 함수를 실행합니다.
- 표준편차와 오류율 분석에는 요약 데이터를 사용합니다.
- P95/P99 분석에는 개별 요청 단위 응답 시간 데이터가 필요하므로 XML/XLSX Raw 데이터를 전처리한 `merged_raw` 데이터를 사용합니다.

```powershell
python -m part2_load_analysis.scripts.run_stability
```

### 5. 교차 검증 및 임계점 예측: `scripts/run_cross_validation.py`

`part2_load_analysis/scripts/run_cross_validation.py`는 팀 간 교차 검증과 P95 기반 임계점 예측 그래프 생성 진입점입니다.

- `analysis/cross_validation.py`의 교차 검증 및 임계점 예측 함수를 실행합니다.
- 팀별 성능 추세를 비교해 결과 일관성을 확인합니다.
- P95 응답 시간 기반으로 Warning/Fail 기준 초과 가능 구간을 예측합니다.

```powershell
python -m part2_load_analysis.scripts.run_cross_validation
```

## 데이터 전처리

Part 2는 QA 2팀과 QA 3팀의 부하 테스트 결과를 공통 분석 형식으로 정리합니다.

| 입력 | 처리 내용 | 주요 산출물 |
|---|---|---|
| `part2_load_analysis/data/team2_results/` | CSV 요약 데이터와 XML Raw 데이터를 로드하고 API label, Error Rate, 팀 구분 컬럼을 정리합니다. | `merged_summary.csv`, `merged_raw.csv` |
| `part2_load_analysis/data/team3_results/` | CSV 요약 데이터와 XLSX Raw 데이터를 로드하고 팀2 데이터와 비교 가능한 label과 수치 컬럼으로 정규화합니다. | `merged_summary.csv`, `merged_raw.csv` |

전처리 대상 부하 구간은 10명, 30명, 50명, 70명, 100명입니다.

관련 파일 역할은 다음과 같습니다.

| 파일 | 역할 |
|---|---|
| `part2_load_analysis/src/paths.py` | 입력 데이터, 출력 디렉터리 경로를 관리합니다. |
| `part2_load_analysis/src/load_data.py` | 팀별 CSV, XML, XLSX 원본 데이터를 로드합니다. |
| `part2_load_analysis/src/preprocess.py` | label 통일, Error Rate 숫자 변환, 팀 구분 컬럼 추가, 요약/Raw 데이터 병합을 수행합니다. |
| `part2_load_analysis/main.py` | 전처리 파이프라인을 실행하고 병합 데이터를 `output/`에 저장합니다. |

## 산출물

분석 산출물은 `part2_load_analysis/output/`에 생성됩니다.

| 산출물 | 생성 목적 |
|---|---|
| `merged_summary.csv` | 팀별 요약 데이터를 통합한 분석 기준 데이터 |
| `merged_raw.csv` | XML/XLSX Raw 요청 데이터를 통합한 상세 분석 기준 데이터 |
| `tps_trend.png` | 사용자 수 증가에 따른 TPS 변화 확인 |
| `tps_linearity.png` | 사용자 수 증가에 따른 TPS 선형성 확인 |
| `tps_efficiency.png` | 사용자 수 대비 처리 효율 변화 확인 |
| `latency_overall.png` | 부하 구간별 전체 평균 응답 시간 확인 |
| `latency_by_api.png` | API별 평균 응답 시간 차이 확인 |
| `latency_max.png` | API별 최대 응답 시간과 지연 구간 확인 |
| `bottleneck.png` | 주요 병목 후보 API 확인 |
| `error_rate.png` | 부하 구간별 오류율 확인 |
| `stddev.png` | 응답 시간 변동성과 안정성 확인 |
| `p95_p99.png` | P95/P99 응답 시간 분포 확인 |
| `cross_validation.png` | 팀별 측정 결과의 추세 일관성 확인 |
| `threshold_p95.png` | P95 기준 Warning/Fail 임계점 예측 |

## 1,000명 Spike Traffic JMeter 시나리오

분석 결과를 바탕으로 1,000명 규모의 Spike Traffic 검증을 위한 JMeter 초안을 `part2_load_analysis/jmeter_draft/`에 정리했습니다.

상세 설계 배경, 단계별 부하 모델, 인증 헤더 처리 방식, 개선 방향은 성능 테스트 분석 보고서를 참고합니다.

| 파일 | 설명 |
|---|---|
| `part2_load_analysis/jmeter_draft/spike_test_1000users.jmx` | 1,000명 Spike Traffic 검증용 JMeter 초안 |
| `part2_load_analysis/jmeter_draft/auth_tokens.csv` | 동적 인증 헤더 적용을 위한 토큰 CSV |

## 주요 파일 구조

| 경로 | 설명 |
|---|---|
| `part2_load_analysis/README.md` | Part 2 부하 테스트 결과 분석 실행 가이드 |
| `part2_load_analysis/requirements.txt` | Part 2 분석 실행에 필요한 Python 의존성 목록 |
| `part2_load_analysis/main.py` | 원본 데이터 통합 및 병합 데이터 생성 진입점 |
| `part2_load_analysis/run_part2.ps1` | Windows PowerShell용 Part 2 전체 실행 스크립트 |
| `part2_load_analysis/run_part2.sh` | macOS용 Part 2 전체 실행 스크립트 |
| `part2_load_analysis/data/` | 팀별 부하 테스트 결과 원본 데이터 |
| `part2_load_analysis/src/` | 데이터 로드, 경로 관리, 전처리 로직 |
| `part2_load_analysis/analysis/` | TPS, 응답 시간, 안정성, 교차 검증 분석 로직 |
| `part2_load_analysis/scripts/` | 분석 단계별 실행 진입점 |
| `part2_load_analysis/output/` | 병합 데이터와 분석 그래프 산출물 생성 위치 |
| `part2_load_analysis/reports/` | 부하 테스트 분석 보고서 |
| `part2_load_analysis/jmeter_draft/` | 1,000명 Spike Traffic JMeter 초안 |

## 참고

- `part2_load_analysis` 내부 모듈은 패키지 import를 사용하므로 저장소 루트에서 `python -m ...` 형식으로 실행하는 것을 권장합니다.
- `part2_load_analysis` 폴더 안으로 이동해 `python main.py`로 실행하는 방식은 권장하지 않습니다.
- `part2_load_analysis/output/`은 분석 스크립트로 다시 생성할 수 있는 산출물 위치입니다.
