# Agent Studio installer / doctor wrapper (Windows PowerShell 5.1 compatible).
# Installs NO global software. Runs the doctor and optionally prepares things.
#   .\install.ps1                      # run doctor
#   .\install.ps1 -Env game-web        # also write environments\game-web\mcp.generated.json
#   .\install.ps1 -BuildCdesk          # cargo build --locked -p cdesk-daemon in the CDESK folder
param(
    [string]$Env,
    [switch]$BuildCdesk
)

Set-Location -Path $PSScriptRoot
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "Python not found. Install Python 3.9+ from https://www.python.org and re-run." -ForegroundColor Red
    exit 1
}

Write-Host "== Doctor ==" -ForegroundColor Cyan
if ($Env) { python bridge\doctor.py --env $Env } else { python bridge\doctor.py }
$doctorExit = $LASTEXITCODE

if ($BuildCdesk) {
    Write-Host "`n== Build CDESK ==" -ForegroundColor Cyan
    $cfg = Get-Content -Raw -Path (Join-Path $PSScriptRoot "studio.config.json") | ConvertFrom-Json
    $cdesk = $null
    if ($cfg.cdeskd) {
        # <repo>\target\debug\cdeskd.exe -> <repo>
        $cdesk = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $cfg.cdeskd))
    }
    if (-not $cdesk -or -not (Test-Path $cdesk)) {
        Write-Host "CDESK folder not found (check 'cdeskd' in studio.config.json)." -ForegroundColor Yellow
    }
    elseif (-not (Get-Command cargo -ErrorAction SilentlyContinue)) {
        Write-Host "cargo not found. Install Rust from https://rustup.rs, then re-run with -BuildCdesk." -ForegroundColor Yellow
    }
    else {
        Push-Location $cdesk
        cargo build --locked -p cdesk-daemon
        $buildExit = $LASTEXITCODE
        Pop-Location
        if ($buildExit -ne 0) { Write-Host "CDESK build failed." -ForegroundColor Red } else { Write-Host "CDESK built." -ForegroundColor Green }
    }
}

if ($Env) {
    Write-Host "`n== Environment: $Env ==" -ForegroundColor Cyan
    $out = Join-Path $PSScriptRoot ("environments\" + $Env + "\mcp.generated.json")
    python bridge\envs.py write $Env $out
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Start a session with these bridges:"
        Write-Host ("  claude --mcp-config `"" + $out + "`"") -ForegroundColor Green
    }
}

Write-Host "`n== Next steps ==" -ForegroundColor Cyan
Write-Host "  .\studio.ps1 `"your idea`"        start the Director"
Write-Host "  .\studio.ps1 -Watch              live view of workers"
Write-Host "  python bridge\envs.py list       available environments"
Write-Host "  python bridge\doctor.py --env NAME   check an environment's requirements"
exit $doctorExit
