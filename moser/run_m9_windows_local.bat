@echo off
setlocal
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
where py >nul 2>nul
if %errorlevel%==0 (
  set "PY=py -3"
) else (
  set "PY=python"
)
echo === AGPM-M9 incremental file integrity ===
%PY% scripts\verify_agpm_m9_delta_manifest.py
if errorlevel 1 goto FAIL
echo === AGPM-M0 through M9 full unit regression ===
%PY% -m unittest discover -s tests -p "test_agpm_m*.py" -q
if errorlevel 1 goto FAIL
echo === AGPM-M9 producer replay only ===
%PY% scripts\run_agpm_m9.py
if errorlevel 1 goto FAIL
echo === AGPM-M9 independently checked receipts ===
%PY% scripts\verify_agpm_m9_bundle.py
if errorlevel 1 goto FAIL
echo === AGPM-M9 replay byte-stability check ===
%PY% scripts\verify_agpm_m9_delta_manifest.py
if errorlevel 1 goto FAIL
echo ALL M0-M9 OFFLINE UNIT TESTS AND M9 RECEIPTS PASSED. No GitHub Actions used.
exit /b 0
:FAIL
echo AGPM M9 offline integration FAILED; preserve logs and do not merge to main.
exit /b 1
