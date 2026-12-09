param(
    [Parameter(Mandatory=$true)][string]$RepoRoot
)
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path -LiteralPath $RepoRoot).Path
if (-not (Test-Path -LiteralPath (Join-Path $repo "src\eml_t2a\agpm\m1_checker.py"))) {
    throw "AGPM-M1 not present in RepoRoot"
}
Push-Location $repo
try {
    $env:PYTHONPATH = (Join-Path $repo "src")
    & python -B scripts/validate_moser_w0_source.py
    if ($LASTEXITCODE -ne 0) { throw "source validation failed" }
    & python -B -m unittest discover -s tests -p "test_moser_agpm_w0_*.py" -v
    if ($LASTEXITCODE -ne 0) { throw "W0 tests failed" }
    & python -B scripts/run_agpm_moser_w0.py
    if ($LASTEXITCODE -ne 0) { throw "AGPM-M1 receipt generation or checking failed" }
    & python -B scripts/verify_agpm_moser_w0.py
    if ($LASTEXITCODE -ne 0) { throw "independent replay failed" }
    Write-Output "RESULT: PASS | AGPM-MOSER-W0 local finite certificates (not a universal Moser proof)"
}
finally { Pop-Location }
