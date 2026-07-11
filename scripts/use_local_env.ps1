param(
    [switch]$Quiet
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$anaconda = "D:\Anaconda"
$rustBin = "D:\Desktop\Software\Rust\.cargo\bin"
$localCargo = Join-Path $root ".cargo"
$localRustup = Join-Path $root ".rustup"
$localPipCache = Join-Path $root ".mortal-env\pip-cache"
$localTemp = Join-Path $root ".mortal-env\temp"

if (-not (Test-Path (Join-Path $anaconda "python.exe"))) {
    Write-Error "D:\Anaconda\python.exe was not found. Install or locate a Python 3.12 environment on D: first."
}

if (-not (Test-Path (Join-Path $rustBin "rustup.exe"))) {
    Write-Error "rustup.exe was not found at $rustBin"
}

New-Item -ItemType Directory -Force $localCargo, $localRustup, $localPipCache, $localTemp | Out-Null

$cargoConfig = Join-Path $localCargo "config.toml"
if (-not (Test-Path $cargoConfig)) {
    @"
[net]
git-fetch-with-cli = true
offline = false

[source.crates-io]
replace-with = "rsproxy-sparse"

[source.rsproxy-sparse]
registry = "sparse+https://rsproxy.cn/index/"
"@ | Set-Content -LiteralPath $cargoConfig -Encoding UTF8
}

$env:RUSTUP_HOME = $localRustup
$env:CARGO_HOME = $localCargo
$env:PIP_CACHE_DIR = $localPipCache
$env:TEMP = $localTemp
$env:TMP = $localTemp
$env:PYTHONNOUSERSITE = "1"
$env:CARGO_NET_OFFLINE = "false"
$env:CARGO_HTTP_CHECK_REVOKE = "false"
$env:CARGO_NET_GIT_FETCH_WITH_CLI = "true"
Remove-Item "Env:\PIP_NO_INDEX" -ErrorAction SilentlyContinue
Remove-Item "Env:\PIP_NO_BINARY" -ErrorAction SilentlyContinue

$paths = @(
    $anaconda,
    (Join-Path $anaconda "Scripts"),
    (Join-Path $anaconda "Library\bin"),
    $rustBin,
    (Join-Path $localCargo "bin"),
    "D:\mingw64\bin",
    "D:\Git\Git\usr\bin"
)

$env:PATH = (($paths + ($env:PATH -split ";")) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -Unique) -join ";"

if (-not $Quiet) {
    Write-Host "Project local environment is active for this PowerShell session."
    Write-Host "Project root: $root"
    Write-Host "Python: $(Get-Command python | Select-Object -ExpandProperty Source)"
    Write-Host "Rustup home: $env:RUSTUP_HOME"
    Write-Host "Cargo home: $env:CARGO_HOME"
    Write-Host "Pip cache: $env:PIP_CACHE_DIR"
    Write-Host "Temp: $env:TEMP"
    Write-Host ""
    Write-Host "Next examples:"
    Write-Host "  rustup toolchain install stable-x86_64-pc-windows-msvc"
    Write-Host "  rustup default stable-x86_64-pc-windows-msvc"
    Write-Host "  python -m pip install tqdm toml tensorboard"
}
