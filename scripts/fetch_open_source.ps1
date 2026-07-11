param(
    [switch]$UseProxy,
    [string]$Proxy = "http://127.0.0.1:7897"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$vendor = Join-Path $root "engine\vendor"
New-Item -ItemType Directory -Force $vendor | Out-Null

function Invoke-GitClone {
    param(
        [string]$Repo,
        [string]$Target
    )

    if (Test-Path $Target) {
        Write-Host "Skip existing: $Target"
        return
    }

    if ($UseProxy) {
        git -c "http.proxy=$Proxy" -c "https.proxy=$Proxy" clone $Repo $Target
    } else {
        git clone $Repo $Target
    }
}

Invoke-GitClone `
    -Repo "https://github.com/Equim-chan/Mortal.git" `
    -Target (Join-Path $vendor "Mortal")

Invoke-GitClone `
    -Repo "https://github.com/Equim-chan/mjai-reviewer.git" `
    -Target (Join-Path $vendor "mjai-reviewer")

Write-Host ""
Write-Host "Open source dependencies are under: $vendor"
Write-Host "Next: inspect Mortal docs and wire scripts to engine/vendor/Mortal."
