param([Parameter(Mandatory=$true)][string]$RepoRoot)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
foreach ($rel in @('src\eml_t2a\agpm\m1_checker.py','src\eml_t2a\agpm\moser_w0_checker.py','src\eml_t2a\agpm\moser_w1_checker.py')) {
  if (-not (Test-Path -LiteralPath (Join-Path $repo $rel))) { throw "AGPM W0/W1 prerequisite missing: $rel" }
}
Push-Location $repo
$oldPythonPath = $env:PYTHONPATH
try {
  $env:PYTHONPATH = (Join-Path $repo 'src')
  & python -B scripts/validate_moser_w1_source.py
  if ($LASTEXITCODE -ne 0) { throw 'W1 canonical source validation failed' }
  & python -B -c "from eml_t2a.agpm.moser_w1_prover import issue; from eml_t2a.agpm.moser_w1_checker import verify; print('W1_AGPM_M1_IMPORTS: PASS')"
  if ($LASTEXITCODE -ne 0) { throw 'Upstream AGPM M1 imports failed (no skipped integration allowed)' }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w0_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W0 regression failed' }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w1_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W1 unit/integration failed' }
  & python -B scripts/run_agpm_moser_w1.py
  if ($LASTEXITCODE -ne 0) { throw 'W1 producer + checker failed' }
  & python -B scripts/verify_agpm_moser_w1.py
  if ($LASTEXITCODE -ne 0) { throw 'W1 independent receipt replay failed' }
  Write-Output 'RESULT: PASS | AGPM-MOSER-W1 continuous affine families only; NO universal Moser proof'
}
finally {
  $env:PYTHONPATH = $oldPythonPath
  Pop-Location
}
