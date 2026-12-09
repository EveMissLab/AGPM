param([Parameter(Mandatory=$true)][string]$RepoRoot)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
foreach($rel in @('src\eml_t2a\agpm\m1_prover.py',
                   'src\eml_t2a\agpm\m1_checker.py',
                   'src\eml_t2a\agpm\moser_w0_core.py',
                   'src\eml_t2a\agpm\moser_w3_checker.py',
                   'src\eml_t2a\agpm\moser_w5_checker.py',
                   'src\eml_t2a\agpm\moser_w6_checker.py',
                   'src\eml_t2a\agpm\moser_w7_prover.py',
                   'src\eml_t2a\agpm\moser_w7_checker.py',
                   'evidence\AGPM_MOSER_W6_REFERENCE_REPLAY.json')){
  if(-not(Test-Path -LiteralPath (Join-Path $repo $rel))){throw "W7 prerequisite missing: $rel"}
}
Push-Location $repo
$old=$env:PYTHONPATH
try{
  $env:PYTHONPATH=(Join-Path $repo 'src')
  & python -B scripts/validate_moser_w7_source.py
  if($LASTEXITCODE -ne 0){throw 'W7 canonical source failed'}
  & python -B -c "from eml_t2a.agpm.moser_w7_prover import issue; from eml_t2a.agpm.moser_w7_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W7_AGPM_M1_IMPORTS: PASS')"
  if($LASTEXITCODE -ne 0){throw 'W7 AGPM M1 module imports failed'}
  foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7')){
    & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -v
    if($LASTEXITCODE -ne 0){throw "AGPM-Moser test regression failed: $w"}
  }
  & python -B scripts/run_agpm_moser_w7.py
  if($LASTEXITCODE -ne 0){throw 'W7 receipt generator/checker failed'}
  & python -B scripts/verify_agpm_moser_w7.py
  if($LASTEXITCODE -ne 0){throw 'W7 persisted receipt independent replay failed'}
  Write-Output 'RESULT: PASS | AGPM-MOSER-W7 eight independent support offsets; pinned finite-net only; NO optimal Moser proof'
}
finally{$env:PYTHONPATH=$old;Pop-Location}
