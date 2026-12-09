param(
  [Parameter(Mandatory=$true)][string]$RepoRoot,
  [switch]$Quick
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$required = @(
  'src\eml_t2a\agpm\m1_checker.py',
  'src\eml_t2a\agpm\moser_w10_checker.py',
  'src\eml_t2a\agpm\moser_w13_checker.py',
  'src\eml_t2a\agpm\moser_w13_prover.py',
  'src\eml_t2a\agpm\moser_w13_core.py',
  'scripts\verify_agpm_moser_w13.py',
  'evidence\AGPM_MOSER_W13_REFERENCE_REPLAY.json',
  'src\eml_t2a\agpm\moser_w14_core.py',
  'src\eml_t2a\agpm\moser_w14_checker.py',
  'src\eml_t2a\agpm\moser_w14_prover.py'
)
foreach($rel in $required) {
  if (-not (Test-Path -LiteralPath (Join-Path $repo $rel))) { throw "W14 prerequisite missing: $rel" }
}
$oldPythonPath=$env:PYTHONPATH
$oldNoBytecode=$env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
  $env:PYTHONPATH = Join-Path $repo 'src'
  $env:PYTHONDONTWRITEBYTECODE='1'
  & python -B scripts/validate_moser_w14_source.py
  if ($LASTEXITCODE -ne 0) { throw 'W14 UTF-8 canonical source validation failed' }
  & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w14_checker import verify; from eml_t2a.agpm.moser_w14_prover import issue; print('W14_AGPM_M1_IMPORTS: PASS')"
  if ($LASTEXITCODE -ne 0) { throw 'W14 AGPM M1 import failed' }
  & python -B scripts/verify_agpm_moser_w13.py
  if ($LASTEXITCODE -ne 0) { throw 'W14 pinned W13 replay failed' }
  & python -B scripts/w14_parent_gate.py
  if ($LASTEXITCODE -ne 0) { throw 'W14 W13 full parent proof gate failed' }
  # W14 integration tests intentionally consume the on-disk W14 receipt.
  & python -B scripts/run_agpm_moser_w14.py
  if ($LASTEXITCODE -ne 0) { throw 'W14 producer/independent checker failed' }
  if (-not $Quick) {
    foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9','w10','w11','w12','w13')) {
      & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -q
      if ($LASTEXITCODE -ne 0) { throw "W14 Moser historical regression failed: $w" }
    }
  }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w14_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W14 new tests failed' }
  & python -B scripts/verify_agpm_moser_w14.py
  if ($LASTEXITCODE -ne 0) { throw 'W14 saved independent replay failed' }
  Write-Output 'RESULT: PASS | AGPM-MOSER-W14 exact necessary liftability pruning: 364 excluded, 725 certified retained; NO optimal Moser proof'
}
finally {
  $env:PYTHONPATH=$oldPythonPath
  $env:PYTHONDONTWRITEBYTECODE=$oldNoBytecode
  Pop-Location
}
