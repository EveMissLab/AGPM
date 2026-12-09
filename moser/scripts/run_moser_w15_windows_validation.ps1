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
  'src\eml_t2a\agpm\moser_w14_checker.py',
  'src\eml_t2a\agpm\moser_w14_prover.py',
  'scripts\verify_agpm_moser_w14.py',
  'evidence\AGPM_MOSER_W14_REFERENCE_REPLAY.json',
  'src\eml_t2a\agpm\moser_w15_core.py',
  'src\eml_t2a\agpm\moser_w15_checker.py',
  'src\eml_t2a\agpm\moser_w15_prover.py'
)
foreach($rel in $required) {
  if (-not (Test-Path -LiteralPath (Join-Path $repo $rel))) { throw "W15 prerequisite missing: $rel" }
}
$oldPythonPath=$env:PYTHONPATH
$oldNoBytecode=$env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
  $env:PYTHONPATH = Join-Path $repo 'src'
  $env:PYTHONDONTWRITEBYTECODE='1'
  & python -B scripts/validate_moser_w15_source.py
  if ($LASTEXITCODE -ne 0) { throw 'W15 UTF-8 mathematical source validation failed' }
  # PowerShell 5.1: external double quotes / inner single quotes to preserve Python string literals.
  & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w15_checker import verify; from eml_t2a.agpm.moser_w15_prover import issue; print('W15_AGPM_M1_IMPORTS: PASS')"
  if ($LASTEXITCODE -ne 0) { throw 'W15 AGPM-M1 imports failed' }
  & python -B scripts/verify_agpm_moser_w14.py
  if ($LASTEXITCODE -ne 0) { throw 'W15 pinned W14 replay failed' }
  & python -B scripts/w15_parent_gate.py
  if ($LASTEXITCODE -ne 0) { throw 'W15 original W14 parent gate failed' }
  # W15 integration tests consume the on-disk reference receipt: generate it first.
  & python -B scripts/run_agpm_moser_w15.py
  if ($LASTEXITCODE -ne 0) { throw 'W15 receipt producer/independent checker failed' }
  if (-not $Quick) {
    foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9','w10','w11','w12','w13','w14')) {
      & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -q
      if ($LASTEXITCODE -ne 0) { throw "W15 history regression failed: $w" }
    }
  }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w15_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W15 new tests failed' }
  & python -B scripts/verify_agpm_moser_w15.py
  if ($LASTEXITCODE -ne 0) { throw 'W15 independent reference replay failed' }
  Write-Output 'RESULT: PASS | AGPM-MOSER-W15 364 W14 + 48 joint dual exclusions, 677 verified SE2 finite-net paths; NOT Moser optimum proof'
}
finally {
  $env:PYTHONPATH=$oldPythonPath
  $env:PYTHONDONTWRITEBYTECODE=$oldNoBytecode
  Pop-Location
}
