param([Parameter(Mandatory=$true)][string]$RepoRoot)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
foreach($rel in @('src\eml_t2a\agpm\m1_prover.py',
                   'src\eml_t2a\agpm\m1_checker.py',
                   'src\eml_t2a\agpm\moser_w0_checker.py',
                   'src\eml_t2a\agpm\moser_w3_checker.py',
                   'src\eml_t2a\agpm\moser_w5_checker.py',
                   'src\eml_t2a\agpm\moser_w5_prover.py',
                   'src\eml_t2a\agpm\moser_w6_checker.py')){
  if(-not(Test-Path -LiteralPath (Join-Path $repo $rel))){throw "W6 prerequisite missing: $rel"}
}
Push-Location $repo
$old=$env:PYTHONPATH
try{
  $env:PYTHONPATH=(Join-Path $repo 'src')
  & python -B scripts/validate_moser_w6_source.py
  if($LASTEXITCODE -ne 0){throw 'W6 source validation failed'}
  & python -B -c "from eml_t2a.agpm.moser_w6_prover import issue; from eml_t2a.agpm.moser_w6_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W6_AGPM_M1_IMPORTS: PASS')"
  if($LASTEXITCODE -ne 0){throw 'W6 imports failed'}
  foreach($w in @('w0','w1','w2','w3','w4','w5','w6')){
    & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -v
    if($LASTEXITCODE -ne 0){throw "AGPM-Moser regression failed: $w"}
  }
  & python -B scripts/run_agpm_moser_w6.py
  if($LASTEXITCODE -ne 0){throw 'W6 deterministic producer or W6 checker failed'}
  & python -B scripts/verify_agpm_moser_w6.py
  if($LASTEXITCODE -ne 0){throw 'W6 independent saved receipt failed'}
  Write-Output 'RESULT: PASS | AGPM-MOSER-W6 fixed-catalog exact area reduction; NOT optimal Moser proof'
}
finally{$env:PYTHONPATH=$old;Pop-Location}
