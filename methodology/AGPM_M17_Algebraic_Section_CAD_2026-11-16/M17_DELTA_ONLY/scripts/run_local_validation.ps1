param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M17_DELTA_ONLY'
$oldPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M17_VALIDATION_FAILED: Python exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) {throw 'M17_DELTA_NOT_FOUND'}
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $paths = @((Join-Path $delta 'src'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        $paths += @(
            (Join-Path $repo 'src'),
            (Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15\M13_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15\M14_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15\M15_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M16_Vertical_CAD_2026-11-15\M16_DELTA_ONLY\src')
        )
    }
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) {$paths += $oldPath}
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== AGPM M17 Python version ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M17 458 exact and adversarial tests ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M17 independent algebraic root / vertical cell checker ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M17 deterministic receipts ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M17 M15-M16 source SHA and ancestry ==='
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } else {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    Write-Host '=== M17 canonical UTF-8 + SHA256 ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if ($FullHistory) {
        if ([string]::IsNullOrWhiteSpace($RepoRoot)) {throw 'M17_FULL_HISTORY_REQUIRES_RepoRoot'}
        $m16 = Join-Path $repo 'AGPM_M16_Vertical_CAD_2026-11-15'
        $m15 = Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'
        $m14 = Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'
        $m13 = Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15'
        Write-Host '=== Re-run M16 original checker and release ==='
        RunCheck -CallArgs @((Join-Path $m16 'M16_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m16 'verify_release.py'))
        Write-Host '=== Re-run M15 original checker and release (not its old broken PS1) ==='
        RunCheck -CallArgs @((Join-Path $m15 'M15_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m15 'verify_release.py'))
        Write-Host '=== Original M16 (69) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m16 'M16_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M15 (218) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m15 'M15_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M14 (205) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m14 'M14_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M13 (49) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m13 'M13_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M0-M12 (680) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
        Write-Host 'M17_WINDOWS_LOCAL: ALL_FULL_HISTORY_PASS | M16_ANCESTOR_PINNED | M15_M16_SOURCES_PINNED | RH=false | GENERAL_CAD=false'
    } else {
        Write-Host 'M17_LOCAL: PRELOCAL_PASS | Full M0-M16 historical tests require -RepoRoot and -FullHistory | RH=false | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
