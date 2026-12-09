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
  'src\eml_t2a\agpm\moser_w9_checker.py',
  'src\eml_t2a\agpm\moser_w10_prover.py',
  'src\eml_t2a\agpm\moser_w10_checker.py',
  'evidence\AGPM_MOSER_W9_REFERENCE_REPLAY.json'
)){
  if(-not(Test-Path -LiteralPath (Join-Path $repo $rel))){throw "W10 prerequisite missing: $rel"}
}
Push-Location $repo
$prior=$env:PYTHONPATH
try {
  $env:PYTHONPATH=(Join-Path $repo 'src')
  & python -B scripts/validate_moser_w10_source.py
  if($LASTEXITCODE -ne 0){throw 'W10 canonical UTF-8 source failed'}
  & python -B -c "from eml_t2a.agpm.moser_w10_core import dictionary; from eml_t2a.agpm.moser_w10_prover import issue; from eml_t2a.agpm.moser_w10_checker import verify; from eml_t2a.agpm.m1_checker import verify_certificate; print('W10_AGPM_M1_IMPORTS: PASS')"
  if($LASTEXITCODE -ne 0){throw 'W10 W9/AGPM-M1 import gate failed'}
  & python -B scripts/verify_agpm_moser_w9.py
  if($LASTEXITCODE -ne 0){throw 'W10 independently verified W9 source failed'}
  if(-not $Quick){
    foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9')){
      & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -v
      if($LASTEXITCODE -ne 0){throw "W10 predecessor regression failed: $w"}
    }
  }
  & python -B -m unittest discover -s tests -p 'test_moser_agpm_w10_*.py' -v
  if($LASTEXITCODE -ne 0){throw 'W10 75 new tests failed'}
  & python -B scripts/run_agpm_moser_w10.py
  if($LASTEXITCODE -ne 0){throw 'W10 receipt generation failed'}
  & python -B scripts/verify_agpm_moser_w10.py
  if($LASTEXITCODE -ne 0){throw 'W10 independent receipt replay failed'}
  Write-Output 'RESULT: PASS | AGPM-MOSER-W10 complete SE2 32-subcell refinement, exact 57/65536 support descent; NO optimal Moser proof'
}
finally { $env:PYTHONPATH=$prior; Pop-Location }
