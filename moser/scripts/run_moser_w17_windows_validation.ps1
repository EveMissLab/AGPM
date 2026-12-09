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
    'scripts\w16_parent_gate.py',
    'scripts\w17_parent_gate.py',
    'scripts\verify_agpm_moser_w16.py',
    'evidence\AGPM_MOSER_W15_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W16_REFERENCE_REPLAY.json'
)
foreach ($rel in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $repo $rel) -PathType Leaf)) {
        throw "W17 missing original prerequisite: $rel"
    }
}
$oldPythonPath=$env:PYTHONPATH
$oldNoBytecode=$env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
    $env:PYTHONPATH = Join-Path $repo 'src'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    & python -B scripts/validate_moser_w17_source.py
    if ($LASTEXITCODE -ne 0) { throw 'W17 UTF-8 source validation failed' }
    # PowerShell 5.1: outer double quotes, inner single quotes (W14 correction).
    & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w17_checker import verify; from eml_t2a.agpm.moser_w17_prover import produce; print('W17_AGPM_M1_IMPORTS: PASS')"
    if ($LASTEXITCODE -ne 0) { throw 'W17 AGPM M1 import gate failed' }
    # Original parent chain, BEFORE generating W17 receipt and before tests.
    & python -B scripts/w17_parent_gate.py
    if ($LASTEXITCODE -ne 0) { throw 'W17 W15/W16 original parent gate failed' }
    & python -B scripts/run_agpm_moser_w17.py --repo-root $repo
    if ($LASTEXITCODE -ne 0) { throw 'W17 receipt generation failed' }
    if (-not $Quick) {
        foreach ($stage in @('w0','w1','w2','w3','w4','w5','w6','w7','w8',
                             'w9','w10','w11','w12','w13','w14','w15','w16')) {
            & python -B -m unittest discover -s tests -p "test_moser_agpm_${stage}_*.py" -q
            if ($LASTEXITCODE -ne 0) { throw "W17 regression failed: $stage" }
        }
    }
    & python -B -m unittest discover -s tests -p 'test_moser_agpm_w17_*.py' -q
    if ($LASTEXITCODE -ne 0) { throw 'W17 tests failed' }
    & python -B scripts/verify_agpm_moser_w17.py --repo-root $repo
    if ($LASTEXITCODE -ne 0) { throw 'W17 independent receipt replay failed' }
    Write-Output 'RESULT: PASS | W17 conditional 677-path directional tube transfer, W15/W16 parents replayed; noncompetitive area only, NOT Moser optimum'
}
finally {
    $env:PYTHONPATH=$oldPythonPath
    $env:PYTHONDONTWRITEBYTECODE=$oldNoBytecode
    Pop-Location
}
