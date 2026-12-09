param(
    [string]$RepoRoot = '',
    [switch]$FullHistory,
    [switch]$PythonOnly,
    [string]$PythonExe = 'python'
)
$ErrorActionPreference = 'Stop'
$root = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$delta = Join-Path $root 'M28_DELTA_ONLY'
$oldPath = $env:PYTHONPATH
$oldBytecode = $env:PYTHONDONTWRITEBYTECODE
function RunPython {
    param([string[]]$CallArgs)
    & $PythonExe @CallArgs
    if ($LASTEXITCODE -ne 0) {throw "M28_PYTHON_FAIL exit ${LASTEXITCODE}: $($CallArgs -join ' ')"}
}
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $items = @((Join-Path $delta 'src'),(Join-Path $delta 'vendor'))
    if (-not [string]::IsNullOrWhiteSpace($oldPath)) {$items += $oldPath}
    $env:PYTHONPATH = $items -join [System.IO.Path]::PathSeparator
    RunPython -CallArgs @('--version')
    RunPython -CallArgs @('-m','unittest','discover','-s',(Join-Path $delta 'tests'),'-p','test_*.py','-q')
    foreach ($file in @('check_independent.py','check_determinism.py','check_falsification.py',
                        'check_dialect.py','validate_canonical_math.py','verify_parent.py')) {
        if ($file -eq 'verify_parent.py' -and -not [string]::IsNullOrWhiteSpace($RepoRoot)) {
            RunPython -CallArgs @((Join-Path $delta "scripts\$file"),'--repo-root',$RepoRoot)
        } elseif ($file -eq 'verify_parent.py' -and $FullHistory) {
            throw 'M28_FULL_HISTORY_REQUIRES_RepoRoot'
        } else {RunPython -CallArgs @((Join-Path $delta "scripts\$file"))}
    }
    RunPython -CallArgs @((Join-Path $root 'verify_release.py'))
    if ($FullHistory) {
        if ([string]::IsNullOrWhiteSpace($RepoRoot)) {throw 'M28_FULL_HISTORY_REQUIRES_RepoRoot'}
        $old = Join-Path $RepoRoot 'AGPM_M27_Incremental_Proof_Recertification_2026-11-18\M27_DELTA_ONLY\scripts\run_local_validation.ps1'
        if (-not (Test-Path $old)) {throw 'M27_PATCHED_HISTORY_SCRIPT_NOT_FOUND'}
        & powershell -NoProfile -ExecutionPolicy Bypass -File $old -RepoRoot $RepoRoot -FullHistory -PythonExe $PythonExe
        if ($LASTEXITCODE -ne 0) {throw "M28_M27_FULL_HISTORY_FAILED: exit ${LASTEXITCODE}"}
    }
    if (-not $PythonOnly) {
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $delta 'scripts\run_kernel.ps1')
        if ($LASTEXITCODE -ne 0) {throw "M28_LEAN_KERNEL_FAILED: exit ${LASTEXITCODE}"}
        Write-Host 'M28_WINDOWS_LOCAL: FORMAL_LOGIC_KERNEL_PASS | M27_PARENT_PINNED | M25_SOURCE_LEAVES=UNFORMALIZED | GENERAL_CAD=false'
    } else {
        Write-Host 'M28_WINDOWS_LOCAL: PYTHON_ONLY_PASS | LEAN_KERNEL=PENDING | GENERAL_CAD=false'
    }
} finally {
    $env:PYTHONPATH = $oldPath
    $env:PYTHONDONTWRITEBYTECODE = $oldBytecode
}
