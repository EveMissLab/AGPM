param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M26_DELTA_ONLY'
$oldPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunChecked {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) { throw "M26_CHECK_FAILED: exit ${LASTEXITCODE}: $($CallArgs -join ' ')" }
}
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $paths = @((Join-Path $delta 'src'),(Join-Path $delta 'vendor'))
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) { $paths += $oldPath }
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== AGPM-M26 Python version ==='
    RunChecked -CallArgs @('--version')
    Write-Host '=== AGPM-M26 unit / adversarial / scope tests ==='
    RunChecked -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== AGPM-M26 independent full graph and standalone export ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== AGPM-M26 deterministic byte replay in a clean temp root ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== AGPM-M26 adversarial rehashed falsification ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== AGPM-M26 canonical math source check ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\validate_canonical_math.py'))
    Write-Host '=== AGPM-M26 byte-level release manifest ==='
    RunChecked -CallArgs @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        Write-Host '=== AGPM-M25 source pins and Git ancestor ==='
        RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } elseif ($FullHistory) {throw 'M26_FULL_HISTORY_REQUIRES_RepoRoot'}
    else { RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py')) }
    if ($FullHistory) {
        $previous = Join-Path $repo 'AGPM_M25_Conditional_Semantic_Proof_Graph_2026-11-18\M25_DELTA_ONLY\scripts\run_local_validation.ps1'
        if (-not (Test-Path $previous)) {throw 'ORIGINAL_M25_WINDOWS_FULL_HISTORY_SCRIPT_MISSING'}
        Write-Host '=== Replaying original M25 -FullHistory (M0-M25), read-only ==='
        & powershell -NoProfile -ExecutionPolicy Bypass -File $previous -RepoRoot $repo -FullHistory -PythonExe $PythonExe
        if ($LASTEXITCODE -ne 0) {throw "M26_M25_FULL_HISTORY_FAILED: exit ${LASTEXITCODE}"}
        Write-Host 'M26_WINDOWS_LOCAL: FULL_HISTORY_PASS | M26_NEW_PLUS_3487_HISTORY | M25_PARENT_PINNED | GENERAL_CAD=false | LEAN=false | RH=false'
    } else {
        Write-Host 'M26_PRELOCAL: PASS | historical M0-M25 only via -RepoRoot -FullHistory | GENERAL_CAD=false | LEAN=false'
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
