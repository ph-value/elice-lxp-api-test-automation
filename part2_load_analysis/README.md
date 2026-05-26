# part2_load_analysis 실행 가이드

`part2_load_analysis`의 부하 테스트 결과 데이터를 병합하고 TPS 분석 그래프를 생성하는 스크립트 실행 가이드 입니다.

## 사전 준비

- Python 3.11 이상을 권장합니다.
- 명령어는 저장소 루트 디렉터리에서 실행합니다.


## 의존성 설치

가상환경을 생성하고 `part2_load_analysis/requirements.txt`를 설치합니다.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r part2_load_analysis\requirements.txt
```

macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r part2_load_analysis/requirements.txt
```


## 데이터 병합 스크립트 실행

팀별 요약 데이터와 Raw 데이터를 병합해 `output` 폴더에 저장합니다.

```powershell
python -m part2_load_analysis.main
```

실행 결과 파일:

- `part2_load_analysis/output/merged_summary.csv`
- `part2_load_analysis/output/merged_raw.csv`

## TPS 분석 그래프 생성

TPS 추이, 선형성, 효율성 그래프를 생성합니다.

Windows PowerShell:

```powershell
python -m part2_load_analysis.scripts.run_tps
```

macOS:

```bash
python3 -m part2_load_analysis.scripts.run_tps
```

실행 결과 파일:

- `part2_load_analysis/output/tps_trend.png`
- `part2_load_analysis/output/tps_linearity.png`
- `part2_load_analysis/output/tps_efficiency.png`

## 참고

`part2_load_analysis` 내부 모듈은 패키지 import를 사용하므로, `part2_load_analysis` 폴더 안으로 이동해서 `python main.py`로 실행하기보다 저장소 루트에서 `python -m ...` 형식으로 실행하는 것을 권장합니다.
