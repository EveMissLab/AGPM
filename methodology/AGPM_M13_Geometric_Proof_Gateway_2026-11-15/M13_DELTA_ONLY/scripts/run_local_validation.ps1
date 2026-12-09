param(
  [string]$RepoRoot = '',
  [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$delta = Join-Path $root 'M13_DELTA_ONLY'
$env:PYTHONPATH = Join-Path $delta 'src'
function Run-Exact($arguments) {
  & $PythonExe @arguments
  if ($LASTEXITCODE -ne 0) { throw "M13 validation failed: $arguments ($LASTEXITCODE)" }
}
Write-Host '=== M13 independent exact-rational regression ==='
Run-Exact @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-v')
Write-Host '=== M13 original receipt independent checker ==='
Run-Exact @((Join-Path $delta 'scripts/check_independent.py'))
Write-Host '=== M13 release UTF-8 + SHA256 ==='
Run-Exact @((Join-Path $root 'verify_release.py'))
if ($RepoRoot -ne '') {
  Write-Host '=== M12 original source + ancestry pin check ==='
  Run-Exact @((Join-Path $delta 'scripts/verify_parent.py'),'--repo-root',$RepoRoot)
  Write-Host 'M13_WINDOWS_LOCAL: ALL_CHECKS_PASS | M12_PIN_REPLAYED | RH=false | GENERAL_THEOREM=false'
} else {
  Write-Host 'M13_PRELOCAL: ALL_CHECKS_PASS | M12_LOCAL_PIN_NOT_REPLAYED | RH=false'
}
