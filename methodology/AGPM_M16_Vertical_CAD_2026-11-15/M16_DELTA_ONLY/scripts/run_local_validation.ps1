param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M16_DELTA_ONLY'
$prior = $env:PYTHONPATH
function Invoke-M16Python {
    param([string[]]$Argv)
    & $PythonExe @Argv
    $statusCode = $LASTEXITCODE
    if ($statusCode -ne 0) {
        throw ('M16_WINDOWS_FAILURE exit={0} args={1}' -f $statusCode, ($Argv -join ' '))
    }
}
try {
    if (-not (Test-Path $delta)) { throw 'M16_DELTA_NOT_FOUND' }
    $paths = @((Join-Path $delta 'src'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        $repo = [System.IO.Path]::GetFullPath($RepoRoot)
        $paths += @( (Join-Path $repo 'src'),
                     (Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15\M13_DELTA_ONLY\src'),
                     (Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15\M14_DELTA_ONLY\src'),
                     (Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15\M15_DELTA_ONLY\src') )
    }
    if (-not [string]::IsNullOrWhiteSpace($prior)) { $paths += $prior }
    $env:PYTHONPATH = $paths -join ([System.IO.Path]::PathSeparator)
    Write-Host '=== M16 Python environment ==='
    Invoke-M16Python -Argv @('--version')
    Write-Host '=== M16 unit, adversarial, deterministic, rational grid tests ==='
    Invoke-M16Python -Argv @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M16 independent bivariate CAD checker ==='
    Invoke-M16Python -Argv @((Join-Path $delta 'scripts\check_independent.py'))
    Write-Host '=== M16 deterministic receipts ==='
    Invoke-M16Python -Argv @((Join-Path $delta 'scripts\check_determinism.py'))
    Write-Host '=== M16 deterministic adversarial source stress ==='
    Invoke-M16Python -Argv @((Join-Path $delta 'scripts\stress_falsification.py'))
    Write-Host '=== M16 UTF-8 canonical release SHA256 ==='
    Invoke-M16Python -Argv @((Join-Path $root 'verify_release.py'))
    if (-not [string]::IsNullOrWhiteSpace($RepoRoot)) {
        Write-Host '=== Original M15 source SHA256 and Git ancestry ==='
        Invoke-M16Python -Argv @((Join-Path $delta 'scripts\verify_parent.py'),'--repo-root',$repo)
        Write-Host '=== Nine original M15 checker semantic equivalences ==='
        Invoke-M16Python -Argv @((Join-Path $delta 'scripts\check_m15_bridge.py'),'--repo-root',$repo)
    } elseif ($FullHistory) {
        throw 'M16_FullHistory_REQUIRES_RepoRoot'
    }
    if ($FullHistory) {
        $m15=Join-Path $repo 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15'
        $m14=Join-Path $repo 'AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15'
        $m13=Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15'
        Write-Host '=== Original M15 independent certificate and release (not broken M15 PS1) ==='
        Invoke-M16Python -Argv @((Join-Path $m15 'M15_DELTA_ONLY\scripts\check_independent.py'))
        Invoke-M16Python -Argv @((Join-Path $m15 'verify_release.py'))
        Write-Host '=== Original M15 tests ==='
        Invoke-M16Python -Argv @('-m','unittest','discover','-s',(Join-Path $m15 'M15_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M14 tests ==='
        Invoke-M16Python -Argv @('-m','unittest','discover','-s',(Join-Path $m14 'M14_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M13 tests ==='
        Invoke-M16Python -Argv @('-m','unittest','discover','-s',(Join-Path $m13 'M13_DELTA_ONLY\tests'),'-p','test_*.py','-q')
        Write-Host '=== Original M0-M12 tests ==='
        Invoke-M16Python -Argv @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
        Write-Host 'M16_WINDOWS_LOCAL: FULL_HISTORY_PASS | M15_PIN=PASS | RH=false | GENERAL_CAD=false | Lean=false'
    } else {
        Write-Host 'M16_WINDOWS_LOCAL: PRELOCAL_PASS | parent and full-history require -RepoRoot and -FullHistory'
    }
} finally {
    $env:PYTHONPATH = $prior
}
