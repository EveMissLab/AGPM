param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M25_DELTA_ONLY'
$oldPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunChecked {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) { throw "M25_CHECK_FAILED: exit ${LASTEXITCODE}: $($CallArgs -join ' ')" }
}
try {
    if (-not (Test-Path $delta)) { throw 'M25_DELTA_MISSING' }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $p = @((Join-Path $delta 'src'),(Join-Path $delta 'vendor'))
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) { $p += $oldPath }
    $env:PYTHONPATH = $p -join [System.IO.Path]::PathSeparator
    Write-Host '=== M25 Python version ==='
    RunChecked -CallArgs @('--version')
    Write-Host '=== M25 311 unit, semantic and adversarial tests ==='
    RunChecked -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M25 independent typed-DAG checker ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M25 canonical-byte deterministic replay ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M25 rational-source stress and rehashed falsification ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== M25 canonical UTF8 math source ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\validate_canonical_math.py'))
    Write-Host '=== M25 release hashes ==='
    RunChecked -CallArgs @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        Write-Host '=== M25 byte-pinned M24/M15/M13 original files and Git ancestor ==='
        RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } elseif ($FullHistory) { throw 'M25_FULL_HISTORY_REQUIRES_RepoRoot' }
    else { RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py')) }
    if ($FullHistory) {
        $previous = Join-Path $repo 'AGPM_M24_CrossDomain_Proof_Graph_2026-11-18\M24_DELTA_ONLY\scripts\run_local_validation.ps1'
        if (-not (Test-Path $previous)) { throw 'M24_PARENT_WINDOWS_FULL_HISTORY_MISSING' }
        Write-Host '=== Read-only replay: original M24 -FullHistory (M0-M24) ==='
        & powershell -NoProfile -ExecutionPolicy Bypass -File $previous -RepoRoot $repo -FullHistory -PythonExe $PythonExe
        if ($LASTEXITCODE -ne 0) { throw "M25_ORIGINAL_M24_FULL_HISTORY_FAILED: exit ${LASTEXITCODE}" }
        Write-Host 'M25_WINDOWS_LOCAL: FULL_HISTORY_PASS | 311_NEW_PLUS_3176_HISTORY | M24_ANCESTRY_PINNED | GENERAL_CAD=false | LEAN=false | RH=false'
    } else {
        Write-Host 'M25_PRELOCAL: PASS | M0-M24 only with -RepoRoot -FullHistory | GENERAL_CAD=false | LEAN=false'
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
