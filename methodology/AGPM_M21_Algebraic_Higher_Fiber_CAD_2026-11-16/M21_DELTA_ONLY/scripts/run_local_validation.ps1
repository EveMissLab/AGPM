param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M21_DELTA_ONLY'
$oldPath = $env:PYTHONPATH
$oldNoBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M21_VALIDATION_FAILED: Python exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) {throw 'M21_DELTA_NOT_FOUND'}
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
            (Join-Path $repo 'AGPM_M18_Quadratic_Fiber_CAD_2026-11-16\M18_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M19_Degenerate_CAD_2026-11-16\M19_DELTA_ONLY\src'),
            (Join-Path $repo 'AGPM_M20_HigherFiber_Subresultant_CAD_2026-11-16\M20_DELTA_ONLY\src')
        )
    }
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) {$paths += $oldPath}
    $env:PYTHONPATH = $paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== M21 Windows Python version ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M21 exact Sturm over quadratic fields and adversarial unit tests ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M21 frozen independent certificate checker ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M21 deterministic source and receipt replay ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M21 falsification-only stress replay ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== M21 M20 verified original source and history ancestry ==='
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } else {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    Write-Host '=== M21 UTF-8 canonical mathematics and exact SHA256 ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if ($FullHistory) {
        if ([string]::IsNullOrWhiteSpace($RepoRoot)) {throw 'M21_FULL_HISTORY_REQUIRES_RepoRoot'}
        $m20=Join-Path $repo 'AGPM_M20_HigherFiber_Subresultant_CAD_2026-11-16'
        $m19=Join-Path $repo 'AGPM_M19_Degenerate_CAD_2026-11-16'
        $m18=Join-Path $repo 'AGPM_M18_Quadratic_Fiber_CAD_2026-11-16'
        $m17=Join-Path $repo 'AGPM_M17_Algebraic_Section_CAD_2026-11-16'
        $m16=Join-Path $repo 'AGPM_M16_Vertical_CAD_2026-11-15'
        $m15=Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'
        $m14=Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'
        $m13=Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15'
        Write-Host '=== Original M20 independent checker, determinism and release ==='
        RunCheck -CallArgs @((Join-Path $m20 'M20_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m20 'M20_DELTA_ONLY\scripts\check_determinism.py'))
        RunCheck -CallArgs @((Join-Path $m20 'verify_release.py'))
        Write-Host '=== Original M19 independent checker, determinism and release ==='
        RunCheck -CallArgs @((Join-Path $m19 'M19_DELTA_ONLY\scripts\check_independent.py'))
        RunCheck -CallArgs @((Join-Path $m19 'M19_DELTA_ONLY\scripts\check_determinism.py'))
        RunCheck -CallArgs @((Join-Path $m19 'verify_release.py'))
        Write-Host '=== Original M18/M17/M16/M15 independent checkers and releases ==='
        foreach($p in @($m18,$m17,$m16,$m15)) {
            $v = if ($p -eq $m18) {'M18_DELTA_ONLY'} elseif ($p -eq $m17) {'M17_DELTA_ONLY'} elseif ($p -eq $m16) {'M16_DELTA_ONLY'} else {'M15_DELTA_ONLY'}
            RunCheck -CallArgs @((Join-Path $p "$v\scripts\check_independent.py"))
            RunCheck -CallArgs @((Join-Path $p 'verify_release.py'))
        }
        Write-Host '=== Original M20 (179) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m20 'M20_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M19 (171) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m19 'M19_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M18 (187) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m18 'M18_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M17 (458) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m17 'M17_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M16 (69) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m16 'M16_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M15 (218) unit tests; not its known broken PS1 ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m15 'M15_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M14 (205) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m14 'M14_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M13 (49) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $m13 'M13_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M0-M12 (680) unit tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
        Write-Host 'M21_WINDOWS_LOCAL: FULL_HISTORY_PASS | M20_SOURCE_SHA=PINNED | GENERAL_CAD=false | LEAN=false | RH=false'
    } else {
        Write-Host 'M21_LOCAL: PRELOCAL_PASS | Full M0-M20 history requires -RepoRoot and -FullHistory | RH=false | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldNoBytecode
}
