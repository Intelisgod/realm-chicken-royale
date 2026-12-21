<#
.SYNOPSIS
    Round 112 (Phase 6 Sprint 5): Standalone Windows Release Pre-Flight & Silent Export Runner
    for Realm Chicken Royale (Godot 4.8-stable Forward+ Vulkan).
.DESCRIPTION
    Validates export_presets.cfg, Godot 4.8 console binary, Phase 6 LOC & audio budgets,
    and Godot 4.8 export templates. Runs silent headless --export-release "Windows Desktop"
    when templates are installed (unless -CheckOnly is passed).
#>
param(
    [string]$GodotExe = "C:\Users\intel\Documents\Project Antigravity\checiken Game\tools\godot\Godot_v4.8-stable_win64_console.exe",
    [string]$ProjectPath = "C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale",
    [string]$PresetName = "Windows Desktop",
    [string]$OutputExe = "C:\Users\intel\Documents\Project Antigravity\checiken Game\build\RealmChickenRoyale.exe",
    [switch]$CheckOnly,
    [switch]$PackOnly
)

$ErrorActionPreference = "Stop"

Write-Host "=== Realm Chicken Royale - Windows Release Pre-Flight (R133 Ship-Ready) ==="

$issues = @()

if (-not (Test-Path $GodotExe)) {
    $issues += "Missing Godot console binary: $GodotExe"
}
$presetsFile = Join-Path $ProjectPath "export_presets.cfg"
if (-not (Test-Path $presetsFile)) {
    $issues += "Missing export_presets.cfg at $presetsFile"
} else {
    $presetText = Get-Content -Raw $presetsFile
    if ($presetText -notmatch 'name="Windows Desktop"') {
        $issues += "Preset 'Windows Desktop' not found in export_presets.cfg"
    }
    if ($presetText -notmatch 'scripts/tools/\*') {
        $issues += "export_presets.cfg should exclude scripts/tools/* from release PCK"
    }
    if ($presetText -notmatch 'scenes/verify_test\.tscn' -or $presetText -notmatch 'assets/models/village/\*\.png') {
        $issues += "export_presets.cfg must exclude test scenes and orphaned world model PNGs"
    }
    if ($presetText -notmatch 'debug/export_console_wrapper=0') {
        $issues += "export_presets.cfg should set debug/export_console_wrapper=0 for clean Windows launch"
    }
    if ($presetText -notmatch 'application/icon="res://assets/ui/app_icon\.ico"') {
        $issues += "export_presets.cfg missing Windows app_icon.ico"
    }
}
$appIconIco = Join-Path $ProjectPath "assets\ui\app_icon.ico"
if (-not (Test-Path $appIconIco)) {
    $issues += "Missing app icon file: $appIconIco"
}

# Phase 6 Guardrail spot-check (LOC & WAV inventory)
$gwLines = (Get-Content (Join-Path $ProjectPath "scripts\game_world.gd")).Count
$wbLines = (Get-Content (Join-Path $ProjectPath "scripts\world\world_builder.gd")).Count
$hudLines = (Get-Content (Join-Path $ProjectPath "scripts\ui\game_hud.gd")).Count
$wavCount = (Get-ChildItem -Path (Join-Path $ProjectPath "assets\audio") -Recurse -Filter "*.wav").Count

Write-Host ("[PREFLIGHT] LOC: game_world={0} (<=12500) | world_builder={1} (<=12710) | game_hud={2} (<=12050)" -f $gwLines, $wbLines, $hudLines)
Write-Host ("[PREFLIGHT] Audio WAVs: {0} (expected 415)" -f $wavCount)

if ($gwLines -gt 12500) { $issues += "game_world.gd exceeds 12,500 LOC guardrail ($gwLines)" }
if ($wbLines -gt 12710) { $issues += "world_builder.gd exceeds 12,710 LOC guardrail ($wbLines)" }
if ($hudLines -gt 12050) { $issues += "game_hud.gd exceeds 12,050 LOC guardrail ($hudLines)" }
if ($wavCount -ne 415) { $issues += "WAV count drift detected ($wavCount != 415)" }

if ($issues.Count -gt 0) {
    foreach ($iss in $issues) { Write-Error $iss }
    exit 1
}

# Check Godot 4.8.stable Windows Release export template
$tplDir = Join-Path $env:APPDATA "Godot\export_templates\4.8.stable"
$tplExe = Join-Path $tplDir "windows_release_x86_64.exe"
$hasTemplates = (Test-Path $tplExe)

Write-Host ("[PREFLIGHT] Export template dir: {0} | windows_release_x86_64.exe present={1}" -f $tplDir, $hasTemplates)

if ($CheckOnly) {
    if ($hasTemplates) {
        Write-Host "[PREFLIGHT_PASS_READY] All checks passed and Godot 4.8 export templates are installed."
    } else {
        Write-Host "[PREFLIGHT_PASS_TEMPLATES_MISSING] Project & export_presets.cfg are 100% ready; install Godot 4.8.stable export templates into '$tplDir' (Editor -> Manage Export Templates -> Download) to build '$OutputExe'."
    }
    exit 0
}

if ($PackOnly) {
    $pckOut = [System.IO.Path]::ChangeExtension($OutputExe, ".pck")
    $outDir = Split-Path -Parent $pckOut
    if (-not (Test-Path $outDir)) {
        New-Item -ItemType Directory -Path $outDir -Force | Out-Null
    }
    Write-Host "[EXPORT_PACK] Running silent headless Godot 4.8 --export-pack -> $pckOut"
    & $GodotExe --headless --audio-driver Dummy --path $ProjectPath --export-pack $PresetName $pckOut
    $code = $LASTEXITCODE
    if ($code -ne 0) {
        Write-Error "Godot --export-pack failed with exit code $code"
        exit $code
    }
    if (Test-Path $pckOut) {
        $pckMb = [Math]::Round((Get-Item $pckOut).Length / 1MB, 2)
        Write-Host ("[EXPORT_PACK_SUCCESS] Built {0} ({1} MB)" -f $pckOut, $pckMb)
    }
    exit 0
}

if (-not $hasTemplates) {
    Write-Warning "Cannot export yet: missing '$tplExe'. Install Godot 4.8.stable export templates first, then re-run this script."
    exit 2
}

$outDir = Split-Path -Parent $OutputExe
if (-not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
}

Write-Host "[EXPORT] Running silent headless Godot 4.8 export -> $OutputExe"
& $GodotExe --headless --audio-driver Dummy --path $ProjectPath --export-release $PresetName $OutputExe
$code = $LASTEXITCODE
if ($code -ne 0) {
    Write-Error "Godot export failed with exit code $code"
    exit $code
}

if (Test-Path $OutputExe) {
    $mb = [Math]::Round((Get-Item $OutputExe).Length / 1MB, 2)
    $pckPath = [System.IO.Path]::ChangeExtension($OutputExe, ".pck")
    $pckMb = if (Test-Path $pckPath) { [Math]::Round((Get-Item $pckPath).Length / 1MB, 2) } else { 0 }
    Write-Host ("[EXPORT_SUCCESS] Built {0} ({1} MB) + PCK ({2} MB)" -f $OutputExe, $mb, $pckMb)
}
exit 0
