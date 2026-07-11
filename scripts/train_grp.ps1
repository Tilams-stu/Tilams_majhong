Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$mortalDir = Join-Path $root "engine\vendor\Mortal"
$config = Join-Path $root "engine\configs\mortal-small.toml"

if (-not (Test-Path (Join-Path $mortalDir "mortal\train_grp.py"))) {
    Write-Error "Mortal source is not ready. Clone Equim-chan/Mortal into engine/mortal first."
}

if (-not (Test-Path $config)) {
    Write-Error "Missing config: $config"
}

$env:MORTAL_CFG = $config
Push-Location (Join-Path $mortalDir "mortal")
try {
    python train_grp.py
} finally {
    Pop-Location
}
