param([Parameter(Mandatory=$true)][string]$RepoRoot)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
foreach ($rel in @('src\eml_t2a\agpm\m1_checker.py',
                   'src\eml_t2a\agpm\m1_prover.py',
                   'src\eml_t2a\agpm\moser_w0_checker.py',
                   'src\eml_t2a\agpm\moser_w1_checker.py',
                   'src\eml_t2a\agpm\moser_w2_checker.py',
                   'src\eml_t2a\agpm\moser_w3_checker.py',
                   'src\eml_t2a\agpm\moser_w4_checker.py')) {
 if (-not(Test-Path -LiteralPath (Join-Path $repo $rel))) { throw "W4 precondition missing: $rel" }
}
Push-Location $repo
$old=$env:PYTHONPATH
try {
 $env:PYTHONPATH=(Join-Path $repo 'src')
 & python -B scripts/validate_moser_w4_source.py
 if ($LASTEXITCODE -ne 0) {throw 'W4 source validation FAILED'}
 & python -B -c "from eml_t2a.agpm.moser_w4_prover import issue; from eml_t2a.agpm.moser_w4_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W4_AGPM_M1_IMPORTS: PASS')"
 if ($LASTEXITCODE -ne 0) {throw 'W4 imports FAILED'}
 foreach ($idx in @('w0','w1','w2','w3','w4')) {
  & python -B -m unittest discover -s tests -p "test_moser_agpm_${idx}_*.py" -v
  if ($LASTEXITCODE -ne 0) {throw "W4 regression FAILED: $idx"}
 }
 & python -B scripts/run_agpm_moser_w4.py
 if ($LASTEXITCODE -ne 0) {throw 'W4 issuance/recheck FAILED'}
 & python -B scripts/verify_agpm_moser_w4.py
 if ($LASTEXITCODE -ne 0) {throw 'W4 replay FAILED'}
 Write-Output 'RESULT: PASS | AGPM-MOSER-W4 exact finite-net pathwise rigid placements; noncompetitive cover, NOT optimal Moser proof'
}
finally {$env:PYTHONPATH=$old;Pop-Location}
