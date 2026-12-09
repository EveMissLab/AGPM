param([string]$LeanRoot = '')
$ErrorActionPreference = 'Stop'
if ([string]::IsNullOrWhiteSpace($LeanRoot)) {
    $LeanRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\lean'))
}
if (-not (Get-Command lean -ErrorAction SilentlyContinue)) {throw 'M28_LEAN_MISSING: install elan and leanprover/lean4:v4.36.0'}
if (-not (Get-Command lake -ErrorAction SilentlyContinue)) {throw 'M28_LAKE_MISSING'}
$version = (& lean --version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $version -notmatch 'version\s+4\.36\.0') {throw "M28_LEAN_VERSION_MISMATCH: $version"}
Push-Location $LeanRoot
try {
    & lake build
    if ($LASTEXITCODE -ne 0) {throw "M28_LEAN_BUILD_FAILED: exit ${LASTEXITCODE}"}
    # Lean 4.36 `lake check` requires Linux `bwrap` namespaces; on Windows run native `leanchecker` directly.
    if ([System.Runtime.InteropServices.RuntimeInformation]::IsOSPlatform([System.Runtime.InteropServices.OSPlatform]::Windows)) {
        foreach ($mod in @('AGPMFormalM28', 'AGPMFormalM28.Basic', 'AGPMFormalM28.Certificates')) {
            & lake env leanchecker $mod
            if ($LASTEXITCODE -ne 0) {throw "M28_LEAN_KERNEL_CHECK_FAILED: $mod exit ${LASTEXITCODE}"}
        }
    } else {
        & lake check
        if ($LASTEXITCODE -ne 0) {throw "M28_LEAN_KERNEL_CHECK_FAILED: exit ${LASTEXITCODE}"}
    }
    Write-Host 'M28_LEAN_KERNEL: PASS | Lean=4.36.0 | mathlib=none | obligations=PURE_PROP_WITH_NATIVE_PREMISES | SOURCE_NUMERICS_UNFORMALIZED'
} finally {Pop-Location}
