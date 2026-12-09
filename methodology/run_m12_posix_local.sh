#!/bin/sh
set -eu
cd "$(dirname "$0")"
python scripts/verify_agpm_m12_delta_manifest.py
python -m unittest discover -s tests -p 'test_agpm_m*.py' -q
python scripts/run_agpm_m12.py
python scripts/verify_agpm_m12_bundle.py
python scripts/verify_agpm_m12_delta_manifest.py
echo 'ALL M0-M12 OFFLINE REGRESSIONS AND M12 COST AUDITS PASSED. No GitHub Actions used.'
