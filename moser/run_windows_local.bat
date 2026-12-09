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
echo === AGPM M0 through M7 offline full unit regression ===
%PY% -m unittest discover -s tests -p test_agpm_m*.py -v
if errorlevel 1 goto FAIL
%PY% scripts\run_agpm_m0.py
if errorlevel 1 goto FAIL
for %%M in (m1 m2 m3 m4 m5 m6 m7) do (
  echo === AGPM %%M offline replay ===
  %PY% scripts\run_agpm_%%M.py
  if errorlevel 1 goto FAIL
  echo === AGPM %%M independent checker ===
  %PY% scripts\verify_agpm_%%M_bundle.py
  if errorlevel 1 goto FAIL
)
echo.
echo ALL M0/M1/M2/M3/M4/M5/M6/M7 OFFLINE CHECKS PASSED. No GitHub Actions used.
exit /b 0
:FAIL
echo.
echo AGPM OFFLINE CHECK FAILED. Keep the output for review.
exit /b 1
