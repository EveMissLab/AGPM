param(
    [Parameter(Mandatory=$true)][string]$RepoRoot,
    [switch]$Quick
)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path -LiteralPath $RepoRoot).Path
$required=@('src\eml_t2a\agpm\m1_checker.py',
            'src\eml_t2a\agpm\moser_w15_checker.py',
            'src\eml_t2a\agpm\moser_w16_checker.py',
            'src\eml_t2a\agpm\moser_w17_checker.py',
            'src\eml_t2a\agpm\moser_w18_checker.py',
            'evidence\AGPM_MOSER_W15_REFERENCE_REPLAY.json',
            'evidence\AGPM_MOSER_W16_REFERENCE_REPLAY.json',
            'evidence\AGPM_MOSER_W17_REFERENCE_REPLAY.json',
            'scripts\w17_parent_gate.py',
            'scripts\w18_parent_gate.py')
foreach($rel in $required){
    if(-not(Test-Path -LiteralPath (Join-Path $repo $rel) -PathType Leaf)){
        throw "W18 prerequisite absent: $rel"
    }
}
$oldPy=$env:PYTHONPATH
$oldNoByte=$env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
    $env:PYTHONPATH=Join-Path $repo 'src'
    $env:PYTHONDONTWRITEBYTECODE='1'
    & python -B scripts/validate_moser_w18_source.py
    if($LASTEXITCODE -ne 0){throw 'W18 original UTF8 source validation failed'}
    # Windows PS 5.1 requires outer DOUBLE quoted python -c and inner SINGLE quotes.
    & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w18_checker import verify; print('W18_AGPM_M1_IMPORTS: PASS')"
    if($LASTEXITCODE -ne 0){throw 'AGPM M1/W18 import failed'}
    # Run the ENTIRE original parent gate before producing new W18 receipts.
    & python -B scripts/w18_parent_gate.py
    if($LASTEXITCODE -ne 0){throw 'W18 original parent/selected angle gate failed'}
    & python -B scripts/run_agpm_moser_w18.py --repo-root $repo
    if($LASTEXITCODE -ne 0){throw 'W18 receipt producer failed'}
    if(-not $Quick){
        foreach($stage in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9',
                            'w10','w11','w12','w13','w14','w15','w16','w17')){
            & python -B -m unittest discover -s tests -p "test_moser_agpm_${stage}_*.py" -q
            if($LASTEXITCODE -ne 0){throw "W18 full regression failed: $stage"}
        }
    }
    & python -B -m unittest discover -s tests -p 'test_moser_agpm_w18_*.py' -q
    if($LASTEXITCODE -ne 0){throw 'W18 new tests failed'}
    & python -B scripts/verify_agpm_moser_w18.py --repo-root $repo
    if($LASTEXITCODE -ne 0){throw 'W18 independent replay failed'}
    Write-Output 'RESULT: PASS | W18 exact four-selected-cell rotated quantization support; 677-path conditional Moser cover, NO optimum proof'
}
finally {
    $env:PYTHONPATH=$oldPy
    $env:PYTHONDONTWRITEBYTECODE=$oldNoByte
    Pop-Location
}
