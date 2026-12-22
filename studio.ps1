# Agent Studio launcher
# Usage:
#   .\studio.ps1 "a pomodoro timer web app with stats"
#   .\studio.ps1 -Auto "a snake game in the browser"     # no kickoff questions
#   .\studio.ps1 -Review "a budget planner"           # asks for your OK after the plan and each phase
#   .\studio.ps1 -Floor "a city builder game"            # departments as live sessions in CDESK
#   .\studio.ps1 -Swarm "add sound effects to every button"
#   .\studio.ps1 -Deck "how coffee gets from farm to cup"  # zooming presentation
#   .\studio.ps1 -Ppt "how coffee gets from farm to cup"   # PowerPoint file
#   .\studio.ps1 -Help
#   .\studio.ps1 -Resume pomodoro-timer
#   .\studio.ps1 -Status
#   .\studio.ps1 -Watch                                # live view of every worker
param(
    [Parameter(Position = 0)][string]$Idea,
    [switch]$Auto,
    [switch]$Floor,
    [switch]$Lite,
    [string]$Swarm,
    [string]$Deck,
    [string]$Ppt,
    [switch]$Help,
    [string]$Resume,
    [switch]$Status,
    [switch]$Watch,
    [string]$Repo,
    [ValidateSet("run","pair","add","next","status","resume","skip")]
    [string]$Action,
    [ValidateSet("claude","codex")]
    [string]$Provider,
    [switch]$Review,
    [switch]$SherpaRelay
)

if ($Help) { Get-Content -Encoding UTF8 "$PSScriptRoot\docs\HELP.md"; exit }

if ($Repo) {
    if (!$Action) { $Action = if ($Idea) { "run" } else { "status" } }
    $options = @($Action)
    if ($Idea) { $options += $Idea }
    $options += @("--repo", $Repo)
    if ($Provider) { $options += @("--provider", $Provider) }
    if ($Review) { $options += "--review" }
    if ($SherpaRelay) { $options += "--sherpa-relay" }
    python "$PSScriptRoot\bridge\external.py" @options
    exit $LASTEXITCODE
}
if ($Action -or $Provider -or $SherpaRelay) { throw "Specify -Repo for external tasks" }

Set-Location -Path $PSScriptRoot

if ($Watch)      { python bridge\studioctl.py watch; exit }
if ($Status)     { $cmd = "/studio status" }
elseif ($Resume) { $cmd = "/studio resume $Resume" }
elseif ($Deck)   { $cmd = "/zoom $Deck" }
elseif ($Ppt)    { $cmd = "/ppt $Ppt" }
elseif ($Swarm)  { $cmd = "/swarm $Swarm" }
else {
    if (-not $Idea) { $Idea = Read-Host "What should the studio build?" }
    if (-not $Idea) { Write-Host "No idea given."; exit 1 }
    $flags = @()
    if ($Auto)  { $flags += "--auto" }
    if ($Review) { $flags += "--review" }
    if ($Floor) { $flags += "--floor" }
    if ($Lite)  { $flags += "--lite" }
    $cmd = (@("/studio") + $flags + @($Idea)) -join " "
}

Write-Host "Agent Studio -> $cmd" -ForegroundColor Cyan
claude $cmd
