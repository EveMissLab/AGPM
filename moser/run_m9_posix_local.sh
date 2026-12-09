#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PY="${PYTHON:-python3}"
"$PY" scripts/verify_agpm_m9_delta_manifest.py
"$PY" -m unittest discover -s tests -p 'test_agpm_m*.py' -q
"$PY" scripts/run_agpm_m9.py
"$PY" scripts/verify_agpm_m9_bundle.py
"$PY" scripts/verify_agpm_m9_delta_manifest.py
echo 'ALL M0-M9 OFFLINE UNIT TESTS AND M9 RECEIPTS PASSED. No GitHub Actions used.'
