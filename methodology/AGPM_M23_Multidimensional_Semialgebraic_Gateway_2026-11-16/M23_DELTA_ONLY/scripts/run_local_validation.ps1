param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M23_DELTA_ONLY'
$oldPythonPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M23_VALIDATION_FAILED: exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) { throw 'M23_DELTA_NOT_FOUND' }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $paths = @((Join-Path $delta 'src'))
    if (-not [string]::IsNullOrWhiteSpace($oldPythonPath)) { $paths += $oldPythonPath }
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== M23 interpreter ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M23 new test suite ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M23 independent source receipts ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M23 no-write exact deterministic replay ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M23 deterministic falsification-only stress ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== M23 official canonical UTF-8 mathematical source ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\validate_canonical_math.py'))
    Write-Host '=== M23 canonical SHA-256 and file inventory ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        Write-Host '=== M23 pinned M22 exact source and Git ancestry ==='
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } elseif ($FullHistory) {
        throw 'M23_FULL_HISTORY_REQUIRES_RepoRoot'
    }
    if ($FullHistory) {
        $original = Join-Path $repo 'AGPM_M22_Algebraic_Factor_Normalized_CAD_2026-11-16\M22_DELTA_ONLY\scripts\run_local_validation.ps1'
        if (-not (Test-Path $original)) { throw 'M22_ORIGINAL_FULL_HISTORY_SCRIPT_MISSING' }
        Write-Host '=== Execute original M22 -FullHistory (M0 through M22) in unmodified upstream ==='
        & powershell -NoProfile -ExecutionPolicy Bypass -File $original -RepoRoot $repo -FullHistory -PythonExe $PythonExe
        if ($LASTEXITCODE -ne 0) {
            throw "M23_PARENT_HISTORY_FAILED: exit ${LASTEXITCODE}"
        }
        Write-Host 'M23_WINDOWS_LOCAL: FULL_HISTORY_PASS | M22_ANCESTRY_PINNED | 261_NEW_PLUS_2594_HISTORY | RH=false | GENERAL_CAD=false | LEAN=false'
    } else {
        Write-Host 'M23_PRELOCAL: PASS | M22 old tests only with -RepoRoot -FullHistory | RH=false | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPythonPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
