#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PY=${PYTHON:-python3}
"$PY" scripts/verify_agpm_m11_delta_manifest.py
"$PY" -m unittest discover -s tests -p 'test_agpm_m*.py' -q
"$PY" scripts/run_agpm_m11.py
"$PY" scripts/verify_agpm_m11_bundle.py
"$PY" scripts/verify_agpm_m11_delta_manifest.py
echo 'ALL M0-M11 OFFLINE REGRESSIONS AND M11 RECEIPTS PASSED. No GitHub Actions used.'
