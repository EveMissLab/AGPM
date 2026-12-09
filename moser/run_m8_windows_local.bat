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
echo === AGPM-M8 local integration: all unit tests ===
%PY% -m unittest discover -s tests -p test_agpm_m*.py -v
if errorlevel 1 goto FAIL
echo === AGPM-M8 only deterministic replay ===
%PY% scripts\run_agpm_m8.py
if errorlevel 1 goto FAIL
%PY% scripts\verify_agpm_m8_bundle.py
if errorlevel 1 goto FAIL
echo AGPM M8 incremental local replay PASSED. Older evidence untouched. No GitHub Actions.
exit /b 0
:FAIL
echo AGPM M8 integration FAILED; preserve logs and do not merge to main.
exit /b 1
