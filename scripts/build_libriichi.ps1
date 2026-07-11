Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "use_local_env.ps1")

$badProxyNames = @(
    "ALL_PROXY",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "GIT_HTTP_PROXY",
    "GIT_HTTPS_PROXY",
    "all_proxy",
    "http_proxy",
    "https_proxy",
    "git_http_proxy",
    "git_https_proxy"
)

foreach ($name in $badProxyNames) {
    Remove-Item "Env:\$name" -ErrorAction SilentlyContinue
}

$root = Split-Path -Parent $PSScriptRoot
$mortalRoot = Join-Path $root "engine\vendor\Mortal"
$targetDll = Join-Path $mortalRoot "target\release\riichi.dll"
$pythonModule = Join-Path $mortalRoot "mortal\libriichi.pyd"

if (-not (Test-Path (Join-Path $mortalRoot "Cargo.toml"))) {
    Write-Error "Mortal source is missing. Run scripts/fetch_open_source.ps1 first."
}

Push-Location $mortalRoot
try {
    cargo build -p libriichi --lib --release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

if (-not (Test-Path $targetDll)) {
    Write-Error "Expected build artifact was not found: $targetDll"
}

Copy-Item -LiteralPath $targetDll -Destination $pythonModule -Force
Write-Host "Copied $targetDll"
Write-Host "    to $pythonModule"

Push-Location (Join-Path $mortalRoot "mortal")
try {
    python -c "import libriichi; print('libriichi import ok')"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}
