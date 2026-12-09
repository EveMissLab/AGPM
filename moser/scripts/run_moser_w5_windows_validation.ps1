param([Parameter(Mandatory=$true)][string]$RepoRoot)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
foreach ($rel in @('src\eml_t2a\agpm\m1_checker.py',
                   'src\eml_t2a\agpm\m1_prover.py',
                   'src\eml_t2a\agpm\moser_w0_checker.py',
                   'src\eml_t2a\agpm\moser_w1_checker.py',
                   'src\eml_t2a\agpm\moser_w2_checker.py',
                   'src\eml_t2a\agpm\moser_w3_checker.py',
                   'src\eml_t2a\agpm\moser_w4_checker.py',
                   'src\eml_t2a\agpm\moser_w5_checker.py')) {
 if (-not(Test-Path -LiteralPath (Join-Path $repo $rel))) {throw "W5 precondition missing: $rel"}
}
Push-Location $repo
$old=$env:PYTHONPATH
try {
 $env:PYTHONPATH=(Join-Path $repo 'src')
 & python -B scripts/validate_moser_w5_source.py
 if ($LASTEXITCODE -ne 0) {throw 'W5 source validation FAILED'}
 & python -B -c "from eml_t2a.agpm.moser_w5_prover import issue; from eml_t2a.agpm.moser_w5_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W5_AGPM_M1_IMPORTS: PASS')"
 if ($LASTEXITCODE -ne 0) {throw 'W5 imports FAILED'}
 foreach ($idx in @('w0','w1','w2','w3','w4','w5')) {
  & python -B -m unittest discover -s tests -p "test_moser_agpm_${idx}_*.py" -v
  if ($LASTEXITCODE -ne 0) {throw "W5 regression FAILED: $idx"}
 }
 & python -B scripts/run_agpm_moser_w5.py
 if ($LASTEXITCODE -ne 0) {throw 'W5 receipt issuance/recheck FAILED'}
 & python -B scripts/verify_agpm_moser_w5.py
 if ($LASTEXITCODE -ne 0) {throw 'W5 independent replay FAILED'}
 Write-Output 'RESULT: PASS | AGPM-MOSER-W5 rational convex polygon, continuum Cayley-rotation intervals; noncompetitive cover, NO optimum Moser proof'
}
finally {$env:PYTHONPATH=$old;Pop-Location}
