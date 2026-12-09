param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M24_DELTA_ONLY'
$oldPythonPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunChecked {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M24_CHECK_FAILED: exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) { throw 'M24_DELTA_MISSING' }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $paths = @((Join-Path $delta 'src'),(Join-Path $delta 'vendor'))
    if (-not [string]::IsNullOrWhiteSpace($oldPythonPath)) { $paths += $oldPythonPath }
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== Python version ==='
    RunChecked -CallArgs @('--version')
    Write-Host '=== M24 new tests ==='
    RunChecked -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M24 independent cross-domain checker ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M24 deterministic graph replay ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M24 rehashed forged inference falsification ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== M24 exact UTF-8 canonical math source ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\validate_canonical_math.py'))
    Write-Host '=== M24 release SHA-256 inventory ==='
    RunChecked -CallArgs @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        Write-Host '=== M24 pinned M23 original Git ancestry and native checker bytes ==='
        RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } elseif ($FullHistory) {
        throw 'M24_FULL_HISTORY_REQUIRES_RepoRoot'
    } else {
        RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    if ($FullHistory) {
        $previous = Join-Path $repo 'AGPM_M23_Multidimensional_Semialgebraic_Gateway_2026-11-16\M23_DELTA_ONLY\scripts\run_local_validation.ps1'
        if (-not (Test-Path $previous)) { throw 'M23_PARENT_WINDOWS_FULL_HISTORY_MISSING' }
        Write-Host '=== Replay unchanged M23 -FullHistory: M0 through M23 ==='
        & powershell -NoProfile -ExecutionPolicy Bypass -File $previous -RepoRoot $repo -FullHistory -PythonExe $PythonExe
        if ($LASTEXITCODE -ne 0) {
            throw "M24_ORIGINAL_M23_FULL_HISTORY_FAILED: exit ${LASTEXITCODE}"
        }
        Write-Host 'M24_WINDOWS_LOCAL: FULL_HISTORY_PASS | 321_NEW_PLUS_2855_HISTORY | M23_ANCESTRY_PINNED | GENERAL_CAD=false | LEAN=false | RH=false'
    } else {
        Write-Host 'M24_PRELOCAL: PASS | M0-M23 only with -RepoRoot -FullHistory | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPythonPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
