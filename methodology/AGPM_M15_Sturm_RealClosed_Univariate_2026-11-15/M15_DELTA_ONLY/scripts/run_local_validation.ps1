param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M15_DELTA_ONLY'
$originalPythonPath = $env:PYTHONPATH
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M15_VALIDATION_FAILED: Python exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) {throw 'M15_DELTA_NOT_FOUND'}
    $sep = [System.IO.Path]::PathSeparator
    $paths = @( (Join-Path $delta 'src') )
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        $paths += @( (Join-Path $repo 'src'),
                     (Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15\M13_DELTA_ONLY\src'),
                     (Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15\M14_DELTA_ONLY\src') )
    }
    if (-not [string]::IsNullOrWhiteSpace($originalPythonPath)) {$paths += $originalPythonPath}
    $env:PYTHONPATH = $paths -join $sep
    Write-Host '=== M15 Windows Python version ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M15 new exact + adversarial unit tests ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M15 independent Sturm and real algebraic roots ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M14 -> M15 independent semantic binding ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_m14_bridge.py'))
    Write-Host '=== M15 deterministic source and adapter replay ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M15 canonical UTF-8 + full release SHA256 ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        Write-Host '=== Verify exact M14 parent ancestry and SHA256 ==='
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } elseif ($FullHistory) {
        throw 'M15_FULL_HISTORY_REQUIRES_RepoRoot'
    }
    if ($FullHistory) {
        Write-Host '=== M14 original tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15\M14_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== M13 original tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15\M13_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== M0-M12 original tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
        Write-Host 'M15_WINDOWS_LOCAL: ALL_CHECKS_PASS | M14=PINNED | M13_M0_M12=REGRESSION_PASS | RH=false | GENERAL_QE=false'
    } else {
        Write-Host 'M15_LOCAL: PRELOCAL_PASS | M14 original regression not run unless -FullHistory | RH=false | GENERAL_QE=false'
    }
} finally {
    $env:PYTHONPATH = $originalPythonPath
}
