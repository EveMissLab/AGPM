param(
    [Parameter(Mandatory=$true)][string]$RepoRoot,
    [switch]$Quick
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
$required = @(
    'src\eml_t2a\agpm\m1_checker.py',
    'src\eml_t2a\agpm\moser_w15_checker.py',
    'scripts\verify_agpm_moser_w15.py',
    'evidence\AGPM_MOSER_W14_REFERENCE_REPLAY.json',
    'evidence\AGPM_MOSER_W15_REFERENCE_REPLAY.json',
    'src\eml_t2a\agpm\moser_w16_core.py',
    'src\eml_t2a\agpm\moser_w16_checker.py',
    'src\eml_t2a\agpm\moser_w16_prover.py',
    'scripts\w16_parent_gate.py'
)
foreach ($rel in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $repo $rel) -PathType Leaf)) {
        throw "W16 prerequisite missing: $rel"
    }
}
$oldPythonPath = $env:PYTHONPATH
$oldNoBytecode = $env:PYTHONDONTWRITEBYTECODE
Push-Location $repo
try {
    $env:PYTHONPATH = Join-Path $repo 'src'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    & python -B scripts/validate_moser_w16_source.py
    if ($LASTEXITCODE -ne 0) { throw 'W16 canonical-source validation failed' }
    # PowerShell 5.1: preserve Python literals via OUTER double quotes and INNER single quotes.
    & python -B -c "from eml_t2a.agpm.m1_checker import verify_certificate; from eml_t2a.agpm.moser_w16_checker import verify; from eml_t2a.agpm.moser_w16_prover import issue; print('W16_AGPM_M1_IMPORTS: PASS')"
    if ($LASTEXITCODE -ne 0) { throw 'W16 AGPM-M1 imports failed' }
    & python -B scripts/w16_parent_gate.py
    if ($LASTEXITCODE -ne 0) { throw 'W16 pinned W15 parent mathematical replay failed' }
    # W16 integration tests read the on-disk reference: generate BEFORE tests.
    & python -B scripts/run_agpm_moser_w16.py
    if ($LASTEXITCODE -ne 0) { throw 'W16 receipt producer or checker failed' }
    if (-not $Quick) {
        foreach ($stage in @('w0','w1','w2','w3','w4','w5','w6','w7','w8',
                             'w9','w10','w11','w12','w13','w14','w15')) {
            & python -B -m unittest discover -s tests -p "test_moser_agpm_${stage}_*.py" -q
            if ($LASTEXITCODE -ne 0) { throw "W16 historical regression failed: $stage" }
        }
    }
    & python -B -m unittest discover -s tests -p 'test_moser_agpm_w16_*.py' -q
    if ($LASTEXITCODE -ne 0) { throw 'W16 new tests failed' }
    & python -B scripts/verify_agpm_moser_w16.py
    if ($LASTEXITCODE -ne 0) { throw 'W16 independent receipt replay failed' }
    Write-Output 'RESULT: PASS | AGPM-MOSER-W16 exact 1089-path CLOSED set-valued quantization model: 412 excluded + 677 constructive lifts; NO new Moser optimum/area proof'
}
finally {
    $env:PYTHONPATH = $oldPythonPath
    $env:PYTHONDONTWRITEBYTECODE = $oldNoBytecode
    Pop-Location
}
