#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PY=${PYTHON:-python3}
echo '=== AGPM-M8 local integration all unit tests ==='
"$PY" -m unittest discover -s tests -p 'test_agpm_m*.py' -v
"$PY" scripts/run_agpm_m8.py
"$PY" scripts/verify_agpm_m8_bundle.py
echo 'AGPM M8 incremental local replay PASSED. Older evidence untouched. No GitHub Actions.'
