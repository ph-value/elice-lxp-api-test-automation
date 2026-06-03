#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${PROJECT_ROOT}"

echo "[Part 2] pip을 최신 버전으로 업데이트합니다."
python -m pip install --upgrade pip

echo "[Part 2] Part 2 전용 의존성을 설치합니다."
python -m pip install -r "part2_load_analysis/requirements.txt"

echo "[Part 2] 부하 테스트 데이터를 통합하고 정제합니다."
python -m part2_load_analysis.main

echo "[Part 2] TPS 분석 스크립트를 실행합니다."
python -m part2_load_analysis.scripts.run_tps

echo "[Part 2] 응답 시간 분석 스크립트를 실행합니다."
python -m part2_load_analysis.scripts.run_latency

echo "[Part 2] 안정성 분석 스크립트를 실행합니다."
python -m part2_load_analysis.scripts.run_stability

echo "[Part 2] 교차 검증 및 P95 임계점 분석 스크립트를 실행합니다."
python -m part2_load_analysis.scripts.run_cross_validation

echo "[Part 2] 실행이 완료되었습니다. 산출물은 part2_load_analysis/output/에서 확인할 수 있습니다."
