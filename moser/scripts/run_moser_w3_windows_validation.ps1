param([Parameter(Mandatory=$true)][string]$RepoRoot)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
foreach ($rel in @('src\eml_t2a\agpm\m1_checker.py',
                   'src\eml_t2a\agpm\m1_prover.py',
                   'src\eml_t2a\agpm\moser_w0_checker.py',
                   'src\eml_t2a\agpm\moser_w1_checker.py',
                   'src\eml_t2a\agpm\moser_w2_checker.py',
                   'src\eml_t2a\agpm\moser_w3_checker.py')) {
  if (-not (Test-Path -LiteralPath (Join-Path $repo $rel))) {
    throw "AGPM-Moser W3 dependency missing: $rel"
  }
}
Push-Location $repo
$old = $env:PYTHONPATH
try {
  $env:PYTHONPATH = (Join-Path $repo 'src')
  & python -B scripts/validate_moser_w3_source.py
  if ($LASTEXITCODE -ne 0) { throw 'W3 canonical source validation FAILED' }
  & python -B -c "from eml_t2a.agpm.moser_w3_prover import issue; from eml_t2a.agpm.moser_w3_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W3_AGPM_M1_IMPORTS: PASS')"
  if ($LASTEXITCODE -ne 0) { throw 'AGPM M1/W3 import FAILED' }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w0_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W0 regression FAILED' }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w1_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W1 regression FAILED' }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w2_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W2 regression FAILED' }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w3_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W3 core/integration FAILED' }
  & python -B scripts/run_agpm_moser_w3.py
  if ($LASTEXITCODE -ne 0) { throw 'W3 certificate producer+checker FAILED' }
  & python -B scripts/verify_agpm_moser_w3.py
  if ($LASTEXITCODE -ne 0) { throw 'W3 independent receipt replay FAILED' }
  Write-Output 'RESULT: PASS | AGPM-MOSER-W3 finite lattice dictionary audit; coarse noncompetitive cover only; NO Moser optimum proof'
}
finally {
  $env:PYTHONPATH = $old
  Pop-Location
}
