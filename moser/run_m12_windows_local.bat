@echo off
setlocal
cd /d "%~dp0"
echo === AGPM M12 additive SHA256 integrity ===
python scripts\verify_agpm_m12_delta_manifest.py || exit /b 1
echo === AGPM M0 through M12 full offline unit regression ===
python -m unittest discover -s tests -p "test_agpm_m*.py" -q || exit /b 1
echo === AGPM M12 deterministic cost receipts producer ===
python scripts\run_agpm_m12.py || exit /b 1
echo === AGPM M12 independent verifier ===
python scripts\verify_agpm_m12_bundle.py || exit /b 1
echo === AGPM M12 deterministic byte stability ===
python scripts\verify_agpm_m12_delta_manifest.py || exit /b 1
echo ALL M0-M12 OFFLINE REGRESSIONS AND M12 COST AUDITS PASSED. No GitHub Actions used.
exit /b 0
