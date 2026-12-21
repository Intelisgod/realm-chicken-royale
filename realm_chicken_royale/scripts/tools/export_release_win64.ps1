<#
.SYNOPSIS
Headless Windows x86_64 Release export pre-flight & build script for Realm Chicken Royale (Godot 4.8).

.DESCRIPTION
Checks whether Godot 4.8 export templates are installed under
C:\Users\intel\AppData\Roaming\Godot\export_templates (or $env:APPDATA\Godot\export_templates).
- If missing: prints actionable installation instructions and exits cleanly (Exit 0, Status=TEMPLATES_MISSING).
- If present: runs silent headless `--export-release "Windows Desktop"` with `--audio-driver Dummy`
  (zero GUI window / zero focus steal per AGENTS.md) and outputs ../build/RealmChickenRoyale.exe.
#>
param(
	[string]$GodotExe = "",
	[string]$ProjectPath = "",
	[string]$PresetName = "Windows Desktop",
	[string]$TemplatesRoot = ""
)

$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
	$ProjectPath = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
}
$RepoRoot = (Resolve-Path (Join-Path $ProjectPath "..")).Path

if ([string]::IsNullOrWhiteSpace($GodotExe)) {
	$candidate = Join-Path $RepoRoot "tools\godot\Godot_v4.8-stable_win64_console.exe"
	if (Test-Path $candidate) {
		$GodotExe = $candidate
	} else {
		$GodotExe = "Godot_v4.8-stable_win64_console.exe"
	}
}

if ([string]::IsNullOrWhiteSpace($TemplatesRoot)) {
	$defaultUserTemplates = "C:\Users\intel\AppData\Roaming\Godot\export_templates"
	if (Test-Path $defaultUserTemplates) {
		$TemplatesRoot = $defaultUserTemplates
	} elseif (-not [string]::IsNullOrWhiteSpace($env:APPDATA)) {
		$TemplatesRoot = Join-Path $env:APPDATA "Godot\export_templates"
	} else {
		$TemplatesRoot = $defaultUserTemplates
	}
}

Write-Host "[EXPORT_WIN64] Project:   $ProjectPath"
Write-Host "[EXPORT_WIN64] GodotExe:  $GodotExe"
Write-Host "[EXPORT_WIN64] Templates: $TemplatesRoot"

$PresetCfg = Join-Path $ProjectPath "export_presets.cfg"
if (-not (Test-Path $PresetCfg)) {
	Write-Host "[EXPORT_WIN64] Status: PRESET_MISSING — expected $PresetCfg"
	exit 1
}

# Locate Godot 4.8 release Windows x86_64 template
$foundTemplate = $null
if (Test-Path $TemplatesRoot) {
	$candidates = @(
		(Join-Path $TemplatesRoot "4.8.stable\windows_release_x86_64.exe")
	)
	$verDirs = Get-ChildItem -Path $TemplatesRoot -Directory -Filter "4.8*" -ErrorAction SilentlyContinue
	foreach ($d in $verDirs) {
		$candidates += (Join-Path $d.FullName "windows_release_x86_64.exe")
	}
	foreach ($tpl in ($candidates | Select-Object -Unique)) {
		if (Test-Path $tpl) {
			$foundTemplate = $tpl
			break
		}
	}
}

if ([string]::IsNullOrWhiteSpace($foundTemplate)) {
	Write-Host ""
	Write-Host "[EXPORT_WIN64] Status: TEMPLATES_MISSING"
	Write-Host "Godot 4.8 Windows Desktop export templates were not found under:"
	Write-Host "  $TemplatesRoot\4.8.stable\"
	Write-Host ""
	Write-Host "To install Godot 4.8 export templates:"
	Write-Host "  1. Open Godot 4.8 Editor -> Editor -> Manage Export Templates -> Download and Install (4.8.stable)"
	Write-Host "     OR download Godot_v4.8-stable_export_templates.tpz from https://godotengine.org/download/archive/4.8-stable/"
	Write-Host "  2. Extract the archive's 'templates/*' contents into:"
	Write-Host "     $TemplatesRoot\4.8.stable\"
	Write-Host "     (verifying windows_release_x86_64.exe and windows_debug_x86_64.exe exist there)"
	Write-Host "  3. Re-run this script to build ..\build\RealmChickenRoyale.exe headlessly."
	exit 0
}

Write-Host "[EXPORT_WIN64] Found template: $foundTemplate"
if (-not (Test-Path $GodotExe)) {
	Write-Host "[EXPORT_WIN64] Status: GODOT_EXE_MISSING — expected $GodotExe"
	exit 1
}

$BuildDir = Join-Path $RepoRoot "build"
if (-not (Test-Path $BuildDir)) {
	New-Item -ItemType Directory -Path $BuildDir -Force | Out-Null
}
$OutExe = Join-Path $BuildDir "RealmChickenRoyale.exe"

Write-Host "[EXPORT_WIN64] Running silent headless --export-release `"$PresetName`" -> $OutExe ..."
& $GodotExe --headless --audio-driver Dummy --path $ProjectPath --export-release $PresetName $OutExe
$exitCode = $LASTEXITCODE
if ($exitCode -ne 0) {
	Write-Host "[EXPORT_WIN64] Status: EXPORT_FAILED (exit=$exitCode)"
	exit $exitCode
}

if (Test-Path $OutExe) {
	$exeMB = [math]::Round((Get-Item $OutExe).Length / 1MB, 2)
	$pckPath = [System.IO.Path]::ChangeExtension($OutExe, ".pck")
	$pckMB = if (Test-Path $pckPath) { [math]::Round((Get-Item $pckPath).Length / 1MB, 2) } else { 0 }
	Write-Host "[EXPORT_WIN64] Status: EXPORT_OK exe=$OutExe (${exeMB} MB) pck=${pckMB} MB"
	exit 0
} else {
	Write-Host "[EXPORT_WIN64] Status: OUTPUT_MISSING ($OutExe not produced)"
	exit 1
}
