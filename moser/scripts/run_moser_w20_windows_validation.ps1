param(
    [Parameter(Mandatory=$true)][string]$RepoRoot,
    [switch]$Quick
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$required = @(
    'src\eml_t2a\agpm\m1_checker.py',
    'src\eml_t2a\agpm\moser_w19_checker.py',
    'src\eml_t2a\agpm\moser_w20_checker.py',
    'evidence\AGPM_MOSER_W15_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W16_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W17_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W18_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W19_REFERENCE_REPLAY.json',
    'scripts\w19_parent_gate.py',
    'scripts\w20_parent_gate.py'
)
foreach ($rel in $required) {
    if(-not (Test-Path -LiteralPath (Join-Path $repo $rel) -PathType Leaf)) {
        throw "W20 prerequisite missing: $rel"
    }
}
$oldPy = $env:PYTHONPATH
$oldNoByte = $env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
    $env:PYTHONPATH = Join-Path $repo 'src'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    & python -B scripts/validate_moser_w20_source.py
    if($LASTEXITCODE -ne 0) {throw 'W20 canonical UTF8 math source validation failed'}
    # Windows PowerShell 5.1: inner single quotes, outer double quotes.
    & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w20_checker import verify; print('W20_AGPM_M1_IMPORTS: PASS')"
    if($LASTEXITCODE -ne 0) {throw 'W20 independent checker imports failed'}
    # Original W15-W19 source receipts, 677 path angle ledger and Git parent gate.
    & python -B scripts/w20_parent_gate.py
    if($LASTEXITCODE -ne 0) {throw 'W20 original parent source verification failed'}
    & python -B scripts/run_agpm_moser_w20.py --repo-root $repo
    if($LASTEXITCODE -ne 0) {throw 'W20 exact certificate producer/checker failed'}
    if(-not $Quick) {
        foreach ($stage in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9',
                             'w10','w11','w12','w13','w14','w15','w16','w17','w18','w19')) {
            & python -B -m unittest discover -s tests -p "test_moser_agpm_${stage}_*.py" -q
            if($LASTEXITCODE -ne 0) {throw "W20 historical regression failed: $stage"}
        }
    }
    & python -B -m unittest discover -s tests -p 'test_moser_agpm_w20_*.py' -q
    if($LASTEXITCODE -ne 0) {throw 'W20 new unit/adversarial tests failed'}
    & python -B scripts/verify_agpm_moser_w20.py --repo-root $repo
    if($LASTEXITCODE -ne 0) {throw 'W20 independent replay rejected'}
    Write-Output 'RESULT: PASS | W20 12 exact rare-cell SE2 placements + 665 inherited placements, W19 action executed; noncompetitive conditional cover, NOT Moser optimum'
}
finally {
    $env:PYTHONPATH=$oldPy
    $env:PYTHONDONTWRITEBYTECODE=$oldNoByte
    Pop-Location
}
