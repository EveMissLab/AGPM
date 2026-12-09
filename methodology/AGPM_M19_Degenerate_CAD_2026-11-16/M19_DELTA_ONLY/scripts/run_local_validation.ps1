param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M19_DELTA_ONLY'
$oldPythonPath = $env:PYTHONPATH
$oldNoBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M19_VALIDATION_FAILED: Python exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) { throw 'M19_DELTA_ONLY_NOT_FOUND' }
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
            (Join-Path $repo 'AGPM_M17_Algebraic_Section_CAD_2026-11-16\M17_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M18_Quadratic_Fiber_CAD_2026-11-16\M18_DELTA_ONLY\src')
        )
    }
    if (-not [string]::IsNullOrWhiteSpace($oldPythonPath)) {$paths += $oldPythonPath}
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== M19 Windows Python interpreter ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M19 exact + adversarial tests ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M19 69 independent complete source certificates ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M18 unchanged independent checker and 3 UNKNOWN resolutions ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_m18_bridge.py'))
    Write-Host '=== M19 deterministic byte-level reproducibility ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M19 controlled falsification-only stress receipt ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== M19 parent SHA / historical ancestry ==='
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } else {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    Write-Host '=== M19 UTF-8 Markdown and SHA-256 release ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if ($FullHistory) {
        if ([string]::IsNullOrWhiteSpace($RepoRoot)) {throw 'M19_FULL_HISTORY_REQUIRES_RepoRoot'}
        $m18 = Join-Path $repo 'AGPM_M18_Quadratic_Fiber_CAD_2026-11-16'
        $m17 = Join-Path $repo 'AGPM_M17_Algebraic_Section_CAD_2026-11-16'
        $m16 = Join-Path $repo 'AGPM_M16_Vertical_CAD_2026-11-15'
        $m15 = Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'
        $m14 = Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'
        $m13 = Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15'
        Write-Host '=== Historical M18-M15 independent checkers and release gates ==='
        RunCheck -CallArgs @((Join-Path $m18 'M18_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m18 'verify_release.py'))
        RunCheck -CallArgs @((Join-Path $m17 'M17_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m17 'verify_release.py'))
        RunCheck -CallArgs @((Join-Path $m16 'M16_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m16 'verify_release.py'))
        RunCheck -CallArgs @((Join-Path $m15 'M15_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m15 'verify_release.py'))
        Write-Host '=== Original M18 (187) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m18 'M18_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M17 (458) tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m17 'M17_DELTA_ONLY\tests'),'-p','test_*.py','-q')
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
        Write-Host 'M19_WINDOWS_LOCAL: FULL_HISTORY_PASS | M18_ANCESTRY_PINNED | M18_41_SOURCES_RECHECKED | GENERAL_CAD=false | LEAN=false | RH=false'
    } else {
        Write-Host 'M19_MODEL_OR_LOCAL_PRECHECK: PASS | Full history requires -RepoRoot and -FullHistory | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPythonPath
    $env:PYTHONDONTWRITEBYTECODE = $oldNoBytecode
}
