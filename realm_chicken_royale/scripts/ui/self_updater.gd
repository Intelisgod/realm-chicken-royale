extends CanvasLayer
class_name SelfUpdater
## In-game updater for the Windows release build (RealmChickenRoyale.exe + RealmChickenRoyale.pck side by side).
## On the main menu it asks GitHub Releases for the latest tag. If it is newer than BUILD_VERSION it shows a button;
## pressing it downloads only RealmChickenRoyale.pck, then a tiny PowerShell helper waits for the game to exit,
## swaps the file (old one kept as .pck.old) and starts the game again.
##
## RELEASE CHECKLIST: bump BUILD_VERSION to the new tag (without "v"), export the pck, and upload BOTH
## RealmChickenRoyale_Windows.zip and RealmChickenRoyale.pck to a release tagged "v<BUILD_VERSION>".
## If a release needs a new exe too, put "[exe-update]" in its notes: the button then opens the download page.

const BUILD_VERSION := "2026.12.22b"
const REPO := "Intelisgod/realm-chicken-royale"
const API_LATEST := "https://api.github.com/repos/%s/releases/latest" % REPO
const RELEASES_PAGE := "https://github.com/%s/releases/latest" % REPO
const PCK_NAME := "RealmChickenRoyale.pck"
const HELPER_NAME := "_rcr_update.ps1"

enum State { IDLE, CHECKING, AVAILABLE, NEED_ZIP, DOWNLOADING, INSTALLING, FAILED }

var state: int = State.IDLE
var latest_tag := ""
var pck_url := ""
var pck_size := 0
var game_dir := ""

var _http: HTTPRequest
var _panel: PanelContainer
var _label: Label
var _button: Button
var _bar: ProgressBar


## Release-build only: the exe sits next to RealmChickenRoyale.pck. Dev runs (Godot exe in tools/godot, --path) and
## automated/silent runs never check or show anything.
static func is_release_install() -> bool:
	if OS.get_name() != "Windows":
		return false
	if GameConfig.has_method("is_silent_automated_run") and GameConfig.is_silent_automated_run():
		return false
	var dir := OS.get_executable_path().get_base_dir()
	return FileAccess.file_exists(dir.path_join(PCK_NAME))


## "2026.12.21c" vs "2026.12.21b": tags are zero-padded dates + optional letter, so plain string order works.
static func is_newer(remote_tag: String, local_ver: String) -> bool:
	var r := remote_tag.strip_edges().trim_prefix("v")
	return r != "" and r > local_ver


func _ready() -> void:
	layer = 40
	game_dir = OS.get_executable_path().get_base_dir()
	_build_ui()
	_panel.visible = false
	if is_release_install() or OS.has_environment("RCR_UPDATER_FORCE"):
		check_for_update()


func _build_ui() -> void:
	_panel = PanelContainer.new()
	_panel.name = "SelfUpdaterPanel"
	_panel.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_panel.offset_left = -330
	_panel.offset_right = -14
	_panel.offset_top = 82  # below the main-menu top bar (~68 px)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.10, 0.13, 0.12, 0.92)
	sb.border_color = Color(0.95, 0.78, 0.36)
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(10)
	_panel.add_theme_stylebox_override("panel", sb)
	add_child(_panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	_panel.add_child(vb)
	_label = Label.new()
	_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_label.custom_minimum_size = Vector2(296, 0)
	_label.add_theme_font_size_override("font_size", 14)
	vb.add_child(_label)
	_bar = ProgressBar.new()
	_bar.custom_minimum_size = Vector2(0, 14)
	_bar.max_value = 100.0
	_bar.visible = false
	vb.add_child(_bar)
	_button = Button.new()
	_button.custom_minimum_size = Vector2(0, 34)
	_button.pressed.connect(_on_button_pressed)
	vb.add_child(_button)


func check_for_update() -> void:
	if state == State.CHECKING or state == State.DOWNLOADING or state == State.INSTALLING:
		return
	state = State.CHECKING
	_http = HTTPRequest.new()
	_http.timeout = 15.0
	add_child(_http)
	_http.request_completed.connect(_on_check_done, CONNECT_ONE_SHOT)
	var err := _http.request(API_LATEST, ["User-Agent: RealmChickenRoyale-Updater", "Accept: application/vnd.github+json"])
	if err != OK:
		state = State.IDLE  # offline / blocked: stay silent on the menu


func _on_check_done(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	_http.queue_free()
	_http = null
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		state = State.IDLE
		return
	var data: Variant = JSON.parse_string(body.get_string_from_utf8())
	if not (data is Dictionary):
		state = State.IDLE
		return
	apply_release_info(data as Dictionary)


## Split out so it can be tested without the network.
func apply_release_info(rel: Dictionary) -> void:
	latest_tag = String(rel.get("tag_name", ""))
	if not is_newer(latest_tag, BUILD_VERSION):
		state = State.IDLE
		_panel.visible = false
		return
	pck_url = ""
	pck_size = 0
	for a in rel.get("assets", []):
		if a is Dictionary and String(a.get("name", "")) == PCK_NAME:
			pck_url = String(a.get("browser_download_url", ""))
			pck_size = int(a.get("size", 0))
	var needs_exe := String(rel.get("body", "")).contains("[exe-update]")
	var ver := latest_tag.trim_prefix("v")
	if pck_url == "" or needs_exe:
		state = State.NEED_ZIP
		_label.text = GameConfig.tr_keyed(
			"New version %s is out. This one needs a full download." % ver,
			"มีเวอร์ชันใหม่ %s รุ่นนี้ต้องโหลดเกมใหม่ทั้งชุด" % ver)
		_button.text = GameConfig.tr_keyed("Open download page", "เปิดหน้าดาวน์โหลด")
	else:
		state = State.AVAILABLE
		_label.text = GameConfig.tr_keyed(
			"New version %s is available (%d MB)." % [ver, int(round(pck_size / 1048576.0))],
			"มีเวอร์ชันใหม่ %s (%d MB)" % [ver, int(round(pck_size / 1048576.0))])
		_button.text = GameConfig.tr_keyed("🔄 Update now", "🔄 อัปเดตเลย")
	_button.disabled = false
	_bar.visible = false
	_panel.visible = true


func _on_button_pressed() -> void:
	match state:
		State.NEED_ZIP:
			OS.shell_open(RELEASES_PAGE)
		State.AVAILABLE, State.FAILED:
			if pck_url == "":
				OS.shell_open(RELEASES_PAGE)
			else:
				start_download()


func start_download() -> void:
	var tmp_path := game_dir.path_join(PCK_NAME + ".download")
	var probe := FileAccess.open(tmp_path, FileAccess.WRITE)
	if probe == null:
		_fail(GameConfig.tr_keyed(
			"Can't write to the game folder. Move the game to e.g. Documents and try again.",
			"เขียนไฟล์ในโฟลเดอร์เกมไม่ได้ ลองย้ายโฟลเดอร์เกมไปไว้ที่ Documents แล้วลองใหม่"))
		return
	probe.close()
	state = State.DOWNLOADING
	_button.disabled = true
	_button.text = GameConfig.tr_keyed("Downloading…", "กำลังโหลด…")
	_bar.value = 0.0
	_bar.visible = true
	_http = HTTPRequest.new()
	_http.download_file = tmp_path
	_http.download_chunk_size = 262144
	_http.max_redirects = 10
	add_child(_http)
	_http.request_completed.connect(_on_download_done, CONNECT_ONE_SHOT)
	var err := _http.request(pck_url, ["User-Agent: RealmChickenRoyale-Updater"])
	if err != OK:
		_fail(GameConfig.tr_keyed("Download failed to start.", "เริ่มโหลดไม่ได้"))


func _process(_delta: float) -> void:
	if state == State.DOWNLOADING and _http != null:
		var total := pck_size if pck_size > 0 else _http.get_body_size()
		if total > 0:
			var got := _http.get_downloaded_bytes()
			_bar.value = 100.0 * float(got) / float(total)
			_label.text = GameConfig.tr_keyed("Downloading update… %d / %d MB", "กำลังโหลดอัปเดต… %d / %d MB") % [
				int(got / 1048576), int(total / 1048576)]


func _on_download_done(result: int, code: int, _headers: PackedStringArray, _body: PackedByteArray) -> void:
	var tmp_path := game_dir.path_join(PCK_NAME + ".download")
	_http.queue_free()
	_http = null
	var got_size := 0
	if FileAccess.file_exists(tmp_path):
		var f := FileAccess.open(tmp_path, FileAccess.READ)
		if f != null:
			got_size = int(f.get_length())
			f.close()
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or got_size <= 0 or (pck_size > 0 and got_size != pck_size):
		DirAccess.remove_absolute(tmp_path)
		_fail(GameConfig.tr_keyed("Download failed (check internet) — press to retry.", "โหลดไม่สำเร็จ (เช็กเน็ต) กดเพื่อลองใหม่"))
		return
	install_and_restart()


## Writes the helper next to the exe, starts it hidden, and quits. The helper waits for this process to exit,
## keeps the old pck as .pck.old, moves the download in place and relaunches the game.
func install_and_restart() -> void:
	state = State.INSTALLING
	_bar.value = 100.0
	_label.text = GameConfig.tr_keyed("Installing — the game will restart…", "กำลังติดตั้ง เกมจะปิดแล้วเปิดใหม่เอง…")
	var helper := game_dir.path_join(HELPER_NAME)
	var f := FileAccess.open(helper, FileAccess.WRITE)
	if f == null:
		_fail(GameConfig.tr_keyed("Can't write the installer.", "เขียนตัวติดตั้งไม่ได้"))
		return
	f.store_string(helper_script())
	f.close()
	var args := PackedStringArray(["-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", helper,
		"-GamePid", str(OS.get_process_id()), "-GameDir", game_dir, "-ExeName", OS.get_executable_path().get_file()])
	if OS.has_environment("RCR_UPDATER_NO_RELAUNCH"):
		args.append("-NoRelaunch")
	var pid := OS.create_process("powershell.exe", args)
	if pid <= 0:
		_fail(GameConfig.tr_keyed("Can't start the installer.", "เปิดตัวติดตั้งไม่ได้"))
		return
	await get_tree().create_timer(0.6).timeout
	get_tree().quit()


static func helper_script() -> String:
	return """param([int]$GamePid, [string]$GameDir, [string]$ExeName, [switch]$NoRelaunch)
$ErrorActionPreference = 'Stop'
$pck = Join-Path $GameDir 'RealmChickenRoyale.pck'
$new = "$pck.download"
$old = "$pck.old"
$log = Join-Path $GameDir '_rcr_update.log'
try {
	try { Wait-Process -Id $GamePid -Timeout 60 -ErrorAction SilentlyContinue } catch {}
	Start-Sleep -Milliseconds 400
	if (-not (Test-Path -LiteralPath $new)) { throw 'download missing' }
	# The backup is only deleted while the live pck still exists, and a failed swap puts it back before retrying:
	# an antivirus holding the fresh download must never leave the folder without a playable pck.
	$done = $false
	for ($i = 0; -not $done; $i++) {
		try {
			if (Test-Path -LiteralPath $pck) {
				if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Force }
				Move-Item -LiteralPath $pck -Destination $old -Force
			}
			Move-Item -LiteralPath $new -Destination $pck -Force
			$done = $true
		} catch {
			$err = $_
			if ((-not (Test-Path -LiteralPath $pck)) -and (Test-Path -LiteralPath $old)) { Move-Item -LiteralPath $old -Destination $pck -Force -ErrorAction SilentlyContinue }
			if ($i -ge 59) { throw $err }
			Start-Sleep -Milliseconds 500
		}
	}
	"$(Get-Date -Format s) updated OK" | Out-File -LiteralPath $log -Append -Encoding utf8
} catch {
	if ((-not (Test-Path -LiteralPath $pck)) -and (Test-Path -LiteralPath $old)) { Move-Item -LiteralPath $old -Destination $pck -Force }
	"$(Get-Date -Format s) update FAILED: $_" | Out-File -LiteralPath $log -Append -Encoding utf8
}
if (-not $NoRelaunch) { Start-Process -FilePath (Join-Path $GameDir $ExeName) -WorkingDirectory $GameDir }
"""


func _fail(msg: String) -> void:
	state = State.FAILED
	_label.text = msg
	_button.disabled = false
	_button.text = GameConfig.tr_keyed("Retry", "ลองใหม่")
	_bar.visible = false
	_panel.visible = true
