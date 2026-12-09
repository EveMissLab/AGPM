@echo off
setlocal
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
python scripts\verify_agpm_m11_delta_manifest.py || exit /b 1
python -m unittest discover -s tests -p "test_agpm_m*.py" -q || exit /b 1
python scripts\run_agpm_m11.py || exit /b 1
python scripts\verify_agpm_m11_bundle.py || exit /b 1
python scripts\verify_agpm_m11_delta_manifest.py || exit /b 1
echo ALL M0-M11 OFFLINE REGRESSIONS AND M11 RECEIPTS PASSED. No GitHub Actions used.
exit /b 0
