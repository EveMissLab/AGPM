param(
  [Parameter(Mandatory=$true)][string]$RepoRoot,
  [switch]$Quick
)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
foreach($rel in @(
  'src\eml_t2a\agpm\m1_checker.py',
  'src\eml_t2a\agpm\m1_prover.py',
  'src\eml_t2a\agpm\moser_w3_checker.py',
  'src\eml_t2a\agpm\moser_w5_checker.py',
  'src\eml_t2a\agpm\moser_w8_checker.py',
  'src\eml_t2a\agpm\moser_w9_prover.py',
  'src\eml_t2a\agpm\moser_w9_checker.py',
  'evidence\AGPM_MOSER_W8_REFERENCE_REPLAY.json'
)){
  if(-not(Test-Path -LiteralPath (Join-Path $repo $rel))){throw "W9 prerequisite missing: $rel"}
}
Push-Location $repo
$old=$env:PYTHONPATH
try {
  $env:PYTHONPATH=(Join-Path $repo 'src')
  & python -B scripts/validate_moser_w9_source.py
  if($LASTEXITCODE -ne 0){throw 'W9 canonical UTF-8 source check failed'}
  & python -B -c "from eml_t2a.agpm.moser_w9_prover import issue; from eml_t2a.agpm.moser_w9_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W9_AGPM_M1_IMPORTS: PASS')"
  if($LASTEXITCODE -ne 0){throw 'W9 AGPM-M1 import check failed'}
  if(-not $Quick){
    foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8')){
      & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -v
      if($LASTEXITCODE -ne 0){throw "W9 full predecessor regression failed: $w"}
    }
  }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w9_*.py' -v
  if($LASTEXITCODE -ne 0){throw 'W9 current tests failed'}
  & python -B scripts/run_agpm_moser_w9.py
  if($LASTEXITCODE -ne 0){throw 'W9 certificate production/recheck failed'}
  & python -B scripts/verify_agpm_moser_w9.py
  if($LASTEXITCODE -ne 0){throw 'W9 saved receipt independent replay failed'}
  Write-Output 'RESULT: PASS | AGPM-MOSER-W9 exact joint facet/normal/pathwise-translation finite catalog; NO optimal Moser proof'
}
finally { $env:PYTHONPATH=$old; Pop-Location }
