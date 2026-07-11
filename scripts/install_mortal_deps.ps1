Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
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

Write-Host ""
Write-Host "Installing Mortal Python dependencies into D:\Anaconda ..."
python -m pip install tqdm toml tensorboard
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "Installing CPU PyTorch into D:\Anaconda ..."
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host ""
Write-Host "If you later use an NVIDIA GPU machine, install the matching CUDA PyTorch build instead."
