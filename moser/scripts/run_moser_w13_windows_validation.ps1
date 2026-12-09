param(
  [Parameter(Mandatory=$true)][string]$RepoRoot,
  [switch]$Quick
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$required = @(
  'src\eml_t2a\agpm\m1_checker.py',
  'src\eml_t2a\agpm\moser_w12_checker.py',
  'src\eml_t2a\agpm\moser_w12_prover.py',
  'src\eml_t2a\agpm\moser_w12_core.py',
  'scripts\verify_agpm_moser_w12.py',
  'evidence\AGPM_MOSER_W12_REFERENCE_REPLAY.json',
  'src\eml_t2a\agpm\moser_w13_core.py',
  'src\eml_t2a\agpm\moser_w13_prover.py',
  'src\eml_t2a\agpm\moser_w13_checker.py'
)
foreach($rel in $required) {
  if (-not (Test-Path -LiteralPath (Join-Path $repo $rel))) { throw "W13 prerequisite missing: $rel" }
}
$oldPyPath=$env:PYTHONPATH
$oldNoBytecode=$env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
  $env:PYTHONPATH=(Join-Path $repo 'src')
  $env:PYTHONDONTWRITEBYTECODE='1'
  & python -B scripts/validate_moser_w13_source.py
  if ($LASTEXITCODE -ne 0) { throw 'W13 UTF-8 canonical source failed' }
  & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w13_checker import verify; from eml_t2a.agpm.moser_w13_prover import issue; print('W13_AGPM_M1_IMPORTS: PASS')"
  if ($LASTEXITCODE -ne 0) { throw 'W13 import consistency failed' }
  & python -B scripts/verify_agpm_moser_w12.py
  if ($LASTEXITCODE -ne 0) { throw 'W13 pinned W12 predecessor replay failed' }
  & python -B scripts/w13_parent_gate.py
  if ($LASTEXITCODE -ne 0) { throw 'W13 W12 full parent gate failed' }
  & python -B scripts/run_agpm_moser_w13.py
  if ($LASTEXITCODE -ne 0) { throw 'W13 producer/independent checker failed' }
  if (-not $Quick) {
    foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9','w10','w11','w12')) {
      & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -q
      if ($LASTEXITCODE -ne 0) { throw "W13 historical Moser regression failed: $w" }
    }
  }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w13_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W13 new tests failed' }
  & python -B scripts/verify_agpm_moser_w13.py
  if ($LASTEXITCODE -ne 0) { throw 'W13 saved independent replay failed' }
  Write-Output 'RESULT: PASS | AGPM-MOSER-W13 65-cell one-knot piecewise SE2 finite net; NO Moser optimum proof'
}
finally {
  $env:PYTHONPATH=$oldPyPath
  $env:PYTHONDONTWRITEBYTECODE=$oldNoBytecode
  Pop-Location
}
