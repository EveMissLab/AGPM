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
echo === AGPM M10 delta integrity ===
%PY% scripts\verify_agpm_m10_delta_manifest.py
if errorlevel 1 goto FAIL
echo === AGPM M0 through M10 offline regression ===
%PY% -m unittest discover -s tests -p "test_agpm_m*.py" -q
if errorlevel 1 goto FAIL
echo === AGPM M10 producer: deterministic replay ===
%PY% scripts\run_agpm_m10.py
if errorlevel 1 goto FAIL
echo === AGPM M10 independent checker ===
%PY% scripts\verify_agpm_m10_bundle.py
if errorlevel 1 goto FAIL
echo === AGPM M10 replay byte-stability ===
%PY% scripts\verify_agpm_m10_delta_manifest.py
if errorlevel 1 goto FAIL
echo ALL M0-M10 OFFLINE REGRESSIONS AND M10 RECEIPTS PASSED. No GitHub Actions used.
exit /b 0
:FAIL
echo AGPM M10 offline check FAILED. Do not merge to main.
exit /b 1
