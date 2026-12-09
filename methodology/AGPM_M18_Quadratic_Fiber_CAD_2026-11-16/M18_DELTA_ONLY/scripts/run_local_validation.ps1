param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M18_DELTA_ONLY'
$oldPath = $env:PYTHONPATH
$oldNoBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M18_VALIDATION_FAILED: Python exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) { throw 'M18_DELTA_ONLY_NOT_FOUND' }
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $paths = @((Join-Path $delta 'src'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        $paths += @(
            (Join-Path $repo 'src'),
            (Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15\M13_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15\M14_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15\M15_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M16_Vertical_CAD_2026-11-15\M16_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M17_Algebraic_Section_CAD_2026-11-16\M17_DELTA_ONLY\src')
        )
    }
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) { $paths += $oldPath }
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== M18 Python runtime ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M18 new exact / adversarial tests ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M18 source and receipt independent verifier ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M18 56 M17 source-to-M18 truth comparisons ==='
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\check_m17_bridge.py'),'--repo-root',$repo)
    } else {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\check_m17_bridge.py'))
    }
    Write-Host '=== M18 reproducibility ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M18 deterministic falsification stress ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_stress_receipt.py'))
    Write-Host '=== M18 frozen source and ancestor check ==='
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } else {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    Write-Host '=== M18 canonical source, UTF8 and SHA256 ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if ($FullHistory) {
        if ([string]::IsNullOrWhiteSpace($RepoRoot)) { throw 'M18_FULL_HISTORY_REQUIRES_RepoRoot' }
        $m17 = Join-Path $repo 'AGPM_M17_Algebraic_Section_CAD_2026-11-16'
        $m16 = Join-Path $repo 'AGPM_M16_Vertical_CAD_2026-11-15'
        $m15 = Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'
        $m14 = Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'
        $m13 = Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15'
        Write-Host '=== Run untouched M17, M16, M15 original checkers and release gates ==='
        RunCheck -CallArgs @((Join-Path $m17 'M17_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m17 'verify_release.py'))
        RunCheck -CallArgs @((Join-Path $m16 'M16_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m16 'verify_release.py'))
        RunCheck -CallArgs @((Join-Path $m15 'M15_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m15 'verify_release.py'))
        Write-Host '=== M17 original 458 tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m17 'M17_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== M16 original 69 tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m16 'M16_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== M15 original 218 tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m15 'M15_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== M14 original 205 tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m14 'M14_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== M13 original 49 tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m13 'M13_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== AGPM-M0-M12 original 680 tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
        Write-Host 'M18_WINDOWS_LOCAL: FULL_HISTORY_PASS | M17_SHA_ANCESTRY=PASS | RH=false | GENERAL_CAD=false | LEAN=false'
    } else {
        Write-Host 'M18_PRELOCAL: PASS | historical suite needs -RepoRoot and -FullHistory | RH=false | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldNoBytecode
}
