param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference='Stop'
$root=[System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta=Join-Path $root 'M22_DELTA_ONLY'
$oldPath=$env:PYTHONPATH
$oldBytecode=$env:PYTHONDONTWRITEBYTECODE
function RunCheck {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {
        throw "M22_VALIDATION_FAILED: exit ${LASTEXITCODE}: $($CallArgs -join ' ')"
    }
}
try {
    if (-not (Test-Path $delta)) {throw 'M22_DELTA_NOT_FOUND'}
    $env:PYTHONDONTWRITEBYTECODE='1'
    $paths=@((Join-Path $delta 'src'),(Join-Path $delta 'vendor'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo=[System.IO.Path]::GetFullPath($RepoRoot)
        $paths+=Join-Path $repo 'src'
        foreach($idx in 13..21) {
            $folder= switch ($idx) {
                13 {'AGPM_M13_Geometric_Proof_Gateway_2026-11-15'}
                14 {'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'}
                15 {'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'}
                16 {'AGPM_M16_Vertical_CAD_2026-11-15'}
                17 {'AGPM_M17_Algebraic_Section_CAD_2026-11-16'}
                18 {'AGPM_M18_Quadratic_Fiber_CAD_2026-11-16'}
                19 {'AGPM_M19_Degenerate_CAD_2026-11-16'}
                20 {'AGPM_M20_HigherFiber_Subresultant_CAD_2026-11-16'}
                21 {'AGPM_M21_Algebraic_Higher_Fiber_CAD_2026-11-16'}
            }
            $paths+=Join-Path $repo "$folder\M${idx}_DELTA_ONLY\src"
        }
    }
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) {$paths+=$oldPath}
    $env:PYTHONPATH=$paths -join [System.IO.Path]::PathSeparator
    Write-Host '=== M22 Python version ==='
    RunCheck -CallArgs @('--version')
    Write-Host '=== M22 new tests ==='
    RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M22 independent verifier ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M22 M21 truthful compatibility and four recovery cases ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_m21_bridge.py'))
    Write-Host '=== M22 deterministic byte replay ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M22 bounded falsification-only stress ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\check_stress.py'))
    Write-Host '=== M22 patched M21 SHA and Git ancestry ==='
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
    } else {
        RunCheck -CallArgs @((Join-Path $delta 'scripts\verify_parent.py'))
    }
    Write-Host '=== M22 canonical UTF-8 Markdown mathematical source ==='
    RunCheck -CallArgs @((Join-Path $delta 'scripts\validate_canonical_math.py'))
    Write-Host '=== M22 SHA-256 and canonical UTF-8 ==='
    RunCheck -CallArgs @((Join-Path $root 'verify_release.py'))
    if ($FullHistory) {
        if ([string]::IsNullOrWhiteSpace($RepoRoot)) {throw 'FULL_HISTORY_REQUIRES_RepoRoot'}
        $names=@{
            13='AGPM_M13_Geometric_Proof_Gateway_2026-11-15'
            14='AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'
            15='AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'
            16='AGPM_M16_Vertical_CAD_2026-11-15'
            17='AGPM_M17_Algebraic_Section_CAD_2026-11-16'
            18='AGPM_M18_Quadratic_Fiber_CAD_2026-11-16'
            19='AGPM_M19_Degenerate_CAD_2026-11-16'
            20='AGPM_M20_HigherFiber_Subresultant_CAD_2026-11-16'
            21='AGPM_M21_Algebraic_Higher_Fiber_CAD_2026-11-16'
        }
        for($i=21; $i -ge 15; $i--) {
            $up=Join-Path $repo $names[$i]
            Write-Host "=== M$i original checker and release ==="
            RunCheck -CallArgs @((Join-Path $up "M${i}_DELTA_ONLY\scripts\check_independent.py"))
            RunCheck -CallArgs @((Join-Path $up 'verify_release.py'))
            if ($i -ge 19) {
                Write-Host "=== M$i original determinism ==="
                RunCheck -CallArgs @((Join-Path $up "M${i}_DELTA_ONLY\scripts\check_determinism.py"))
            }
        }
        for($i=21; $i -ge 13; $i--) {
            $up=Join-Path $repo $names[$i]
            Write-Host "=== M$i original unit tests ==="
            RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $up "M${i}_DELTA_ONLY\tests"),'-p','test_*.py','-q')
        }
        Write-Host '=== M0 through M12 original tests ==='
        RunCheck -CallArgs @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
        Write-Host 'M22_WINDOWS_LOCAL: FULL_HISTORY_PASS | M21_PATCHED_PARENT_PINNED | RH=false | GENERAL_CAD=false | Lean=false'
    } else {
        Write-Host 'M22_PRELOCAL: ALL_CHECKS_PASS | Full history requires -FullHistory -RepoRoot | RH=false | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH=$oldPath
    $env:PYTHONDONTWRITEBYTECODE=$oldBytecode
}
