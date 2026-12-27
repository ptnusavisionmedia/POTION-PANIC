extends Control
## Semua layar. Aturan main ada di logic/level_model.gd; di sini hanya tampilan.
const Data = preload("res://data/game_data.gd")
const T = preload("res://data/text.gd")
const Level = preload("res://logic/level_model.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")
const Save = preload("res://logic/save_data.gd")
const Audio = preload("res://scenes/audio.gd")
const Panggung = preload("res://scenes3d/panggung.gd")

const SIZE := Vector2(1280, 720)
const INK := Color("24162B")
const CREAM := Color("FFF4DC")
const NEWS := {
	1: "Ikuti petunjuk di atas meja.", 2: "Hati-hati: kuali bisa gosong!", 3: "Antrean bertambah jadi 3.",
	4: "Atur api, dan potong tulang di talenan.", 5: "Ujian Bab 1.",
	6: "Naga bersin api! Salah racik kini menimbulkan kekacauan.", 7: "Ramuan baru: Cahaya.",
	8: "Tiga bahan dan 4 antrean.", 9: "Ramuan baru: Raksasa.", 10: "Ujian Bab 2.",
	11: "Penyihir suka menukar isi rak.", 12: "Ramuan baru: Kilat.", 13: "Ramuan baru: Tak Terlihat.",
	14: "Ramuan baru: Napas Naga.", 15: "Malam terakhir festival!",
}
const CHAPTERS := ["Bab 1: Toko Pertama", "Bab 2: Pelanggan Ajaib", "Bab 3: Festival Bulan"]

var save_path: String = Save.SavePath
var save
var model
var audio: Node
var level_no := 1
var screen: Control
var stage: Node3D
var overlay: Control
var ui := {}  # nama -> node di layar aktif
var saved_result := false
var tutorial_on := false
var clock := 0.0


func _ready() -> void:
	get_tree().set_quit_on_go_back(false)
	if OS.has_feature("mobile"):
		Engine.max_fps = 60  # cukup mulus, HP tidak cepat panas dan baterai hemat
	set_anchors_preset(PRESET_FULL_RECT)
	save = Save.load_file(save_path)
	T.lang = save.settings.lang
	stage = Panggung.new()
	stage.main = self
	add_child(stage)
	audio = Audio.new()
	add_child(audio)
	audio.set_volumes(save.settings.sfx, save.settings.music)
	show_title()


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED:
			pause()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			go_back()
		NOTIFICATION_RESIZED:
			_center()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		go_back()


func go_back() -> void:
	if overlay != null:
		close_overlay()
	elif model != null:
		pause()
	elif ui.get("screen_name", "") == "title":
		get_tree().quit()
	elif ui.get("screen_name", "") in ["brief", "shop", "result"]:
		show_map()
	else:
		show_title()


# ---------------------------------------------------------------- pembantu

## Kanvas 1280x720 ditaruh di tengah area aman (menghindari notch).
func _center() -> void:
	if screen == null:
		return
	var area := Rect2(Vector2.ZERO, size)
	if OS.has_feature("mobile"):
		var win := Vector2(DisplayServer.window_get_size())
		var safe := Rect2(DisplayServer.get_display_safe_area())
		if win.x > 0 and safe.size.x > 0:
			var k := size / win
			area = Rect2(safe.position * k, safe.size * k).intersection(area)
	var zoom: float = minf(1.0, minf(area.size.x / SIZE.x, area.size.y / SIZE.y))
	screen.scale = Vector2(zoom, zoom)
	screen.position = (area.position + (area.size - SIZE * zoom) / 2.0).floor()


## Ganti model 3D yang ditampilkan node ini.
func _show(node: Control, file: String) -> void:
	node.set_meta("model", file)


func _new_screen(screen_name: String, bg: String = "bg_title", track: String = "menu") -> void:
	if screen:
		screen.queue_free()
	overlay = null
	model = null
	ui = {"screen_name": screen_name}
	stage.set_room(bg, screen_name != "play")
	audio.play_music(track)
	screen = Control.new()
	screen.size = SIZE
	add_child(screen)
	_center()


func _box(color: Color, border := 4) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.border_color = INK
	s.set_border_width_all(border)
	s.set_corner_radius_all(16)
	return s


func _paint(b: Button, color: Color) -> void:
	if b.has_meta("color") and b.get_meta("color") == color:
		return
	b.set_meta("color", color)
	var text_color := INK if color.get_luminance() > 0.5 else CREAM
	for state in ["normal", "hover", "focus"]:
		b.add_theme_stylebox_override(state, _box(color))
	b.add_theme_stylebox_override("pressed", _box(color.darkened(0.25)))
	b.add_theme_stylebox_override("disabled", _box(color.darkened(0.55)))
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(c, text_color)


func _button(parent: Control, rect: Rect2, text: String, color: Color, action: Callable, font := 22) -> Button:
	var b := Button.new()
	b.position = rect.position
	b.size = rect.size
	b.text = text
	b.focus_mode = FOCUS_NONE
	b.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS
	b.clip_text = true
	b.add_theme_font_size_override("font_size", font)
	_paint(b, color)
	b.pressed.connect(audio.play.bind("tap"))
	b.pressed.connect(action)
	b.self_modulate.a = 0.0
	parent.add_child(b)
	if color.a > 0.0:
		stage.slab(b)
	return b


func _label(parent: Control, rect: Rect2, text: String, font := 24, center := true) -> Label:
	var l := Label.new()
	l.position = rect.position
	l.size = rect.size
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = MOUSE_FILTER_IGNORE
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	if center:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", font)
	l.add_theme_color_override("font_color", CREAM)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 6)
	l.self_modulate.a = 0.0
	parent.add_child(l)
	stage.text(l)
	return l


## Tempat sebuah model 3D. mode "ui" menempel di layar, "y" berdiri di meja, "z" di belakang meja layan.
func _image(parent: Control, rect: Rect2, file: String = "", mode := "ui", plane := 0.0, unit := 1.15) -> Control:
	var pic := Control.new()
	pic.mouse_filter = MOUSE_FILTER_IGNORE
	pic.position = rect.position
	pic.size = rect.size
	pic.set_meta("model", file)
	pic.set_meta("sway", 0.35 if mode == "ui" else 0.0)
	parent.add_child(pic)
	stage.model(pic, mode, plane, Vector2(0.5, 0.92), unit)
	return pic


func _panel(parent: Control, rect: Rect2, color: Color, kind := "panel") -> Panel:
	var p := Panel.new()
	p.position = rect.position
	p.size = rect.size
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.set_meta("color", color)
	p.set_meta("ui", kind)
	p.self_modulate.a = 0.0
	parent.add_child(p)
	stage.slab(p)
	return p


func _bar(parent: Control, rect: Rect2) -> ProgressBar:
	var p := ProgressBar.new()
	p.position = rect.position
	p.size = rect.size
	p.show_percentage = false
	p.max_value = 1.0
	p.step = 0.0
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.add_theme_stylebox_override("background", _box(INK, 2))
	p.add_theme_stylebox_override("fill", _box(Color("8ED16A"), 2))
	p.self_modulate.a = 0.0
	parent.add_child(p)
	stage.bar(p)
	return p


## Ikon 3D diam di tengah titik "center", sebesar "size" piksel.
func _icon(parent: Control, center: Vector2, size: float, id: String) -> Control:
	var pic := _image(parent, Rect2(center - Vector2(size, size) / 2.0, Vector2(size, size)), id, "ui", 0.0, 1.1)
	pic.set_meta("sway", 0.0)
	return pic


## Tiga bintang 3D; yang belum didapat berwarna gelap.
func _star_row(parent: Control, center: Vector2, size: float, got: int) -> Array:
	var row: Array = []
	for i in 3:
		row.append(_icon(parent, center + Vector2((i - 1) * size * 1.08, 0), size, "ico_star" if i < got else "ico_star_empty"))
	return row

func _fx(kind: String, center: Vector2, side: float) -> void:
	if screen:
		stage.burst(kind, screen.get_global_transform() * center, side)


func _vibrate() -> void:
	if save.settings.vibrate and OS.has_feature("mobile"):
		Input.vibrate_handheld(150)


# ---------------------------------------------------------------- menu

func show_title() -> void:
	_new_screen("title")
	_image(screen, Rect2(140, 40, 1000, 180), "logo", "ui", 0.0, 1.95).set_meta("sway", 0.06)
	_label(screen, Rect2(0, 230, 1280, 50), T.t("Toko ramuan yang selalu nyaris meledak"), 28)
	_image(screen, Rect2(130, 300, 300, 290), "cauldron_brewing", "ui", 0.0, 2.3)
	_image(screen, Rect2(850, 290, 300, 340), "customer_witch_idle", "ui", 0.0, 3.6)
	_image(screen, Rect2(1010, 310, 260, 320), "customer_goblin_idle", "ui", 0.0, 3.6)
	ui["play"] = _button(screen, Rect2(490, 340, 300, 120), T.t("MAIN"), Color("FFC02E"), show_map, 48)
	ui["settings"] = _button(screen, Rect2(490, 490, 300, 96), T.t("Pengaturan"), Color("7B68F5"), show_settings, 30)


func show_map() -> void:
	_new_screen("map")
	_label(screen, Rect2(0, 8, 1280, 60), T.t("Peta Level"), 44)
	_icon(screen, Vector2(958, 40), 42, "coin")
	_label(screen, Rect2(984, 16, 130, 48), str(save.coins), 30, false)
	_icon(screen, Vector2(1140, 40), 42, "ico_star")
	_label(screen, Rect2(1168, 16, 100, 48), str(save.total_stars()), 30, false)
	_button(screen, Rect2(16, 12, 150, 96), T.t("Kembali"), Color("7B68F5"), show_title)
	ui["shop"] = _button(screen, Rect2(182, 12, 190, 96), T.t("Bengkel"), Color("FFC02E"), show_shop, 28)
	for n in range(1, 16):
		var chapter := (n - 1) / 5
		var pos := Vector2(190 + ((n - 1) % 5) * 190, 150 + chapter * 188)
		if (n - 1) % 5 == 0:
			_label(screen, Rect2(190, pos.y - 34, 900, 30), T.t(CHAPTERS[chapter]), 24, false)
		var open: bool = save.unlocked(n)
		var text := "%d\n " % n
		if not open:
			var need: int = (16 if n > 10 else (7 if n > 5 else 0)) - save.total_stars()
			text = "%d\n%s" % [n, T.t("butuh %d ★ lagi") % need if need > 0 and (n - 1) in save.cleared else T.t("terkunci")]
		var b := _button(screen, Rect2(pos, Vector2(140, 140)), text, Color("22D6CE"), show_brief.bind(n), 30 if open else 18)
		b.disabled = not open
		ui["level%d" % n] = b
		if open:
			_star_row(b, Vector2(70, 106), 34, save.stars.get(n, 0))
		else:
			_icon(b, Vector2(116, 26), 40, "ico_lock")


func _recipe_line(id: String, level: int) -> String:
	var r: Dictionary = Data.RECIPES[id]
	var parts: Array = r.items.map(_item_name)
	var heat := "  " + T.t("(api %s)") % T.t("besar" if r.heat == "high" else "kecil") if level >= 4 else ""
	return "%s = %s%s" % [T.t(r.name), " + ".join(parts), heat]


func show_brief(n: int) -> void:
	level_no = n
	_new_screen("brief", "bg_shop_ch%d" % ((n - 1) / 5 + 1))
	var probe = Level.new()
	probe.setup(n, {})
	_label(screen, Rect2(0, 30, 1280, 80), "Level %d" % n, 56)
	var row := 0
	for id in Data.RECIPES:
		if Data.level(n).orders.has(id):
			var y := 130 + row * 46
			_image(screen, Rect2(190, y, 33, 44), "potion_" + id)
			_label(screen, Rect2(240, y, 960, 44), _recipe_line(id, n), 26, false)
			row += 1
	_label(screen, Rect2(0, 450, 1280, 50), T.t(NEWS[n]), 26)
	for s in 3:
		var x := 340.0 + s * 250.0
		for k in s + 1:
			_icon(screen, Vector2(x + k * 34.0, 525), 34, "ico_star")
		_label(screen, Rect2(x + (s + 1) * 34.0, 500, 110, 50), str(probe.target(s + 1)), 30, false)
	_button(screen, Rect2(310, 580, 280, 110), T.t("Kembali"), Color("7B68F5"), show_map, 30)
	ui["start"] = _button(screen, Rect2(690, 580, 280, 110), T.t("Buka Toko"), Color("FFC02E"), start_level.bind(n), 34)


# ---------------------------------------------------------------- bengkel

func show_shop() -> void:
	_new_screen("shop")
	_label(screen, Rect2(0, 8, 1280, 70), T.t("Bengkel"), 44)
	_label(screen, Rect2(860, 16, 400, 48), "%s %d" % [T.t("Koin"), save.coins], 30)
	_button(screen, Rect2(16, 12, 150, 96), T.t("Kembali"), Color("7B68F5"), show_map)
	var k := 0
	for id in Data.UPGRADE_INFO:
		var info: Dictionary = Data.UPGRADE_INFO[id]
		var pos := Vector2(30 + (k % 2) * 625, 125 + (k / 2) * 145)
		var card := _panel(screen, Rect2(pos, Vector2(595, 132)), Color("472C96"))
		_image(card, Rect2(12, 18, 96, 96), "icon_up_" + id)
		var tier: int = save.upgrades.get(id, 0)
		_label(card, Rect2(120, 12, 300, 40), "%s  %d/%d" % [T.t(info.name), tier, info.prices.size()], 24, false)
		_label(card, Rect2(120, 58, 300, 60), T.t(info.desc), 18, false)
		var price: int = save.price_of(id)
		var locked: bool = save.reached() < info.unlock
		var text: String = T.t("MAKS") if price < 0 else "%s\n%d" % [T.t("Beli"), price]
		if locked:
			text = T.t("buka di level %d") % info.unlock
		var b := _button(card, Rect2(425, 18, 155, 96), text, Color("FFC02E"), _confirm_buy.bind(id), 16 if locked else 24)
		b.disabled = price < 0 or locked or save.coins < price
		ui["buy_" + id] = b
		k += 1


func _confirm_buy(id: String) -> void:
	var page := _new_overlay(T.t("Bengkel"))
	_label(page, Rect2(140, 230, 1000, 100), T.t("Beli %s seharga %d koin?") % [T.t(Data.UPGRADE_INFO[id].name), save.price_of(id)], 32)
	_button(page, Rect2(310, 400, 280, 110), T.t("Batal"), Color("7B68F5"), close_overlay, 32)
	ui["confirm"] = _button(page, Rect2(690, 400, 280, 110), T.t("Beli"), Color("FFC02E"), _buy.bind(id), 34)


func _buy(id: String) -> void:
	if save.buy(id):
		audio.play("buy")
		save.save_file(save_path)
	show_shop()


# ---------------------------------------------------------------- pengaturan

func show_settings() -> void:
	_new_screen("settings")
	_label(screen, Rect2(0, 20, 1280, 80), T.t("Pengaturan"), 48)
	_button(screen, Rect2(16, 12, 150, 96), T.t("Kembali"), Color("7B68F5"), show_title)
	var rows := [["Musik", "music"], ["Efek", "sfx"]]
	for i in rows.size():
		var y := 140 + i * 110
		var key: String = rows[i][1]
		_label(screen, Rect2(280, y, 240, 96), T.t(rows[i][0]), 30, false)
		_button(screen, Rect2(540, y, 96, 96), "−", Color("7B68F5"), _volume.bind(key, -0.2), 40)
		_label(screen, Rect2(650, y, 180, 96), "%d%%" % roundi(save.settings[key] * 100), 30)
		_button(screen, Rect2(844, y, 96, 96), "+", Color("7B68F5"), _volume.bind(key, 0.2), 40)
	_label(screen, Rect2(280, 360, 240, 96), T.t("Getar"), 30, false)
	_button(screen, Rect2(540, 360, 400, 96), "ON" if save.settings.vibrate else "OFF", Color("22D6CE"), _toggle_vibrate, 30)
	_label(screen, Rect2(280, 470, 240, 96), T.t("Bahasa"), 30, false)
	ui["lang"] = _button(screen, Rect2(540, 470, 400, 96), "Indonesia" if T.lang == "id" else "English", Color("22D6CE"), _toggle_lang, 30)
	_button(screen, Rect2(490, 600, 300, 96), T.t("Hapus progres"), Color("FF4568"), _confirm_reset, 26)


func _volume(key: String, step: float) -> void:
	save.settings[key] = clampf(snappedf(save.settings[key] + step, 0.2), 0.0, 1.0)
	audio.set_volumes(save.settings.sfx, save.settings.music)
	_settings_changed()


func _toggle_vibrate() -> void:
	save.settings.vibrate = not save.settings.vibrate
	_settings_changed()


func _toggle_lang() -> void:
	T.lang = "en" if T.lang == "id" else "id"
	save.settings.lang = T.lang
	_settings_changed()


func _settings_changed() -> void:
	save.save_file(save_path)
	show_settings()


func _confirm_reset() -> void:
	var page := _new_overlay(T.t("Hapus progres"))
	_label(page, Rect2(140, 230, 1000, 100), T.t("Hapus semua koin, bintang, dan upgrade?"), 32)
	_button(page, Rect2(310, 400, 280, 110), T.t("Batal"), Color("7B68F5"), close_overlay, 32)
	_button(page, Rect2(690, 400, 280, 110), T.t("Ya, hapus"), Color("FF4568"), _reset, 30)


func _reset() -> void:
	save.reset()
	_settings_changed()


# ---------------------------------------------------------------- bermain

func start_level(n: int) -> void:
	level_no = n
	_new_screen("play", "bg_shop_ch%d" % ((n - 1) / 5 + 1), "festival" if n > 10 else "shop")
	saved_result = false
	model = Level.new()
	model.setup(n, save.upgrades)
	tutorial_on = model.tutorial

	ui["customers"] = []
	var count: int = model.slots.size()
	for i in count:
		var x: float = 640.0 - count * 130.0 + i * 260.0
		var root := _button(screen, Rect2(x + 8, 70, 244, 320), "", Color(0, 0, 0, 0), _tap_customer.bind(i))
		for state in ["normal", "hover", "focus", "pressed"]:
			root.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		var pic := _image(root, Rect2(22, -7, 200, 320), "", "z", -2.9, 4.6)
		ui.customers.append({"button": root, "pic": pic})
	for i in count:
		var w: Dictionary = ui.customers[i]
		var x: float = w.button.position.x
		var bubble := _panel(screen, Rect2(x + 2, 66, 240, 62), Color("35207A"))
		w["bubble"] = bubble
		w["icon"] = _image(bubble, Rect2(6, 6, 38, 50))
		w["order"] = _label(bubble, Rect2(48, 4, 188, 54), "", 20)
		w["who"] = _label(screen, Rect2(x, 356, 244, 28), "", 20)
		w["bar"] = _bar(screen, Rect2(x + 22, 386, 200, 16))

	_panel(screen, Rect2(10, 6, 250, 52), Color("A8502E"), "sign")
	_panel(screen, Rect2(430, 4, 420, 56), Color("A8502E"), "sign")
	_panel(screen, Rect2(950, 6, 180, 52), Color("A8502E"), "sign")
	_icon(screen, Vector2(46, 32), 40, "ico_angry")
	ui["angry"] = _label(screen, Rect2(72, 4, 200, 56), "", 26, false)
	_icon(screen, Vector2(466, 32), 40, "coin")
	ui["score"] = _label(screen, Rect2(444, 4, 270, 56), "", 28)
	ui["stars"] = _star_row(screen, Vector2(774, 32), 34, 0)
	_icon(screen, Vector2(982, 32), 38, "ico_hourglass")
	ui["time"] = _label(screen, Rect2(990, 4, 140, 56), "", 28)
	_button(screen, Rect2(1164, 4, 104, 96), "", Color("7B68F5"), pause, 34).set_meta("icon", "ico_pause")
	ui["hint"] = _label(screen, Rect2(0, 416, 1140, 32), "", 22)

	ui["ingredients"] = {}
	var k := 0
	for id in model.shelf:
		var info: Dictionary = Data.INGREDIENTS[id]
		var open: bool = model.ingredient_unlocked(id)
		var b := _button(screen, Rect2(_shelf_pos(k), Vector2(96, 96)), "", Color(0, 0, 0, 0), _add.bind(id), 24)
		for state in ["normal", "hover", "focus", "pressed", "disabled"]:
			b.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		b.disabled = not open
		_image(b, Rect2(0, 0, 96, 96), "crate_ing_" + id if open else "crate_locked", "y", 0.0, 1.45)
		_label(b, Rect2(-4, 74, 104, 24), T.t(info.name) if open else "?", 16)
		ui.ingredients[id] = b
		k += 1
	var board := _button(screen, Rect2(540, 440, 112, 176), "", Color(0, 0, 0, 0), _tap_board, 20)
	_clear_style(board)
	_image(board, Rect2(0, 20, 112, 110), "prop_board", "y", 0.0, 1.5)
	ui["board"] = board
	ui["board_item"] = _image(board, Rect2(22, 16, 68, 80), "", "y", 0.18, 1.3)
	ui["board_text"] = _label(board, Rect2(0, 128, 112, 48), "", 18)

	ui["cauldrons"] = []
	for i in model.cauldrons.size():
		var b := _button(screen, Rect2(668 + i * 158, 440, 150, 172), "", Color(0, 0, 0, 0), _tap_cauldron.bind(i), 20)
		_clear_style(b)
		var ring := _panel(b, Rect2(20, 142, 110, 14), Color("FFC02E"), "bar_fill")
		var pic := _image(b, Rect2(8, 6, 134, 150), "cauldron_empty", "y", 0.0, 2.5)
		var items: Array = []
		for j in 3:
			items.append(_image(b, Rect2(16 + j * 40, -10, 38, 46)))
		ui.cauldrons.append({"button": b, "ring": ring, "pic": pic, "items": items, "text": _label(b, Rect2(-4, 92, 158, 50), "", 18), "bar": _bar(b, Rect2(14, 158, 122, 12))})
	ui["heat"] = _button(screen, Rect2(668, 620, 150, 96), "", Color("7B68F5"), _call_model.bind("toggle_heat", "heat"))
	ui["heat"].visible = n >= 4
	ui["stir"] = _button(screen, Rect2(826, 620, 150, 96), T.t("ADUK"), Color("FFC02E"), _call_model.bind("stir", "stir"), 30)
	ui["empty"] = _button(screen, Rect2(984, 620, 150, 96), T.t("Kosongkan"), Color("7B68F5"), _call_model.bind("empty_cauldron", "empty"))

	var hand := _button(screen, Rect2(1150, 404, 116, 112), "", Color("4A3A6A"), func(): pass, 16)
	ui["hand"] = hand
	ui["hand_pic"] = _image(hand, Rect2(30, 8, 56, 64))
	ui["hand_text"] = _label(hand, Rect2(0, 72, 116, 38), "", 15)
	var bin := _button(screen, Rect2(1150, 522, 116, 96), "", Color("6B6B5A"), _call_model.bind("discard", "bin"))
	_image(bin, Rect2(28, 8, 60, 54), "prop_bin", "ui", 0.0, 1.1)
	_label(bin, Rect2(0, 62, 116, 30), T.t("Tong"), 18)
	var book := _button(screen, Rect2(1150, 624, 116, 92), "", Color("9A633F"), show_book)
	_image(book, Rect2(32, 8, 52, 50), "prop_recipebook")
	_label(book, Rect2(0, 58, 116, 30), T.t("Buku"), 18)
	ui["smoke_fx"] = []
	for i in 3:
		var cloud := _image(screen, Rect2(30 + i * 165, 430, 230, 190), "smokecloud", "ui", 0.0, 1.6)
		cloud.visible = false
		ui.smoke_fx.append(cloud)
	ui["smoke"] = _button(screen, Rect2(514, 624, 144, 92), "", Color("FF4568"), _tap_smoke, 24)
	ui["skip"] = _button(screen, Rect2(514, 624, 144, 92), T.t("Lewati"), Color("7B68F5"), _skip_tutorial, 24)
	_refresh()


func _shelf_pos(k: int) -> Vector2:
	return Vector2(12 + (k % 5) * 104, 440 + (k / 5) * 104)


func _skip_tutorial() -> void:
	tutorial_on = false
	model.tutorial = false


## Selama tutorial hanya ketukan yang ditunjuk yang diterima.
func _tutorial_target() -> String:
	if not tutorial_on or model.number != 1 or not model.tutorial:
		return ""
	if model.waiting().is_empty():
		return "wait"
	var c = model.cauldrons[0]
	if model.held == "r01":
		return "customer"
	if model.held != "":
		return "bin"
	if c.state == Cauldron.BREWING:
		return "wait"
	if c.state == Cauldron.READY:
		return "cauldron"
	if model.focus_slot < 0 and c.items.is_empty():
		return "customer"
	for need in ["mushroom", "mint"]:
		if not need in c.items:
			return need
	return "stir" if c.items.size() == 2 else "empty"


func _allowed(key: String) -> bool:
	var want := _tutorial_target()
	return model != null and overlay == null and (want == "" or want == key)


func _tap_customer(i: int) -> void:
	if _allowed("customer"):
		if model.tap_customer(i) == "served":
			var x: float = ui.customers[i].button.position.x + 122
			_fx("coin", Vector2(x, 230), 150)
			_fx("heart", Vector2(x, 160), 110)
		_refresh()


func _add(id: String) -> void:
	if _allowed(id):
		if model.add_ingredient(id) and not Data.INGREDIENTS[id].get("chop", false):
			_fx("splash", ui.cauldrons[model.selected].button.position + Vector2(75, 40), 130)
		_refresh()


func _tap_board() -> void:
	if _allowed("board"):
		model.tap_board()
		_refresh()


func _tap_cauldron(i: int) -> void:
	if _allowed("cauldron"):
		model.tap_cauldron(i)
		_refresh()


func _call_model(method: String, key: String) -> void:
	if _allowed(key):
		model.call(method)
		_refresh()


func _tap_smoke() -> void:
	if model and overlay == null:
		model.tap_smoke()
		_refresh()


func _process(delta: float) -> void:
	if model == null or (overlay != null and not overlay.has_meta("live")):
		return
	clock += delta
	model.tick(delta)
	for e in model.events:
		audio.play(e)
		match e:
			"burned":
				_vibrate()
				for i in model.cauldrons.size():
					if model.cauldrons[i].state == Cauldron.DIRTY:
						_fx("explosion", ui.cauldrons[i].button.position + Vector2(75, 70), 260)
			"ready":
				for i in model.cauldrons.size():
					if model.cauldrons[i].state == Cauldron.READY:
						_fx("sparkle", ui.cauldrons[i].button.position + Vector2(75, 60), 170)
			"sneeze":
				_fx("sneeze", Vector2(640, 250), 240)
			"frog":
				_fx("transform", Vector2(270, 540), 280)
	model.events.clear()
	if model.finished:
		show_result()
	else:
		_refresh()


func _item_name(id: String) -> String:
	if id == "bone_chopped":
		return T.t("Tulang potong")
	return T.t(Data.INGREDIENTS[id].name)


func _refresh() -> void:
	ui.angry.text = "%s %d/%d" % [T.t("Marah"), model.angry, Data.MAX_ANGRY]
	ui.score.text = "%d / %d" % [model.score, model.target(1)]
	for i in 3:
		_show(ui.stars[i], "ico_star" if i < model.star_count() else "ico_star_empty")
	ui.time.text = str(ceili(model.time_left))
	_refresh_customers()
	_refresh_cauldrons()
	_refresh_shelf()
	_refresh_side()


func _refresh_customers() -> void:
	for i in model.slots.size():
		var w: Dictionary = ui.customers[i]
		var c = model.slots[i]
		for key in ["button", "bubble", "who", "bar"]:
			w[key].visible = c != null
		if c == null:
			continue
		var info: Dictionary = Data.CUSTOMERS[c.type]
		var mood: String = {"happy": "happy", "angry": "angry"}.get(c.state, "idle")
		_show(w.pic, "customer_%s_%s" % [c.type, "walk" if c.state == "arriving" else mood])
		# geser masuk dan keluar; gerak badan sudah ada di animasi model
		var slide := 0.0
		if c.state == "arriving":
			slide = -c.t / Level.ARRIVE_TIME * 140.0
		w.pic.position = Vector2(22 + slide, -7)
		w.who.text = T.t(info.name)
		var recipe: Dictionary = Data.RECIPES[c.recipe]
		w.order.text = T.t(recipe.name) if c.revealed else "???"
		_show(w.icon, "potion_" + c.recipe if c.revealed else "")
		w.order.add_theme_color_override("font_color", Color(recipe.color) if c.revealed else CREAM)
		var ratio: float = c.left / c.max
		w.bar.value = ratio
		w.bar.modulate = Color.WHITE if ratio > 0.6 else (Color("FFE45C") if ratio >= 0.3 else Color("FF6B6B"))


func _refresh_cauldrons() -> void:
	for i in model.cauldrons.size():
		var c = model.cauldrons[i]
		var w: Dictionary = ui.cauldrons[i]
		var text := ""
		var progress := -1.0
		var pic := "cauldron_empty"
		match c.state:
			Cauldron.FILLED:
				pic = "cauldron_filled"
			Cauldron.BREWING:
				pic = "cauldron_brewing"
				text = T.t("Merebus...")
				progress = 1.0 - c.time_left / c.brew_time
			Cauldron.READY:
				var good: bool = c.result != Cauldron.FAIL
				var hurry: bool = level_no >= 2 and c.time_left <= 3.0
				pic = "cauldron_warning" if hurry else "cauldron_ready"
				text = T.t("MATANG!") + "\n" + T.t(Data.RECIPES[c.result].name if good else "Gagal")
			Cauldron.DIRTY:
				pic = "cauldron_dirty"
				text = "%s  %d×" % [T.t("GOSONG"), model.wipes_needed() - c.wipes]
		if c.on_fire > 0.0:
			pic = "cauldron_onfire"
			text = "%s  %d×" % [T.t("TERBAKAR"), model.wipes_needed() - c.fire_taps]
		w.ring.visible = i == model.selected and model.cauldrons.size() > 1
		var recipe: String = c.result if c.state in [Cauldron.BREWING, Cauldron.READY] else ""
		var liquid := Color("22D6CE")
		if Data.RECIPES.has(recipe):
			liquid = Color(Data.RECIPES[recipe].color)
		elif recipe == Cauldron.FAIL:
			liquid = Color("77716A")
		w.pic.set_meta("liquid", liquid)
		_show(w.pic, pic)
		for j in 3:
			var has: bool = c.state == Cauldron.FILLED and j < c.items.size()
			_show(w.items[j], "ing_" + c.items[j] if has else "")
		w.text.text = text
		w.bar.visible = progress >= 0.0
		w.bar.value = progress


func _refresh_shelf() -> void:
	# bahan yang diminta: Buku Resep Pintar
	var wanted: Array = []
	if model.upgrades.get("book", 0) > 0 and model.focus_slot >= 0 and model.slots[model.focus_slot] != null:
		wanted = Data.RECIPES[model.slots[model.focus_slot].recipe].items
	var target := _tutorial_target()
	var blink := 0.55 + 0.45 * absf(sin(clock * 6.0))
	for k in model.shelf.size():
		var id: String = model.shelf[k]
		var b: Button = ui.ingredients[id]
		b.position = b.position.lerp(_shelf_pos(k), 0.25)
		var lit: bool = id == target or id in wanted or (id == "bone" and "bone_chopped" in wanted)
		b.modulate = Color(1.3, 1.3, 0.7, 1.0) * Color(blink, blink, blink, 1.0) if lit else (Color("9BE07A") if model.frog > 0.0 else Color.WHITE)


func _refresh_side() -> void:
	var sel = model.cauldrons[model.selected]
	ui.heat.text = T.t("Api BESAR" if sel.heat == "high" else "Api kecil")
	_show(ui.board_item, "ing_" + model.board if model.board != "" else "")
	if model.board == "":
		ui.board_text.text = T.t("Talenan")
	elif model.board == "bone":
		ui.board_text.text = T.t("ketuk %d×") % maxi(1, model.chops_needed() - model.chops)
	else:
		ui.board_text.text = T.t("Potongan siap")
	var good: bool = model.held != "" and model.held != Cauldron.FAIL
	_show(ui.hand_pic, "" if model.held == "" else "potion_" + (model.held if good else "failed"))
	ui.hand_text.text = T.t("Tangan kosong") if model.held == "" else T.t(Data.RECIPES[model.held].name if good else "Gagal")

	var smoking: bool = model.smoke > 0.0
	ui.smoke.visible = smoking
	ui.smoke.text = T.t("Usir asap (%d)").replace(" (", "\n(") % maxi(0, model.wipes_needed() - model.smoke_taps)
	for cloud in ui.smoke_fx:
		cloud.visible = smoking
	var target := _tutorial_target()
	ui.skip.visible = target != ""
	var buttons := {"stir": ui.stir, "empty": ui.empty}
	var blink := 0.6 + 0.4 * absf(sin(clock * 6.0))
	for key in ["stir", "empty"]:
		buttons[key].modulate = Color(blink, blink, blink) if key == target else Color.WHITE
	ui.cauldrons[0].button.modulate = Color(blink, blink, blink) if target == "cauldron" else Color.WHITE
	ui.customers[maxi(0, _first_waiting())].pic.modulate = Color(blink, blink, blink) if target == "customer" else Color.WHITE
	ui.hint.text = _hint(target)


func _first_waiting() -> int:
	var w: Array = model.waiting()
	return -1 if w.is_empty() else w[0]


func _hint(target: String) -> String:
	var lines := {
		"wait": "Tunggu pelanggan datang..." if model.waiting().is_empty() else "Tunggu sampai matang...",
		"mushroom": "Ketuk Jamur.", "mint": "Ketuk Mint.", "stir": "Ketuk ADUK.",
		"cauldron": "Ketuk kuali untuk membotolkan.", "bin": "Tong", "empty": "Kosongkan",
		"customer": "Ketuk pelanggan untuk menyerahkan ramuan." if model.held != "" else "Ketuk pelanggan itu.",
	}
	if target != "":
		return T.t(lines[target])
	if model.frog > 0.0:
		return T.t("Kamu jadi kodok!")
	for s in model.slots:
		if s != null and not s.revealed and s.state == "waiting":
			return T.t("Ketuk pesanan hantu")
	return ""


# ---------------------------------------------------------------- jeda, buku, hasil

func _clear_style(b: Button) -> void:
	for state in ["normal", "hover", "focus", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, StyleBoxEmpty.new())


func _new_overlay(title: String) -> Control:
	close_overlay()
	overlay = ColorRect.new()
	overlay.color = Color(0.1, 0.06, 0.15, 0.93)
	overlay.position = Vector2(-640, -360)
	overlay.size = SIZE * 2
	overlay.self_modulate.a = 0.0
	screen.add_child(overlay)
	stage.dim(overlay)
	var page := Control.new()
	page.position = Vector2(640, 360)
	overlay.add_child(page)
	_label(page, Rect2(0, 30, 1280, 90), title, 52)
	return page


func close_overlay() -> void:
	if overlay:
		overlay.queue_free()
		overlay = null


func pause() -> void:
	if model == null or model.finished or (overlay != null and not overlay.has_meta("live")):
		return
	var page := _new_overlay(T.t("Jeda"))
	_button(page, Rect2(490, 200, 300, 110), T.t("Lanjut"), Color("FFC02E"), close_overlay, 34)
	_button(page, Rect2(490, 330, 300, 110), T.t("Ulang"), Color("22D6CE"), start_level.bind(level_no), 34)
	_button(page, Rect2(490, 460, 300, 110), T.t("Keluar"), Color("7B68F5"), show_map, 34)


## Buku resep: waktu tetap berjalan.
func show_book() -> void:
	if model == null or overlay != null or _tutorial_target() != "":
		return
	var page := _new_overlay(T.t("Buku Resep"))
	overlay.set_meta("live", true)
	var row := 0
	for id in Data.RECIPES:
		if Data.RECIPES[id].unlock <= level_no:
			var y := 120 + row * 37
			_image(page, Rect2(180, y, 27, 36), "potion_" + id)
			_label(page, Rect2(220, y, 1000, 36), _recipe_line(id, level_no), 22, false)
			row += 1
	_button(page, Rect2(490, 600, 300, 100), T.t("Tutup"), Color("FFC02E"), close_overlay, 34)


func show_result() -> void:
	if saved_result:
		return
	saved_result = true
	var won: bool = model.won()
	var got: int = model.star_count()
	var score: int = model.score
	var need: int = model.target(1)
	var gain: Dictionary = save.apply_result(level_no, won, score, got)
	save.save_file(save_path)
	var n := level_no
	_new_screen("result", "bg_shop_ch%d" % ((n - 1) / 5 + 1))
	audio.play("win" if won else "lose")
	_label(screen, Rect2(0, 90, 1280, 100), T.t("Level Selesai!" if won else "Gagal"), 72)
	_star_row(screen, Vector2(640, 262), 104, got)
	_label(screen, Rect2(0, 320, 1280, 140), "%s\n%s" % [T.t("Penjualan %d (target %d)") % [score, need], T.t("Koin didapat %d") % gain.coins], 34)
	_button(screen, Rect2(90, 520, 250, 110), T.t("Peta"), Color("7B68F5"), show_map, 32)
	_button(screen, Rect2(370, 520, 250, 110), T.t("Ulang"), Color("22D6CE"), start_level.bind(n), 32)
	_button(screen, Rect2(650, 520, 250, 110), T.t("Bengkel"), Color("9A633F"), show_shop, 32)
	if n < 15 and save.unlocked(n + 1):
		_button(screen, Rect2(930, 520, 250, 110), T.t("Lanjut"), Color("FFC02E"), show_brief.bind(n + 1), 32)
	if won:
		_fx("confetti", Vector2(640, 200), 520)
