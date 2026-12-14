# Agent Studio launcher
# Usage:
#   .\studio.ps1 "a pomodoro timer web app with stats"
#   .\studio.ps1 -Auto "a snake game in the browser"     # no kickoff questions
#   .\studio.ps1 -Floor "a city builder game"            # departments as live sessions in CDESK
#   .\studio.ps1 -Swarm "add sound effects to every button"
#   .\studio.ps1 -Resume pomodoro-timer
#   .\studio.ps1 -Status
#   .\studio.ps1 -Watch                                # live view of every worker
param(
    [Parameter(Position = 0)][string]$Idea,
    [switch]$Auto,
    [switch]$Floor,
    [switch]$Lite,
    [string]$Swarm,
    [string]$Resume,
    [switch]$Status,
    [switch]$Watch
)

Set-Location -Path $PSScriptRoot

if ($Watch)      { python bridge\studioctl.py watch; exit }
if ($Status)     { $cmd = "/studio status" }
elseif ($Resume) { $cmd = "/studio resume $Resume" }
elseif ($Swarm)  { $cmd = "/swarm $Swarm" }
else {
    if (-not $Idea) { $Idea = Read-Host "What should the studio build?" }
    if (-not $Idea) { Write-Host "No idea given."; exit 1 }
    $flags = @()
    if ($Auto)  { $flags += "--auto" }
    if ($Floor) { $flags += "--floor" }
    if ($Lite)  { $flags += "--lite" }
    $cmd = (@("/studio") + $flags + @($Idea)) -join " "
}

Write-Host "Agent Studio -> $cmd" -ForegroundColor Cyan
claude $cmd
