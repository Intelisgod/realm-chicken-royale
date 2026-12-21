# Workspace Rules — Realm Chicken Royale

## Mandatory Silent / Background Execution (NEVER Pop Up Windows on User's Screen)

The user frequently plays games or works on this PC while development/debug tasks and hourly sprints run in the background. **NEVER open a visible Godot or Blender GUI window** during automated verification, debugging, importing, or screenshot rendering unless the user explicitly asks to open the game/editor on screen.

Always follow these exact commands:
1. **Blender 5.3**: ALWAYS pass `-b --factory-startup --python <script.py>` (background CLI mode, zero GUI window).
2. **Godot Import & Headless Verify**: ALWAYS pass `--headless --audio-driver Dummy`:
   - Import: `& "$godot" --headless --audio-driver Dummy --path "$proj" --import`
   - Headless Verify: `& "$godot" --headless --audio-driver Dummy --path "$proj" res://scenes/verify_test.tscn`
3. **Godot Forward+ Vulkan GPU Verify & Showcase Captures (Zero Popup / Zero Focus Steal / Zero Audio)**:
   - **NEVER** launch `Godot_v4.8-stable_win64_console.exe` directly without `--headless`!
   - **ALWAYS** wrap every GPU/Vulkan run through `C:\Users\intel\Documents\Project Antigravity\checiken Game\tools\run_godot_silent.ps1`:
     ```powershell
     & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\Users\intel\Documents\Project Antigravity\checiken Game\tools\run_godot_silent.ps1" -GodotExe $godot -ProjectPath $proj -Width 1280 -Height 720 -LogFile $gpuLog res://scenes/verify_test.tscn
     & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\Users\intel\Documents\Project Antigravity\checiken Game\tools\run_godot_silent.ps1" -GodotExe $godot -ProjectPath $proj -Width 1920 -Height 1080 -LogFile $showcaseLog --script res://scripts/tools/capture_ghibli_showcase.gd
     ```
   - `run_godot_silent.ps1` runs Godot inside an isolated, non-displayed Win32 desktop (`CreateDesktopW` + `STARTUPINFO.lpDesktop`), passes `--audio-driver Dummy --single-window --resolution <W>x<H>`, and exports `RCR_SILENT_RUN=1` (disabling mouse capture and window repositioning in `GameConfig.is_silent_automated_run()`), making any flash or popup on the user's active desktop impossible.
   - Never pass `--quit-after` to `verify_test.tscn`, and keep all logs/captures in `$env:TEMP`.
