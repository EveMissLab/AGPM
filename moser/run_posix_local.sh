#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PY=${PYTHON:-python3}
echo '=== AGPM M0 through M7 offline full unit regression ==='
"$PY" -m unittest discover -s tests -p 'test_agpm_m*.py' -v
for phase in m0 m1 m2 m3 m4 m5 m6 m7; do
  echo "=== AGPM $phase deterministic replay ==="
  "$PY" "scripts/run_agpm_${phase}.py"
  if [ "$phase" != 'm0' ]; then
    echo "=== AGPM $phase independent receipt checking ==="
    "$PY" "scripts/verify_agpm_${phase}_bundle.py"
  fi
done
echo 'ALL M0/M1/M2/M3/M4/M5/M6/M7 OFFLINE CHECKS PASSED. No GitHub Actions used.'
