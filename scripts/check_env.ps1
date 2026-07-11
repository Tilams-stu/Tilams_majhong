Set-StrictMode -Version Latest
$ErrorActionPreference = "Continue"

$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot "use_local_env.ps1") -Quiet

function Write-Section {
    param([string]$Title)
    Write-Host ""
    Write-Host "== $Title =="
}

function Test-Command {
    param(
        [string]$Name,
        [string]$Command,
        [string[]]$Arguments = @()
    )

    Write-Host "- ${Name}: " -NoNewline
    $cmd = Get-Command $Command -ErrorAction SilentlyContinue
    if (-not $cmd) {
        Write-Host "missing"
        return
    }

    try {
        $output = & $Command @Arguments 2>&1
        if ($LASTEXITCODE -eq 0 -or $null -eq $LASTEXITCODE) {
            $firstLine = ($output | Select-Object -First 1)
            if ($firstLine) {
                Write-Host $firstLine
            } else {
                Write-Host "found"
            }
        } else {
            Write-Host "found, but command failed"
            $output | Select-Object -First 3 | ForEach-Object { Write-Host "  $_" }
        }
    } catch {
        Write-Host "found, but failed to run"
        Write-Host "  $($_.Exception.Message)"
    }
}

Write-Host "Tilams_majhong environment check"
Write-Host "Project root: $root"

Write-Section "Basic tools"
Test-Command -Name "Git" -Command "git" -Arguments @("--version")
Test-Command -Name "Python" -Command "python" -Arguments @("--version")
Test-Command -Name "Node.js" -Command "node" -Arguments @("--version")
Test-Command -Name "npm" -Command "npm.cmd" -Arguments @("--version")
Test-Command -Name "Rust cargo" -Command "cargo" -Arguments @("--version")
Test-Command -Name "Rust rustc" -Command "rustc" -Arguments @("--version")

Write-Section "GPU / CUDA"
Test-Command -Name "NVIDIA SMI" -Command "nvidia-smi" -Arguments @("--query-gpu=name,driver_version,memory.total", "--format=csv,noheader")

Write-Section "Python packages"
$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    $torchScript = "import importlib.util; spec=importlib.util.find_spec('torch'); print('torch missing' if spec is None else 'torch installed')"
    python -c $torchScript

    $cudaScript = "import importlib.util; spec=importlib.util.find_spec('torch'); import sys;`nif spec is None: print('torch cuda: unknown'); sys.exit(0)`nimport torch; print('torch version:', torch.__version__); print('torch cuda available:', torch.cuda.is_available()); print('torch cuda version:', torch.version.cuda)"
    python -c $cudaScript
} else {
    Write-Host "Python missing; skip package checks."
}

Write-Section "Project paths"
$paths = @(
    "data/raw",
    "data/mjai",
    "engine/vendor",
    "engine/configs",
    "engine/models",
    "server/app",
    "web/app"
)

foreach ($path in $paths) {
    $full = Join-Path $root $path
    if (Test-Path $full) {
        Write-Host "- ${path}: ok"
    } else {
        Write-Host "- ${path}: missing"
    }
}

Write-Section "Next"
Write-Host "If Mortal is not cloned yet, run scripts/fetch_open_source.ps1."
Write-Host "If libriichi import fails, run scripts/build_libriichi.ps1."
Write-Host "This machine currently uses CPU PyTorch. Use a CUDA PyTorch build later on a GPU machine."
