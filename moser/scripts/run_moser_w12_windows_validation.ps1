param(
  [Parameter(Mandatory=$true)][string]$RepoRoot,
  [switch]$Quick,
  [string]$M15Src = ''
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
foreach($rel in @(
  'src\eml_t2a\agpm\m1_checker.py',
  'src\eml_t2a\agpm\moser_w11_checker.py',
  'src\eml_t2a\agpm\moser_w11_prover.py',
  'src\eml_t2a\agpm\moser_w12_checker.py',
  'src\eml_t2a\agpm\moser_w12_prover.py',
  'evidence\AGPM_MOSER_W11_REFERENCE_REPLAY.json'
)) {
  if (-not (Test-Path -LiteralPath (Join-Path $repo $rel))) { throw "W12 prerequisite missing: $rel" }
}
Push-Location $repo
$oldPythonPath=$env:PYTHONPATH
try {
  $env:PYTHONPATH=(Join-Path $repo 'src')
  & python -B scripts/validate_moser_w12_source.py
  if ($LASTEXITCODE -ne 0) { throw 'W12 canonical source validation failed' }
  & python -B -c "from eml_t2a.agpm.moser_w12_checker import verify; from eml_t2a.agpm.moser_w12_prover import issue; from eml_t2a.agpm.m1_checker import verify_certificate; print('W12_AGPM_M1_IMPORTS: PASS')"
  if ($LASTEXITCODE -ne 0) { throw 'W12 AGPM-M1 import gate failed' }
  & python -B scripts/verify_agpm_moser_w11.py
  if ($LASTEXITCODE -ne 0) { throw 'W12 strict W11 parent independent replay failed' }
  if (-not $Quick) {
    foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9','w10','w11')) {
      & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -q
      if ($LASTEXITCODE -ne 0) { throw "W12 predecessor regression failed: $w" }
    }
  }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w12_*.py' -v
  if ($LASTEXITCODE -ne 0) { throw 'W12 new tests failed' }
  & python -B scripts/run_agpm_moser_w12.py
  if ($LASTEXITCODE -ne 0) { throw 'W12 receipt generation/parent gate failed' }
  & python -B scripts/verify_agpm_moser_w12.py
  if ($LASTEXITCODE -ne 0) { throw 'W12 saved independent replay rejected' }
  if ($M15Src -ne '') {
    & python -B scripts/check_moser_w12_m15_optional.py --m15-src $M15Src
    if ($LASTEXITCODE -ne 0) { throw 'W12 optional native M15 cross-check failed' }
  }
  Write-Output 'RESULT: PASS | AGPM-MOSER-W12 real-parameter affine translations and cubic Bernstein proof; NOT optimal Moser proof'
}
finally {
  $env:PYTHONPATH=$oldPythonPath
  Pop-Location
}
