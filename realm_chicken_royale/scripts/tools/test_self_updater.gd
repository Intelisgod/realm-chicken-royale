extends SceneTree
## Self-updater test. Logic cases offline, then (RCR_SU_NET=1) a real GitHub check and a real download of the current
## release zip (stand-in for the pck) into %TEMP%/rcr_su_test, followed by the hidden swap helper (no relaunch).
## Prints SU lines; the swap result is checked afterwards from the shell.

var fails := 0


func _ok(c: bool, msg: String) -> void:
	print("SU %s %s" % ["PASS" if c else "FAIL", msg])
	if not c:
		fails += 1


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(600.0).timeout.connect(func(): printerr("SU watchdog"); quit(2))
	var SU: GDScript = load("res://scripts/ui/self_updater.gd")
	_ok(SU.is_newer("v2026.12.22", "2026.12.21c"), "newer date wins")
	_ok(SU.is_newer("v2026.12.21d", "2026.12.21c"), "newer letter wins")
	_ok(not SU.is_newer("v2026.12.21b", "2026.12.21c"), "older tag ignored")
	_ok(not SU.is_newer("v" + SU.BUILD_VERSION, SU.BUILD_VERSION), "same tag ignored")
	_ok(not SU.is_release_install(), "dev/silent run never self-updates")

	var su = SU.new()
	root.add_child(su)
	await process_frame
	su.apply_release_info({"tag_name": "v2026.12.20", "assets": []})
	_ok(su.state == SU.State.IDLE and not su._panel.visible, "old release -> no button")
	su.apply_release_info({"tag_name": "v2099.01.01", "body": "", "assets": [{"name": "RealmChickenRoyale.pck", "size": 205000000, "browser_download_url": "https://x/y.pck"}]})
	_ok(su.state == SU.State.AVAILABLE and su._panel.visible and su.pck_size == 205000000, "new release with pck -> update button (%s)" % su._label.text)
	su.apply_release_info({"tag_name": "v2099.01.01", "body": "", "assets": [{"name": "RealmChickenRoyale_Windows.zip", "size": 1, "browser_download_url": "https://x/z.zip"}]})
	_ok(su.state == SU.State.NEED_ZIP, "new release without pck -> open download page")
	su.apply_release_info({"tag_name": "v2099.01.01", "body": "fix [exe-update]", "assets": [{"name": "RealmChickenRoyale.pck", "size": 5, "browser_download_url": "https://x/y.pck"}]})
	_ok(su.state == SU.State.NEED_ZIP, "[exe-update] -> open download page")

	if OS.get_environment("RCR_SU_NET") == "1":
		# Real GitHub API check
		su.check_for_update()
		var t0 := Time.get_ticks_msec()
		while su.state == SU.State.CHECKING and Time.get_ticks_msec() - t0 < 20000:
			await process_frame
		print("SU INFO github latest=%s state=%d" % [su.latest_tag, su.state])
		_ok(su.latest_tag.begins_with("v"), "GitHub latest release reachable (tag %s)" % su.latest_tag)
		# Real download: use the current release zip as the payload, into a temp game dir
		var dir := OS.get_temp_dir().path_join("rcr_su_test")
		su.game_dir = dir
		su.pck_url = "https://github.com/%s/releases/latest/download/RealmChickenRoyale_Windows.zip" % SU.REPO
		su.pck_size = int(OS.get_environment("RCR_SU_SIZE"))
		su.state = SU.State.AVAILABLE
		print("SU INFO downloading %d bytes into %s" % [su.pck_size, dir])
		su.start_download()
		var last_pct := -10
		while su.state == SU.State.DOWNLOADING:
			await process_frame
			if int(su._bar.value) >= last_pct + 25:
				last_pct = int(su._bar.value)
				print("SU INFO progress %d%% (%s)" % [last_pct, su._label.text])
		_ok(su.state == SU.State.INSTALLING, "download finished and size verified -> installing (state=%d, %s)" % [su.state, su._label.text])
		print("SU_DONE fails=%d (helper running, game quitting)" % fails)
		return  # install_and_restart() quits the tree
	print("SU_DONE fails=%d" % fails)
	quit(0)
