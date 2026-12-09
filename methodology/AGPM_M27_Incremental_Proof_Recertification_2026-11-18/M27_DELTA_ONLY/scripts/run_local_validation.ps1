param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M27_DELTA_ONLY'
$oldPythonPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunChecked {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M27_CHECK_FAILED: exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $paths = @((Join-Path $delta 'src'),(Join-Path $delta 'vendor'))
    if (-not [string]::IsNullOrWhiteSpace($oldPythonPath)) { $paths += $oldPythonPath }
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== AGPM-M27 Windows Python version ==='
    RunChecked -CallArgs @('--version')
    Write-Host '=== AGPM-M27 unit / semantic / adversarial tests ==='
    RunChecked -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== AGPM-M27 independent incremental / original M26 full-oracle comparison ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== AGPM-M27 temporary clean-root deterministic receipt replay ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== AGPM-M27 finite adversarial rehashing and DAG stress ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== AGPM-M27 UTF-8 canonical math source validation ==='
    RunChecked -CallArgs @((Join-Path $delta 'scripts\validate_canonical_math.py'))
    Write-Host '=== AGPM-M27 byte-level release verification ==='
    RunChecked -CallArgs @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        Write-Host '=== AGPM-M26 patched source pin & ancestor ==='
        RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } elseif ($FullHistory) {
        throw 'M27_FULL_HISTORY_REQUIRES_RepoRoot'
    } else {
        RunChecked -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    if ($FullHistory) {
        $previous = Join-Path $repo 'AGPM_M26_Obligation_Proof_Core_2026-11-18\M26_DELTA_ONLY\scripts\run_local_validation.ps1'
        if (-not (Test-Path $previous)) {throw 'M26_ORIGINAL_FULL_HISTORY_SCRIPT_NOT_FOUND'}
        Write-Host '=== AGPM-M26 original read-only -FullHistory (M0-M26) ==='
        & powershell -NoProfile -ExecutionPolicy Bypass -File $previous -RepoRoot $repo -FullHistory -PythonExe $PythonExe
        if ($LASTEXITCODE -ne 0) { throw "M27_M26_HISTORY_FAIL: exit ${LASTEXITCODE}" }
        Write-Host 'M27_WINDOWS_LOCAL: FULL_HISTORY_PASS | 363_NEW_PLUS_3813_HISTORY | M26_PARENT_PINNED | GENERAL_CAD=false | LEAN=false | RH=false'
    } else {
        Write-Host 'M27_PRELOCAL: PASS | M0-M26 only via -RepoRoot -FullHistory | GENERAL_CAD=false | LEAN=false | RH=false'
    }
} finally {
    $env:PYTHONPATH = $oldPythonPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
