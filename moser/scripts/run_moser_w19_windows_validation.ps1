param(
    [Parameter(Mandatory=$true)][string]$RepoRoot,
    [switch]$Quick
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$required = @(
    'src\eml_t2a\agpm\m1_checker.py',
    'src\eml_t2a\agpm\moser_w15_checker.py',
    'src\eml_t2a\agpm\moser_w16_checker.py',
    'src\eml_t2a\agpm\moser_w17_checker.py',
    'src\eml_t2a\agpm\moser_w18_checker.py',
    'src\eml_t2a\agpm\moser_w19_checker.py',
    'evidence\AGPM_MOSER_W15_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W16_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W17_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W18_REFERENCE_REPLAY.json',
    'scripts\w18_parent_gate.py',
    'scripts\w19_parent_gate.py'
)
foreach ($rel in $required) {
    if(-not (Test-Path -LiteralPath (Join-Path $repo $rel) -PathType Leaf)) {
        throw "W19 prerequisite missing: $rel"
    }
}
$oldPy = $env:PYTHONPATH
$oldNoByte = $env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
    $env:PYTHONPATH = Join-Path $repo 'src'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    & python -B scripts/validate_moser_w19_source.py
    if($LASTEXITCODE -ne 0) {throw 'W19 UTF8 canonical source check failed'}
    # PS 5.1: keep outer double quotes and inner single quotes.
    & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w19_checker import verify; print('W19_AGPM_M1_IMPORTS: PASS')"
    if($LASTEXITCODE -ne 0) {throw 'W19 import failed'}
    # The parent gate is real (not simulated): checks W15 677 placement records,
    # W16 source, W17/W18 independent replays, and Git ancestor pin.
    & python -B scripts/w19_parent_gate.py
    if($LASTEXITCODE -ne 0) {throw 'W19 original W15-W18 parent gate failed'}
    & python -B scripts/run_agpm_moser_w19.py --repo-root $repo
    if($LASTEXITCODE -ne 0) {throw 'W19 receipt producer failed'}
    if(-not $Quick) {
        foreach ($stage in @('w0','w1','w2','w3','w4','w5','w6','w7','w8','w9',
                             'w10','w11','w12','w13','w14','w15','w16','w17','w18')) {
            & python -B -m unittest discover -s tests -p "test_moser_agpm_${stage}_*.py" -q
            if($LASTEXITCODE -ne 0) {throw "W19 full regression failed: $stage"}
        }
    }
    & python -B -m unittest discover -s tests -p 'test_moser_agpm_w19_*.py' -q
    if($LASTEXITCODE -ne 0) {throw 'W19 new tests failed'}
    & python -B scripts/verify_agpm_moser_w19.py --repo-root $repo
    if($LASTEXITCODE -ne 0) {throw 'W19 independent receipt replay failed'}
    Write-Output 'RESULT: PASS | W19 verified proof-bottleneck atlas / advisory schedule; NO new polygon or Moser optimum proof'
}
finally {
    $env:PYTHONPATH=$oldPy
    $env:PYTHONDONTWRITEBYTECODE=$oldNoByte
    Pop-Location
}
