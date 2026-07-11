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
$reviewerRoot = Join-Path $root "engine\vendor\mjai-reviewer"
$binary = Join-Path $reviewerRoot "target\release\mjai-reviewer.exe"

if (-not (Test-Path (Join-Path $reviewerRoot "Cargo.toml"))) {
    Write-Error "mjai-reviewer source is missing. Run scripts/fetch_open_source.ps1 first."
}

Push-Location $reviewerRoot
try {
    cargo build --release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}

if (-not (Test-Path $binary)) {
    Write-Error "Expected binary was not found: $binary"
}

Write-Host "Built mjai-reviewer: $binary"

