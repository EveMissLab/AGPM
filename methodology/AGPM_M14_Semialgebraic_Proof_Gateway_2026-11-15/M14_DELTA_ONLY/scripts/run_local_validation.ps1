param(
  [string]$RepoRoot = '',
  [string]$PythonExe = 'python',
  [switch]$FullHistory
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$delta = Join-Path $root 'M14_DELTA_ONLY'
$env:PYTHONPATH = Join-Path $delta 'src'
function Run-Exact([string[]]$ArgsToRun) {
  & $PythonExe @ArgsToRun
  if ($LASTEXITCODE -ne 0) { throw "M14_FAIL: $($ArgsToRun -join ' ') returned $LASTEXITCODE" }
}
Write-Host '=== M14 runtime ==='
Run-Exact @('--version')
Write-Host '=== M14 unit and adversarial suite ==='
Run-Exact @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-v')
Write-Host '=== M14 independent certificate checker ==='
Run-Exact @((Join-Path $delta 'scripts/check_independent.py'))
Write-Host '=== M14 deterministic byte replay ==='
Run-Exact @((Join-Path $delta 'scripts/check_determinism.py'))
Write-Host '=== M14 release UTF8 and SHA256 ==='
Run-Exact @((Join-Path $root 'verify_release.py'))
if ($RepoRoot -ne '') {
  $repo = (Resolve-Path $RepoRoot).Path
  Write-Host '=== M13 original commit and strict byte pin ==='
  Run-Exact @((Join-Path $delta 'scripts/verify_parent.py'),'--repo-root',$repo)
  if ($FullHistory) {
    $m13 = Join-Path $repo 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15\M13_DELTA_ONLY'
    $env:PYTHONPATH = (Join-Path $delta 'src') + ';' + (Join-Path $m13 'src') + ';' + (Join-Path $repo 'src') + ';' + $repo
    Write-Host '=== M13 previous gateway regression ==='
    Run-Exact @('-m','unittest','discover','-s',(Join-Path $m13 'tests'),'-p','test_*.py','-q')
    Write-Host '=== M0-M12 full history ==='
    Run-Exact @('-m','unittest','discover','-s',(Join-Path $repo 'tests'),'-p','test_agpm_m*.py','-q')
    Write-Host 'M14_WINDOWS_LOCAL: ALL_CHECKS_PASS | M13_PIN_REPLAYED | M0_M12_HISTORY_RECHECKED | RH=false | COMPLETE_QE=false'
  } else {
    Write-Host 'M14_WINDOWS_LOCAL: ALL_CHECKS_PASS | M13_PIN_REPLAYED | FULL_HISTORY_OPTIONAL | RH=false | COMPLETE_QE=false'
  }
} else {
  if ($FullHistory) { throw '-FullHistory requires -RepoRoot with an isolated M13-descended AGPM worktree' }
  Write-Host 'M14_PRELOCAL: ALL_CHECKS_PASS | M13_REPO_PIN_NOT_REPLAYED | RH=false | COMPLETE_QE=false'
}
