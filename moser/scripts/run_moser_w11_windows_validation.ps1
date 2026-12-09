param(
  [Parameter(Mandatory=$true)][string]$RepoRoot,
  [switch]$Quick,
  [string]$M15Src = ''
)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
foreach($rel in @(
 'src\eml_t2a\agpm\m1_checker.py',
 'src\eml_t2a\agpm\moser_w10_checker.py',
 'src\eml_t2a\agpm\moser_w10_prover.py',
 'src\eml_t2a\agpm\moser_w11_checker.py',
 'src\eml_t2a\agpm\moser_w11_prover.py',
 'evidence\AGPM_MOSER_W10_REFERENCE_REPLAY.json'
)){
 if(-not(Test-Path -LiteralPath (Join-Path $repo $rel))){throw "W11 prerequisite missing: $rel"}
}
Push-Location $repo
$oldPath=$env:PYTHONPATH
try {
 $env:PYTHONPATH=(Join-Path $repo 'src')
 & python -B scripts/validate_moser_w11_source.py
 if($LASTEXITCODE -ne 0){throw 'W11 UTF-8 canonical source invalid'}
 & python -B -c "from eml_t2a.agpm.moser_w11_checker import verify; from eml_t2a.agpm.moser_w11_prover import issue; from eml_t2a.agpm.m1_checker import verify_certificate; print('W11_AGPM_M1_IMPORTS: PASS')"
 if($LASTEXITCODE -ne 0){throw 'W11 AGPM-M1 import gate failed'}
 & python -B scripts/verify_agpm_moser_w10.py
 if($LASTEXITCODE -ne 0){throw 'W11 strict W10 parent independent replay failed'}
 if(-not $Quick){
   foreach($w in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9','w10')){
     & python -B -m unittest discover -s tests -p "test_moser_agpm_${w}_*.py" -q
     if($LASTEXITCODE -ne 0){throw "W11 predecessor regression failed: $w"}
   }
 }
 & python -B -m unittest discover -s tests -p 'test_moser_agpm_w11_*.py' -v
 if($LASTEXITCODE -ne 0){throw 'W11 tests failed'}
 & python -B scripts/run_agpm_moser_w11.py
 if($LASTEXITCODE -ne 0){throw 'W11 receipt generation rejected'}
 & python -B scripts/verify_agpm_moser_w11.py
 if($LASTEXITCODE -ne 0){throw 'W11 independent saved replay rejected'}
 if($M15Src -ne ''){
   & python -B scripts/check_moser_w11_m15_optional.py --m15-src $M15Src
   if($LASTEXITCODE -ne 0){throw 'W11 optional native M15 independent checker failed'}
 }
 Write-Output 'RESULT: PASS | AGPM-MOSER-W11 exact full-Cayley quadratic SE2 61-cell finite net; NOT optimal Moser proof'
}
finally {
 $env:PYTHONPATH=$oldPath
 Pop-Location
}
