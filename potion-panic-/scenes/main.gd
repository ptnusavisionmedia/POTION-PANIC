extends Control
## Semua layar. Aturan main ada di logic/level_model.gd; di sini hanya tampilan.
const Data = preload("res://data/game_data.gd")
const T = preload("res://data/text.gd")
const Level = preload("res://logic/level_model.gd")
const Guide = preload("res://logic/guide.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")
const Save = preload("res://logic/save_data.gd")
const Audio = preload("res://scenes/audio.gd")
const Panggung = preload("res://scenes3d/panggung.gd")

const SIZE := Vector2(1280, 720)
const LINE_GAP := 2.5  # jeda antar orang yang bergabung ke barisan
const PLAY_ZOOM := 1.17  # layar lebar: permainan diperbesar sampai hampir memenuhi lebar
# Selisih tinggi hiasan kepala dalam piksel kanvas. Nilai positif menaikkan pelanggan.
const CUSTOMER_LIFT := {"farmer": 13, "goblin": 10, "princess": 18, "granny": 16, "ghost": 10, "witch": -6}
const TABLE := 0.45  # sama dengan panggung.TABLE_Y
const INK := Color("24162B")
const CREAM := Color("FFF4DC")
const BROWN := Color("4A2340")  # teks di atas perkamen
# bahan tombol menurut perannya
const GOLD := Color("FFC02E")  # emas: aksi utama
const WOOD := Color("7E4428")  # kayu: semua aksi lain
const RED := Color("A8283C")  # kayu merah: berbahaya
const PINK := Color("F0559B")  # pita judul
const CHAPTER_ROW := ["4B2FA8", "17679A", "96306E"]
const NEWS := {
	1: "Ikuti petunjuk di atas meja.", 2: "Hati-hati: kuali bisa gosong!", 3: "Penyihir datang dan mengacak rak!",
	4: "Atur api, dan potong tulang di talenan.", 5: "Ujian Bab 1.",
	6: "Naga bersin api! Salah racik kini menimbulkan kekacauan.", 7: "Ramuan baru: Cahaya.",
	8: "Tiga bahan dan 4 antrean.", 9: "Ramuan baru: Raksasa.", 10: "Ujian Bab 2.",
	11: "Pesanan Hantu cepat menghilang!", 12: "Ramuan baru: Kilat.", 13: "Ramuan baru: Tak Terlihat.",
	14: "Ramuan baru: Napas Naga.", 15: "Malam terakhir festival!",
}
## Pelajaran singkat di level yang membawa hal baru: [judul, penjelasan, sasaran yang dibingkai].
const LESSONS := {
	2: [
		["Ramuan bisa gosong", "Segera botolkan ramuan yang matang. Kalau dibiarkan, ramuan gosong dan kualinya harus diketuk 3 kali untuk dibersihkan.", ["cauldron"]],
		["Ramuan baru", "Keberanian dibuat dari Jamur dan Phoenix.", ["mushroom", "phoenix"]],
	],
	3: [
		["Dua kuali", "Kedua kuali bisa memasak bersamaan. Ketuk kuali untuk memilihnya. Cahaya di bawahnya menandai kuali yang sedang kamu isi.", ["pots"]],
		["Antrean bertambah", "Sekarang sampai 3 pelanggan bisa mengantre. Ketuk pelanggan atau balonnya untuk melihat resep pesanannya.", ["bubbles"]],
		["Ramuan baru", "Tidur Nyenyak dibuat dari Mint dan Kristal.", ["mint", "crystal"]],
	],
	4: [
		["Atur api", "Mulai sekarang api menentukan hasil. Ketuk tombol api untuk ganti kecil atau besar. Keberanian dan Tulang Kuat memakai api BESAR.", ["heat"]],
		["Talenan", "Tulang harus dipotong dulu. Ketuk Tulang, lalu ketuk talenan sampai terpotong.", ["bone", "board"]],
		["Ramuan baru", "Tulang Kuat: tulang potong dan Jamur, api besar.", ["bone", "mushroom"]],
	],
	6: [

		["Salah racik itu kacau", "Ramuan gagal kini bisa memunculkan asap, mengubahmu jadi kodok, atau mengacak rak. Ketuk tombol sapu untuk mengusir asap.", ["cauldron"]],
		["Ramuan baru", "Super Lompat dibuat dari Slime dan Mint, api kecil.", ["slime", "mint"]],
	],
	7: [
		["Ramuan baru", "Cahaya dibuat dari Kristal dan Phoenix, api besar.", ["crystal", "phoenix"]],
		["Bajak Laut", "Bajak Laut memberi bonus koin kalau dilayani dengan cepat.", []],
	],
	8: [
		["Tiga bahan", "Sebagian ramuan butuh 3 bahan. Tawa: Jamur, Slime, dan Mint, api kecil.", ["mushroom", "slime", "mint"]],
		["4 antrean", "Sekarang sampai 4 pelanggan bisa mengantre. Perhatikan batang hati yang paling pendek.", ["bubbles"]],
	],
	9: [
		["Ramuan baru", "Raksasa: dua tulang potong dan Jamur, api besar.", ["bone", "mushroom"]],
		["Robot", "Robot sangat tenang: kesabarannya baru berkurang setelah 10 detik.", []],
	],
	11: [

		["Ramuan baru", "Mimpi Indah: Bunga, Kristal, dan Mint, api kecil.", ["flower", "crystal", "mint"]],
	],
	12: [
		["Ramuan baru", "Kilat: Akar, Phoenix, dan Slime, api besar.", ["root", "phoenix", "slime"]],
		["Putri", "Putri cepat tidak sabar, tetapi selalu memberi bonus koin.", []],
	],
	13: [
		["Ramuan baru", "Tak Terlihat: Embun, Kristal, dan Mint, api kecil.", ["dew", "crystal", "mint"]],
	],
	14: [
		["Ramuan baru", "Napas Naga: Sisik, Phoenix, dan Akar, api besar.", ["scale", "phoenix", "root"]],
	],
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
var shop_bought := false  # tutorial toko: kuali sudah dibeli, tinggal kembali ke peta
var lesson := {}  # petunjuk yang sedang tampil di layar menu
var guide = null  # tutorial terpandu yang sedang berjalan
var lessons_on := true  # dimatikan oleh uji yang tidak memeriksa pelajaran
var coach_pages: Array = []
var coach_at := 0
var clock := 0.0
var last_second := -1
var pin_slot := -1  # pelanggan yang resepnya sedang ditempel
var pin_key := ""
var last_stars := 0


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


var auto_pause := true  # dimatikan saat uji, karena jendela uji bisa kehilangan fokus


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED:
			if auto_pause:
				pause()
		NOTIFICATION_WM_GO_BACK_REQUEST:
			go_back()
		NOTIFICATION_RESIZED, NOTIFICATION_APPLICATION_RESUMED:
			_center()


## Godot hanya meneruskan jari pertama sebagai klik. Supaya ketukan dengan dua jempol tidak
## hilang, jari kedua dan seterusnya menekan sendiri tombol di bawahnya.
func _input(event: InputEvent) -> void:
	# kartu resep tertutup oleh ketukan di bagian kosong; tombol tetap bekerja seperti biasa
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and model != null and overlay == null and pin_slot >= 0 and button_at(event.position) == null:
		_unpin()
	if event is InputEventScreenTouch and event.index > 0 and not event.pressed:
		var b := button_at(event.position)
		if b != null:
			b.pressed.emit()


## Tombol teratas di titik layar itu; kalau ada jendela terbuka, hanya tombol di jendela itu.
func button_at(at: Vector2) -> BaseButton:
	var from: Node = overlay if overlay != null else screen
	return null if from == null else _find_button(from, at)


func _find_button(node: Node, at: Vector2) -> BaseButton:
	for i in range(node.get_child_count() - 1, -1, -1):
		var child := node.get_child(i)
		if not child.is_queued_for_deletion():
			var found := _find_button(child, at)
			if found != null:
				return found
	if node is BaseButton and node.is_visible_in_tree() and not node.disabled:
		if Rect2(Vector2.ZERO, node.size).has_point(node.get_global_transform().affine_inverse() * at):
			return node
	return null


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		go_back()


func go_back() -> void:
	if shop_due() and ui.get("screen_name", "") == "shop":
		return
	if overlay != null and overlay.has_meta("coach"):
		_coach_next()
	elif overlay != null:
		close_overlay()
	elif model != null:
		pause()
	elif shop_due() and ui.get("screen_name", "") in ["map", "shop"]:
		return  # tutorial toko tidak bisa ditinggalkan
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
		# Android kadang masih memberi area aman posisi tegak; itu mengecilkan seluruh layar
		if win.x > 0 and safe.size.x > win.x * 0.8 and safe.size.y > win.y * 0.8 and safe.size.x <= win.x and safe.size.y <= win.y:
			var k := size / win
			area = Rect2(safe.position * k, safe.size * k).intersection(area)
	var zoom: float = minf(1.0, minf(area.size.x / SIZE.x, area.size.y / SIZE.y))
	if ui.get("screen_name", "") == "play" and zoom >= 1.0:
		zoom = maxf(1.0, minf(PLAY_ZOOM, area.size.x / (SIZE.x + 24.0)))  # tepi kanan diberi sisa untuk tulisan; atas-bawah dipotong: lihat _edge()
	stage.set_view_zoom(maxf(1.0, zoom))
	screen.scale = Vector2(zoom, zoom)
	screen.position = (area.position + (area.size - SIZE * zoom) / 2.0).floor()


## Bagian atas dan bawah rancangan yang terpotong saat layar main diperbesar.
func _edge() -> float:
	return SIZE.y / 2.0 * (1.0 - 1.0 / maxf(1.0, screen.scale.y))


## Ganti model 3D yang ditampilkan node ini.
func _show(node: Control, file: String) -> void:
	node.set_meta("model", file)


func _new_screen(screen_name: String, bg: String = "bg_title", track: String = "menu") -> void:
	if screen:
		screen.queue_free()
	stage.pop = ui.get("screen_name", "") != screen_name  # layar yang sama digambar ulang tanpa animasi
	overlay = null
	model = null
	guide = null
	ui = {"screen_name": screen_name}
	lesson = {}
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


func _button(parent: Control, rect: Rect2, text: String, color: Color, action: Callable, font := 22, sound := "tap", icon := "", kind := "") -> Button:
	var b := Button.new()
	b.position = rect.position
	b.size = rect.size
	b.text = text
	b.focus_mode = FOCUS_NONE
	b.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS
	b.clip_text = true
	b.add_theme_font_size_override("font_size", font)
	_paint(b, color)
	if icon != "":
		b.set_meta("icon", icon)
	b.set_meta("ui", kind if kind != "" else ("round" if icon != "" and text == "" else "button"))
	if sound != "":
		b.pressed.connect(audio.play.bind(sound))
	b.pressed.connect(action)
	b.self_modulate.a = 0.0
	parent.add_child(b)
	if color.a > 0.0:
		stage.slab(b)
	return b


## Tombol medali bundar: gambar besar, keterangan kecil di bawahnya. at = tengah atas, d = garis tengah.
func _medal(parent: Control, at: Vector2, d: float, icon: String, text: String, color: Color, action: Callable, sound := "tap", font := 19) -> Button:
	d = roundf(d * 1.13)  # diperbesar untuk jari di layar HP
	var width := maxf(d, 148.0) if text != "" else d
	var rect := Rect2(at - Vector2(width / 2.0, 0), Vector2(width, d + (20.0 if text != "" else 0.0)))
	return _button(parent, rect, text, color, action, font, sound, icon, "round")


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


func _panel(parent: Control, rect: Rect2, color: Color, kind := "panel", bump := -0.07) -> Panel:
	var p := Panel.new()
	p.position = rect.position
	p.size = rect.size
	p.mouse_filter = MOUSE_FILTER_IGNORE
	p.set_meta("color", color)
	p.set_meta("ui", kind)
	p.set_meta("bump", bump)
	p.self_modulate.a = 0.0
	parent.add_child(p)
	stage.slab(p)
	return p


## Teks cokelat tanpa garis luar, untuk di atas perkamen.
func _ink(parent: Control, rect: Rect2, text: String, font := 24, center := true) -> Label:
	var l := _label(parent, rect, text, font, center)
	l.add_theme_color_override("font_color", BROWN)
	l.add_theme_constant_override("outline_size", 0)
	return l


func _ribbon(parent: Control, rect: Rect2, text: String, color := PINK, font := 40) -> void:
	_panel(parent, rect, color, "ribbon", 0.0)
	_label(parent, Rect2(rect.position + Vector2(rect.size.x * 0.12, -7), Vector2(rect.size.x * 0.76, rect.size.y)), text, font)


## Kapsul berisi ikon dan angka (koin, bintang).
func _counter(rect: Rect2, icon: String, value: String) -> Label:
	_panel(screen, rect, Color("35207A"), "pill")
	_icon(screen, rect.position + Vector2(rect.size.y * 0.62, rect.size.y / 2.0), rect.size.y * 0.86, icon)
	return _label(screen, Rect2(rect.position + Vector2(rect.size.y * 1.12, 0), rect.size - Vector2(rect.size.y * 1.4, 0)), value, 28)


## Kepala layar menu: tombol kembali dan pita judul.
func _header(title: String, back: Callable) -> void:
	ui["back"] = _medal(screen, Vector2(64, 12), 90, "ico_back", "", WOOD, back, "back")
	_ribbon(screen, Rect2(400, 10, 480, 88), title)


## Kartu pesanan di layar persiapan: botol besar, nama, jumlah pesanan, bahan, dan api.
func _order_card(parent: Control, rect: Rect2, id: String, level: int, count: int) -> void:
	var recipe: Dictionary = Data.RECIPES[id]
	var at := rect.position
	var half: float = rect.size.x / 2.0
	var big: bool = rect.size.x >= 300.0  # sedikit resep: isi kartu ikut dibesarkan
	_panel(parent, rect, Color("E3C48A"), "pad", -0.04)
	_image(parent, Rect2(at + (Vector2(half - 58, 6) if big else Vector2(half - 48, 10)), Vector2(116, 122) if big else Vector2(96, 112)), "potion_" + id)
	_panel(parent, Rect2(at + Vector2(rect.size.x - 62, 8), Vector2(54, 34)), Color("35207A"), "pill", -0.02)
	_label(parent, Rect2(at + Vector2(rect.size.x - 62, 8), Vector2(54, 34)), "×%d" % count, 22)
	if recipe.unlock == level and level > 1:
		_panel(parent, Rect2(at + Vector2(8, 8), Vector2(70, 34)), PINK, "pill", -0.02)
		_label(parent, Rect2(at + Vector2(8, 8), Vector2(70, 34)), T.t("Baru!"), 17)
	_ink(parent, Rect2(at + Vector2(6, 124), Vector2(rect.size.x - 12, 38)), T.t(recipe.name), 32 if big else 25)
	var step: float = minf(132.0 if big else 96.0, (rect.size.x - 12.0) / recipe.items.size())
	for j in recipe.items.size():
		var x: float = half + (j - (recipe.items.size() - 1) / 2.0) * step
		var item: String = recipe.items[j]
		_icon(parent, at + Vector2(x, 194 if big else 190), minf(80.0 if big else 60.0, step - 8.0), "ing_" + item)
		_ink(parent, Rect2(at + Vector2(x - step / 2.0, 230 if big else 218), Vector2(step, 24)), T.t("Potong") if item == "bone_chopped" else _item_name(item), 20 if big else 16)
		if j > 0:
			_ink(parent, Rect2(at + Vector2(x - step / 2.0 - 8, 178), Vector2(16, 30)), "+", 30 if big else 22)
	if level >= 4:
		var high: bool = recipe.heat == "high"
		_icon(parent, at + Vector2(half - 40, 262), 36 if high else 22, "ico_fire")
		_ink(parent, Rect2(at + Vector2(half - 18, 248), Vector2(76, 28)), T.t("besar" if high else "kecil"), 18, false)


func _bar(parent: Control, rect: Rect2, extra := {}) -> ProgressBar:
	var p := ProgressBar.new()
	for key in extra:
		p.set_meta(key, extra[key])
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


func _fly(id: String, from: Vector2, to: Vector2) -> void:
	var xf := screen.get_global_transform()
	stage.fly(id, xf * from, xf * to, 84.0)


func _magic(center: Vector2, color: Color, side: float) -> void:
	if screen:
		stage.splash(screen.get_global_transform() * center, color, side)


func _float(words: String, center: Vector2, color: Color) -> void:
	stage.float_text(words, screen.get_global_transform() * center, color)


func _vibrate() -> void:
	if save.settings.vibrate and OS.has_feature("mobile"):
		Input.vibrate_handheld(150)


# ---------------------------------------------------------------- menu

func show_title() -> void:
	_new_screen("title")
	stage.glow(_area(Rect2(-40, -190, 1360, 640)), Color(1.0, 0.45, 0.95, 0.42))
	stage.glow(_area(Rect2(20, 250, 520, 500)), Color(0.2, 1.0, 0.85, 0.40))
	stage.glow(_area(Rect2(780, 220, 560, 560)), Color(1.0, 0.75, 0.3, 0.34))
	_image(screen, Rect2(60, 14, 1160, 212), "logo", "ui", 0.0, 1.95).set_meta("sway", 0.06)
	_panel(screen, Rect2(300, 232, 680, 50), Color("35207A"), "pill")
	_label(screen, Rect2(310, 232, 660, 50), T.t("Toko ramuan yang selalu nyaris meledak"), 23)
	_image(screen, Rect2(90, 324, 330, 320), "cauldron_brewing", "ui", 0.0, 2.3)
	# Dua bahu tidak saling menembus, ujung topi tetap di bawah teks.
	_image(screen, Rect2(1046, 353, 224, 309), "customer_goblin_idle", "ui", 0.0, 3.8)
	_image(screen, Rect2(831, 337, 224, 326), "customer_witch_idle", "ui", 0.0, 3.8)
	stage.title_counter(_area(Rect2(795, 617, 498, 180)))
	ui["play"] = _button(screen, Rect2(455, 316, 370, 146), T.t("MAIN"), GOLD, show_map, 60, "tap", "ico_play")
	ui.play.set_meta("pulse", true)
	ui["settings"] = _medal(screen, Vector2(640, 490), 112, "ico_gear", T.t("Pengaturan"), WOOD, show_settings, "tap", 22)


## Kotak kosong untuk menaruh cahaya.
func _area(rect: Rect2) -> Control:
	var c := Control.new()
	c.position = rect.position
	c.size = rect.size
	c.mouse_filter = MOUSE_FILTER_IGNORE
	screen.add_child(c)
	return c


func show_map() -> void:
	shop_bought = false
	_new_screen("map")
	_header(T.t("Peta Level"), show_title)
	ui["shop"] = _medal(screen, Vector2(178, 6), 78, "ico_hammer", T.t("Bengkel"), GOLD, show_shop)
	_counter(Rect2(942, 28, 168, 56), "coin", str(save.coins))
	_counter(Rect2(1120, 28, 148, 56), "ico_star", str(save.total_stars()))
	for chapter in 3:
		var top := 114.0 + chapter * 200.0
		_panel(screen, Rect2(24, top, 1232, 190), Color(CHAPTER_ROW[chapter]))
		var title: PackedStringArray = T.t(CHAPTERS[chapter]).split(": ")
		var got := 0
		for n in range(chapter * 5 + 1, chapter * 5 + 6):
			got += save.stars.get(n, 0)
		_label(screen, Rect2(62, top + 24, 230, 50), title[0], 38, false)
		_label(screen, Rect2(62, top + 74, 230, 36), title[1], 22, false)
		_icon(screen, Vector2(80, top + 140), 36, "ico_star")
		_label(screen, Rect2(106, top + 118, 150, 44), "%d / 15" % got, 24, false)
		for k in 5:
			_level_tile(chapter * 5 + k + 1, Vector2(312 + k * 186, top + 24))
			if k > 0:
				var done: bool = save.unlocked(chapter * 5 + k + 1)
				_panel(screen, Rect2(278 + k * 186, top + 84, 22, 22), GOLD if done else Color("5E4C94"), "dot", 0.0)
	if shop_due():
		_teach(screen, ui.shop, T.t("Buka Bengkel"), T.t("Mulai Level 3 pelanggan makin ramai. Di Bengkel kamu bisa membeli kuali kedua."))


func _level_tile(n: int, pos: Vector2) -> void:
	var open: bool = save.unlocked(n)
	var fresh: bool = open and not n in save.cleared
	var b := _button(screen, Rect2(pos, Vector2(148, 142)), "%d\n " % n if open else "", GOLD if fresh else WOOD, show_brief.bind(n), 40)
	b.disabled = not open
	ui["level%d" % n] = b
	if open:
		if fresh:
			b.set_meta("pulse", true)
		_star_row(b, Vector2(74, 98), 36, save.stars.get(n, 0))
		return
	var need: int = (16 if n > 10 else (7 if n > 5 else 0)) - save.total_stars()
	var waiting: bool = need > 0 and (n - 1) in save.cleared
	_icon(b, Vector2(74, 48), 50, "ico_lock")
	_label(b, Rect2(8, 80, 132, 46), T.t("butuh %d ★ lagi") % need if waiting else str(n), 18 if waiting else 28)


func show_brief(n: int) -> void:
	if shop_due() and n >= Data.UPGRADE_INFO.cauldron.unlock:
		show_map()
		return
	level_no = n
	_new_screen("brief", "bg_shop_ch%d" % ((n - 1) / 5 + 1))
	var probe = Level.new()
	probe.setup(n, {})
	_header("Level %d" % n, show_map)
	var info := Data.level(n)
	_counter(Rect2(1010, 26, 176, 58), "ico_hourglass", str(int(info.duration)))
	_panel(screen, Rect2(70, 108, 1140, 472), CREAM, "paper")
	var orders: Array = info.orders.keys()
	orders.sort()
	var wide: float = minf(440.0, (1092.0 - (orders.size() - 1) * 12.0) / orders.size())
	var left_edge: float = 640.0 - (orders.size() * (wide + 12.0) - 12.0) / 2.0
	for i in orders.size():
		_order_card(screen, Rect2(left_edge + i * (wide + 12.0), 126, wide, 276), orders[i], n, info.orders[orders[i]])
	_panel(screen, Rect2(170, 414, 940, 56), PINK, "pill", -0.03)
	_icon(screen, Vector2(206, 442), 40, "ico_star")
	_icon(screen, Vector2(1074, 442), 40, "ico_star")
	_label(screen, Rect2(238, 414, 804, 56), T.t(NEWS[n]), 26)
	for s in 3:
		var left := 104.0 + s * 362.0
		_panel(screen, Rect2(left, 482, 348, 84), Color("E3C48A"), "pad", -0.03)
		for k in s + 1:
			_icon(screen, Vector2(left + 42 + k * 46.0, 524), 50, "ico_star")
		_icon(screen, Vector2(left + 204, 524), 48, "coin")
		_ink(screen, Rect2(left + 232, 482, 108, 84), str(probe.target(s + 1)), 40)
	ui["start"] = _button(screen, Rect2(445, 588, 390, 120), T.t("Buka Toko"), GOLD, start_level.bind(n), 38, "door", "ico_play")
	ui.start.set_meta("pulse", true)


# ---------------------------------------------------------------- bengkel

## Tutorial toko wajib: sudah sampai Level 3 tetapi belum punya kuali tambahan.
func shop_due() -> bool:
	return lessons_on and save.reached() >= Data.UPGRADE_INFO.cauldron.unlock and save.upgrades.get("cauldron", 0) == 0


func show_shop() -> void:
	var gift := 0
	if shop_due():  # koin kurang: selisihnya ditanggung toko, supaya tidak pernah buntu
		gift = maxi(0, save.price_of("cauldron") - save.coins)
		save.coins += gift
	_new_screen("shop")
	_header(T.t("Bengkel"), show_map)
	_counter(Rect2(1080, 28, 184, 56), "coin", str(save.coins))
	var k := 0
	for id in Data.UPGRADE_INFO:
		var info: Dictionary = Data.UPGRADE_INFO[id]
		var pos := Vector2(24 + (k % 2) * 622, 118 + (k / 2) * 149)
		var card := _panel(screen, Rect2(pos, Vector2(610, 140)), Color("5333B8"))
		var tier: int = save.upgrades.get(id, 0)
		var price: int = save.price_of(id)
		var locked: bool = save.reached() < info.unlock
		_panel(card, Rect2(18, 18, 104, 104), Color("4A3A8C") if locked else Color("8C68FF"), "pad", 0.02)
		_image(card, Rect2(26, 24, 88, 90), "icon_up_" + id)
		_label(card, Rect2(140, 16, 290, 38), T.t(info.name), 26, false)
		_label(card, Rect2(140, 54, 290, 30), T.t(info.desc), 18, false).add_theme_color_override("font_color", Color("D9C8FF"))
		for i in info.prices.size():
			_panel(card, Rect2(140 + i * 32, 92, 26, 26), GOLD if i < tier else Color("35207A"), "dot", 0.03)
		var text: String = T.t("MAKS") if price < 0 else str(price)
		if locked:
			text = T.t("buka di level %d") % info.unlock
		var icon := "ico_lock" if locked else ("" if price < 0 else "coin")
		var b := _button(card, Rect2(440, 22, 150, 96), text, WOOD, _confirm_buy.bind(id), 17 if locked else 30, "tap", icon)
		b.disabled = price < 0 or locked or save.coins < price
		ui["buy_" + id] = b
		k += 1
	if shop_due():
		var why: String = T.t("Dengan dua kuali kamu meracik dua ramuan sekaligus. Harganya %d koin.") % save.price_of("cauldron")
		if gift > 0:
			why = T.t("Koinmu kurang, jadi toko menambah %d koin. Beli kuali kedua sekarang.") % gift
		_teach(screen, ui.buy_cauldron, T.t("Beli Kuali Tambahan"), why)
	elif shop_bought:
		_teach(screen, ui.back, T.t("Kuali kedua terpasang!"), T.t("Sekarang pelanggan datang lebih cepat dan antre lebih ramai. Ketuk panah untuk kembali."))


func _confirm_buy(id: String) -> void:
	var page := _new_overlay(T.t("Bengkel"), Rect2(290, 150, 700, 440))
	_panel(page, Rect2(570, 220, 140, 130), Color("E3C48A"), "pad", -0.03)
	_image(page, Rect2(582, 228, 116, 114), "icon_up_" + id)
	_ink(page, Rect2(330, 352, 620, 64), T.t("Beli %s seharga %d koin?") % [T.t(Data.UPGRADE_INFO[id].name), save.price_of(id)], 28)
	_medal(page, Vector2(520, 424), 104, "ico_cross", T.t("Batal"), WOOD, close_overlay, "back", 22).set_meta("ink", true)
	ui["confirm"] = _medal(page, Vector2(760, 424), 104, "ico_check", T.t("Beli"), GOLD, _buy.bind(id), "", 22)
	ui.confirm.set_meta("ink", true)
	if shop_due():
		var over := Control.new()
		over.mouse_filter = MOUSE_FILTER_IGNORE
		over.position = Vector2(640, 360)
		overlay.add_child(over)
		_teach(over, ui.confirm, T.t("Ketuk Beli"), T.t("Koinmu dipakai dan kuali kedua langsung terpasang."), true)


func _buy(id: String) -> void:
	if save.buy(id):
		shop_bought = shop_bought or (id == "cauldron" and lessons_on)
		audio.play("buy")
		save.save_file(save_path)
	show_shop()


# ---------------------------------------------------------------- pengaturan

func show_settings() -> void:
	_new_screen("settings")
	_header(T.t("Pengaturan"), show_title)
	_panel(screen, Rect2(200, 118, 880, 582), CREAM, "paper")
	var rows := [["Musik", "music"], ["Efek", "sfx"]]
	for i in rows.size():
		var y := 134 + i * 92
		var key: String = rows[i][1]
		_ink(screen, Rect2(260, y, 260, 88), T.t(rows[i][0]), 30, false)
		_medal(screen, Vector2(586, y), 78, "ico_minus", "", WOOD, _volume.bind(key, -0.2))
		for k in 5:
			_panel(screen, Rect2(658 + k * 46, y + 25, 36, 36), GOLD if k < roundi(save.settings[key] * 5) else Color("C9AE7C"), "dot", -0.02)
		_medal(screen, Vector2(950, y), 78, "ico_plus", "", WOOD, _volume.bind(key, 0.2))
	_ink(screen, Rect2(260, 318, 260, 88), T.t("Getar"), 30, false)
	var on: bool = save.settings.vibrate
	var toggle := _button(screen, Rect2(688, 324, 160, 72), "", Color("3E9A4C") if on else Color("6B5F86"), _toggle_vibrate, 30, "tap", "", "pill")
	_panel(toggle, Rect2(84 if on else 0, -2, 76, 76), WOOD, "round", 0.03)
	_icon(toggle, Vector2(122 if on else 38, 36), 34, "ico_check" if on else "ico_cross")
	_ink(screen, Rect2(260, 410, 260, 88), T.t("Bahasa"), 30, false)
	ui["lang"] = _button(screen, Rect2(598, 414, 340, 80), "Indonesia" if T.lang == "id" else "English", WOOD, _toggle_lang, 30, "tap", "ico_globe")
	_ink(screen, Rect2(260, 502, 260, 88), T.t("Gambar"), 30, false)
	ui["sharp"] = _button(screen, Rect2(598, 506, 340, 80), T.t("Jernih" if save.settings.sharp else "Mulus"), WOOD, _toggle_sharp, 30, "tap", "star")
	_ink(screen, Rect2(260, 594, 260, 88), T.t("Tutorial"), 30, false)
	ui["replay"] = _button(screen, Rect2(598, 598, 340, 80), T.t("Ulang tutorial"), GOLD, _replay_tutorials, 30, "door", "ico_replay")
	_medal(screen, Vector2(1196, 12), 74, "bin", T.t("Hapus progres"), RED, _confirm_reset, "tap", 18)


## Semua tutorial muncul lagi tanpa menghapus progres; langsung mulai dari level 1.
func _replay_tutorials() -> void:
	save.replay = []
	save.met = []
	for n in range(1, 16):
		if Guide.for_level(n) != null:
			save.replay.append(n)
	save.save_file(save_path)
	start_level(1)


func _volume(key: String, step: float) -> void:
	save.settings[key] = clampf(snappedf(save.settings[key] + step, 0.2), 0.0, 1.0)
	audio.set_volumes(save.settings.sfx, save.settings.music)
	_settings_changed()


func _toggle_vibrate() -> void:
	save.settings.vibrate = not save.settings.vibrate
	_settings_changed()


func _toggle_sharp() -> void:
	save.settings.sharp = not save.settings.sharp
	stage.set_sharp(save.settings.sharp)
	_settings_changed()


func _toggle_lang() -> void:
	T.lang = "en" if T.lang == "id" else "id"
	save.settings.lang = T.lang
	_settings_changed()


func _settings_changed() -> void:
	save.save_file(save_path)
	show_settings()


func _confirm_reset() -> void:
	var page := _new_overlay(T.t("Hapus progres"), Rect2(290, 170, 700, 380))
	_ink(page, Rect2(330, 250, 620, 110), T.t("Hapus semua koin, bintang, dan upgrade?"), 30)
	_medal(page, Vector2(520, 388), 104, "ico_cross", T.t("Batal"), WOOD, close_overlay, "back", 22).set_meta("ink", true)
	_medal(page, Vector2(760, 388), 104, "ico_check", T.t("Ya, hapus"), RED, _reset, "tap", 22).set_meta("ink", true)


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
	guide = Guide.for_level(n) if lessons_on and (save.stars.get(n, 0) == 0 or n in save.replay) else null
	model.tutorial = false
	if guide != null:
		guide.prepare(model)
	coach_pages = []
	last_second = -1
	last_stars = 0

	pin_slot = -1
	pin_key = ""
	ui["pin"] = null
	# barisan yang menunggu di belakang: baru datang kalau meja layan penuh
	ui["line"] = []
	ui["line_since"] = []  # kapan tiap orang di barisan datang
	ui["line_queue"] = model.queue.size()
	var half: float = model.slots.size() * 130.0
	for x in [640.0 - half - 30.0, 640.0 + half + 30.0, 640.0, 640.0 - half + 260.0, 640.0 + half - 260.0]:
		var spot := _image(screen, Rect2(x - 75, 171, 150, 214), "", "z", -4.6, 4.8)
		spot.set_meta("home", spot.position.x)
		ui.line.append(spot)
	var top := _edge()
	var bubble_y := top + 46
	ui["customers"] = []
	var count: int = model.slots.size()
	for i in count:
		var x: float = 640.0 - count * 130.0 + i * 260.0
		var root := _button(screen, Rect2(x + 8, bubble_y, 244, 390 - bubble_y), "", Color(0, 0, 0, 0), _tap_customer.bind(i), 22, "")
		for state in ["normal", "hover", "focus", "pressed"]:
			root.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		# Sisakan tempat untuk puncak topi dan gerak kepala di bawah ekor balon.
		# Pada layar lebar area di antara balon dan meja berkurang sebesar _edge().
		var height := 320.0 - top * 0.90
		var baseline := 383.0 + top * 0.24 - height * 0.92 - bubble_y
		var pic := _image(root, Rect2(22, baseline, 200, height), "", "z", -2.9, 4.7)
		pic.set_meta("baseline", baseline)
		ui.customers.append({"button": root, "pic": pic})
	for i in count:
		var w: Dictionary = ui.customers[i]
		var x: float = w.button.position.x
		var bubble := _panel(screen, Rect2(x + 2, bubble_y, 240, 50), CREAM, "bubble", 0.0)
		w["bubble"] = bubble
		w["icon"] = _image(bubble, Rect2(18, 3, 42, 44))
		w.icon.set_meta("sway", 0.0)
		w["order"] = _ink(bubble, Rect2(64, 0, 156, 50), "", 21)
		w["book"] = _icon(bubble, Vector2(230, 12), 34, "book")  # tanda: ketuk untuk resep
		w["tag"] = _panel(screen, Rect2(x + 47, 330, 150, 32), Color("35207A"), "pill", 0.0)
		w["who"] = _label(screen, Rect2(x + 47, 332, 150, 28), "", 19)
		w["bar"] = _bar(screen, Rect2(x + 26, 364, 196, 18), {"icon": "heart", "takik": true})

	_panel(screen, Rect2(12, top + 2, 216, 46), Color("35207A"), "pill")
	_icon(screen, Vector2(46, top + 25), 40, "ico_angry")
	ui["angry"] = _label(screen, Rect2(70, top + 2, 146, 46), "", 23)
	# skor: batang menuju tiga bintang, tiap bintang di titik targetnya
	_panel(screen, Rect2(372, top + 2, 536, 46), Color("35207A"), "pill")
	_icon(screen, Vector2(408, top + 25), 40, "coin")
	ui["score"] = _label(screen, Rect2(434, top + 2, 122, 46), "", 25)
	ui["score_bar"] = _bar(screen, Rect2(568, top + 17, 300, 18))
	ui.score_bar.set_meta("color", GOLD)
	ui["stars"] = []
	for s in 3:
		ui.stars.append(_icon(screen, Vector2(568 + 300.0 * model.target(s + 1) / model.target(3), top + 25), 36, "ico_star_empty"))
	_panel(screen, Rect2(1000, top + 2, 152, 46), Color("35207A"), "pill")
	_icon(screen, Vector2(1036, top + 25), 38, "ico_hourglass")
	ui["time"] = _label(screen, Rect2(1056, top + 2, 86, 46), "", 28)
	ui["pause"] = _medal(screen, Vector2(1218, top + 4), 82, "ico_pause", "", WOOD, pause, "")  # bunyinya dari jendela jeda
	ui["hint_box"] = _panel(screen, Rect2(460, 288, 360, 48), PINK, "pill", 0.05)
	ui["hint"] = _label(screen, Rect2(472, 288, 336, 48), "", 22)

	stage.table(_area(Rect2(44, 394, 674, 250)))
	# pajangan di atas meja layan supaya toko terasa padat
	for deco in [[30, "potion_r02"], [78, "potion_r03"], [150, "potion_r05"], [1094, "potion_r06"], [1168, "potion_r04"], [1216, "potion_r01"]]:
		_image(screen, Rect2(deco[0], 295, 50, 64), deco[1], "y", Panggung.COUNTER_HEIGHT, 1.25)
	ui["ingredients"] = {}
	ui["ingredient_pics"] = {}
	var k := 0
	for id in model.shelf:
		var info: Dictionary = Data.INGREDIENTS[id]
		var open: bool = model.ingredient_unlocked(id)
		var b := _button(screen, Rect2(_shelf_pos(k), Vector2(112, 118)), "", Color(0, 0, 0, 0), _add.bind(id), 24, "")
		for state in ["normal", "hover", "focus", "pressed", "disabled"]:
			b.add_theme_stylebox_override(state, StyleBoxEmpty.new())
		b.disabled = not open
		ui.ingredient_pics[id] = _image(b, Rect2(0, 0, 112, 112), "crate_ing_" + id if open else "crate_locked", "y", TABLE, 1.6)
		_label(b, Rect2(-1, 94, 114, 24), T.t(info.name) if open else "?", 18)
		ui.ingredients[id] = b
		k += 1
	var board := _button(screen, Rect2(596, 432, 112, 176), "", Color(0, 0, 0, 0), _tap_board, 20, "")
	_clear_style(board)
	_image(board, Rect2(0, 20, 112, 110), "prop_board", "y", TABLE, 1.5)
	ui["board"] = board
	ui["board_item"] = _image(board, Rect2(22, 16, 68, 80), "", "y", TABLE + 0.18, 1.3)
	ui.board_item.set_meta("vfx", true)
	ui["board_text"] = _label(board, Rect2(0, 128, 112, 48), "", 18)

	ui["cauldrons"] = []
	var middle := maxf(900.0, 724.0 + model.cauldrons.size() * 77.0)  # kuali di sebelah kanan meja
	var side := minf(maxf(1222.0, middle + 290.0), 570.0 + size.x / screen.scale.x / 2.0)  # tetap di dalam layar
	for i in model.cauldrons.size():
		var b := _button(screen, Rect2(middle - model.cauldrons.size() * 77.0 + i * 154.0 + 2.0, 384, 150, 156), "", Color(0, 0, 0, 0), _tap_cauldron.bind(i), 20, "")
		_clear_style(b)
		var pic := _image(b, Rect2(6, -6, 138, 154), "cauldron_empty", "y", 0.0, 2.5)
		var items: Array = []
		for j in 3:
			items.append(_image(b, Rect2(19 + j * 40, -6, 38, 46)))
		var tag := _panel(b, Rect2(11, 86, 128, 30), Color("35207A"), "pill", 0.02)
		ui.cauldrons.append({"button": b, "pic": pic, "items": items, "tag": tag, "text": _label(b, Rect2(-4, 78, 158, 50), "", 18), "bar": _bar(b, Rect2(14, 140, 122, 12))})
	ui["heat"] = _medal(screen, Vector2(middle - 150.0, 550), 82, "ico_fire", " ", WOOD, _call_model.bind("toggle_heat", "heat"), "")
	ui["heat"].visible = n >= 4
	ui["stir"] = _medal(screen, Vector2(middle, 547), 87, "ico_stir", T.t("ADUK"), GOLD, _call_model.bind("stir", "stir"), "", 22)
	ui["empty"] = _medal(screen, Vector2(middle + 150.0, 550), 82, "ico_empty", T.t("Kosongkan"), WOOD, _call_model.bind("empty_cauldron", "empty"), "")

	var hand := _medal(screen, Vector2(side, 320), 98, "", " ", Color("4A2A5E"), func(): pass, "", 17)
	ui["hand"] = hand
	ui["hand_pic"] = _image(hand, Rect2(42, 20, 64, 70))
	ui["bin"] = _medal(screen, Vector2(side, 450), 78, "bin", T.t("Tong"), WOOD, _call_model.bind("discard", "bin"), "")
	ui["book"] = _medal(screen, Vector2(side, 556), 78, "book", T.t("Resep"), WOOD, show_book, "")
	ui["smoke_fx"] = []
	for i in 3:
		var cloud := _image(screen, Rect2(30 + i * 165, 396, 230, 190), "smokecloud", "ui", 0.0, 1.6)
		cloud.visible = false
		ui.smoke_fx.append(cloud)
	ui["smoke"] = _medal(screen, Vector2(side, 200), 82, "up_broom", " ", RED, _tap_smoke, "")
	if guide != null or (lessons_on and model.queue.any(func(o): return _is_new(o.customer))):
		ui["spot"] = _spotlight(screen)
		ui["pointer"] = _pointer(screen)
		_build_tip()
	_refresh()


func _shelf_pos(k: int) -> Vector2:
	return Vector2(50 + (k % 5) * 108, 400 + (k / 5) * 122)


## Hanya dipakai uji otomatis; di layar tidak ada tombol lewati.
func _skip_tutorial() -> void:
	guide = null
	model.tutorial = false
	model.hold = false
	model.can_burn = false
	model.smoke = 0.0
	if overlay != null and overlay.has_meta("coach"):
		close_overlay()
	_refresh()


# ---------------------------------------------------------------- tutorial level 1
## Tiga alat yang sama dipakai semua tutorial: sorotan (layar gelap berlubang), penunjuk
## (label, panah, dan tangan), dan kartu penjelasan di atas atau di bawah layar.
const CARD := Vector2(840, 160)
const CARD_TALL := 204.0  # kartu dengan tombol Lanjut
const STEPS := ["Pesanan", "Bahan", "Aduk", "Tunggu", "Sajikan"]


func _spotlight(parent: Control) -> Control:
	var node := _layer(parent, 0.55)
	node.position = Vector2(-400, -100)
	node.size = SIZE + Vector2(800, 200)
	node.set_meta("holes", [])
	node.set_meta("material", stage.spotlight(node))
	node.visible = false
	return node


## Terangi kotak "holes" dan gelapkan sisanya. dark = 0: hanya garis hijau, layar tetap terang.
func _light(node: Control, holes: Array, dark := 0.62) -> void:
	node.visible = dark > 0.0 or not holes.is_empty()
	var key := [holes, dark]
	if node.get_meta("holes") == key:
		return
	node.set_meta("holes", key)
	var list := PackedVector4Array()
	for hole: Rect2 in holes.slice(0, 4):
		hole = hole.grow(5).intersection(Rect2(node.position.x, _edge() + 7, node.size.x, SIZE.y - 2.0 * _edge() - 14))
		list.append(Vector4(hole.position.x - node.position.x, hole.position.y - node.position.y, hole.size.x, hole.size.y))
	var count := list.size()
	list.resize(4)
	var material: ShaderMaterial = node.get_meta("material")
	material.set_shader_parameter("lubang", list)
	material.set_shader_parameter("jumlah", count)
	material.set_shader_parameter("gelap", dark)


## Label "KETUK DI SINI", panah, dan tangan yang mengetuk.
func _pointer(parent: Control) -> Dictionary:
	var arrow := _image(_layer(parent, 0.72), Rect2(0, 0, 56, 56), "ico_arrow_down")
	var tag := _layer(parent, 0.76)
	_panel(tag, Rect2(0, 0, 230, 44), Color("17863A"), "pill")
	_label(tag, Rect2(8, 0, 214, 44), T.t("KETUK DI SINI"), 25)
	var hand := _image(_layer(parent, 0.9), Rect2(0, 0, 118, 128), "ico_hand")
	for node: Control in [arrow, hand]:
		node.set_meta("sway", 0.0)
	return {"arrow": arrow, "tag": tag, "hand": hand}


## Sasaran di paruh atas ditunjuk dari bawah, sisanya dari atas. Kotak kosong: sembunyikan.
func _point(pointer: Dictionary, rect: Rect2) -> void:
	var on := rect.size != Vector2.ZERO
	for key in pointer:
		pointer[key].visible = on
	if not on:
		return
	var tap: float = absf(sin(clock * 4.0))
	var x: float = rect.get_center().x
	var below: bool = rect.get_center().y < 390.0
	_show(pointer.arrow, "ico_arrow_up" if below else "ico_arrow_down")
	pointer.arrow.position = Vector2(x - 28.0, rect.end.y + 10.0 + tap * 6.0 if below else rect.position.y - 66.0 - tap * 6.0)
	var spare: float = screen.position.x / screen.scale.x  # sisa layar di kiri dan kanan kanvas
	pointer.tag.position = Vector2(clampf(x - 115.0, 6.0 - spare, SIZE.x - 236.0 + spare), pointer.arrow.position.y + (56.0 if below else -46.0))
	# ujung telunjuk di sudut kiri atas gambar; di pinggir kanan bawah sasaran supaya isinya tetap terlihat
	var at := Vector2(x + minf(rect.size.x * 0.18, 34.0), minf(rect.position.y + rect.size.y * 0.58, 636.0))
	pointer.hand.position = at + Vector2(-16.0, -6.0) + Vector2(14, 14) * tap


## Lapisan kosong: semua yang dibuat di dalamnya tampil di depan lapisan gelap tutorial.
## Harus diberi "front" sebelum isinya dibuat.
func _layer(parent: Control, front: float) -> Control:
	var layer := Control.new()
	layer.mouse_filter = MOUSE_FILTER_IGNORE
	layer.set_meta("front", front)
	parent.add_child(layer)
	return layer


## Kartu penjelasan: judul, isi, dan satu baris kosong di bawah untuk langkah atau tombol.
func _card(parent: Control, title := "", why := "", tall := CARD.y) -> Dictionary:
	var root := _layer(parent, 0.7)
	root.position.x = (SIZE.x - CARD.x) / 2.0
	_panel(root, Rect2(0, 0, CARD.x, tall), CREAM, "paper")
	return {"root": root, "tall": tall, "title": _ink(root, Rect2(40, 9, CARD.x - 80, 42), title, 32),
		"why": _ink(root, Rect2(40, 48, CARD.x - 80, 64.0 if tall < CARD_TALL else 90.0), why, 25)}


## Kartu di bawah kalau yang disorot ada di paruh atas layar, dan sebaliknya; papan skor tetap terlihat.
func _place_card(card: Dictionary, low: bool) -> void:
	card.root.position.y = SIZE.y - _edge() - card.tall - 6.0 if low else _edge() + 56.0


## Petunjuk wajib di layar menu: hanya "target" yang bisa diketuk.
## "dialog": di atas jendela konfirmasi, yang sudah berisi penjelasannya sendiri.
func _teach(parent: Control, target: BaseButton, title: String, why: String, dialog := false) -> void:
	for b: BaseButton in screen.find_children("*", "BaseButton", true, false):
		b.disabled = b != target
	target.disabled = false
	if not lesson.is_empty():  # tangan di layar belakang tidak ikut tampil
		_point(lesson.pointer, Rect2())
	var rect: Rect2 = screen.get_global_transform().affine_inverse() * target.get_global_transform() * Rect2(Vector2.ZERO, target.size)
	_light(_spotlight(parent), [rect], 0.0 if dialog else 0.62)
	if not dialog:
		_place_card(_card(parent, title, why, 136.0), rect.get_center().y < 390.0)
	var pointer := _pointer(parent)
	if dialog:  # cukup tangan dan garis hijau, supaya harga di atas tombol tetap terbaca
		for key in ["arrow", "tag"]:
			pointer[key].scale = Vector2.ZERO
	lesson = {"pointer": pointer, "rect": rect}
	_point(pointer, rect)


## Kartu langkah tutorial: apa yang diketuk, kenapa, dan sudah sampai mana.
func _build_tip() -> void:
	ui["tip"] = _card(screen)
	ui["tip_steps"] = []
	var wide := (CARD.x - 76.0) / STEPS.size()
	for i in STEPS.size():
		var pill := _panel(ui.tip.root, Rect2(38 + i * wide + 3, 117, wide - 6, 32), WOOD, "pill", 0.03)
		_label(pill, Rect2(4, 0, wide - 14, 32), T.t(STEPS[i]), 18)
		ui.tip_steps.append(pill)
	ui["tip_drill"] = _panel(ui.tip.root, Rect2(CARD.x / 2.0 - 90, 116, 180, 32), Color("C2571B"), "pill", 0.03)
	_label(ui.tip_drill, Rect2(4, 0, 172, 32), T.t("Latihan"), 18)


func _refresh_tip(target: String, rect: Rect2) -> void:
	if guide == null or overlay != null or target == "":
		ui.tip.root.visible = false
		return
	ui.tip.root.visible = true
	var words := _step(target)
	ui.tip.title.text = words[0]
	ui.tip.why.text = words[1]
	var low: bool = rect.get_center().y < 390.0 if rect.size != Vector2.ZERO else model.waiting().is_empty()
	_place_card(ui.tip, low)
	var now := _phase(target)
	ui.tip_drill.visible = now < 0
	for i in STEPS.size():
		ui.tip_steps[i].visible = now >= 0
		ui.tip_steps[i].set_meta("color", Color("17863A") if i == now else (Color("8A5A2B") if i < now else Color("B9A27C")))


## Urutan melayani pelanggan (indeks STEPS); -1 = latihan mengatasi masalah.
func _phase(target: String) -> int:
	var pot = model.cauldrons[guide.pot]
	if guide.stage() in ["wrong", "smoke"]:
		return -1
	match target:
		"cauldron", "empty", "bin":
			return -1
		"customer":
			return 4 if model.held != "" or pot.state == Cauldron.READY else 0
		"wait":
			return 0 if model.waiting().is_empty() else 3
		"stir":
			return 2
	return 1


## Kotak layar yang harus diketuk pada langkah tutorial ini.
func _guide_rect(target: String) -> Rect2:
	var node := _guide_button(target)
	return Rect2() if node == null else _rect_of(node)


func _guide_button(target: String) -> Control:
	if target == "customer":
		var slot := _first_waiting()
		return ui.customers[slot].button if slot >= 0 else null
	if target == "cauldron":
		return ui.cauldrons[guide.pot if guide != null else 0].button
	if ui.ingredients.has(target):
		return ui.ingredients[target]
	return ui[target] if target in ["stir", "empty", "bin", "heat", "board", "smoke"] else null


func _is_new(who: String) -> bool:
	return Guide.MEET.has(who) and not who in save.met


## Pelanggan yang punya ulah dan baru pertama kali datang: jelaskan ulahnya dan cara mengatasinya.
func _meet_check() -> void:
	if not lessons_on or overlay != null or model.finished or not ui.has("tip"):
		return
	if guide != null and (guide.stage() != "lesson" or guide.who != ""):
		return
	for i in model.waiting():
		var who: String = model.slots[i].type
		if not _is_new(who):
			continue
		if guide != null:
			if i == _first_waiting():
				guide.introduce(who, i)
		elif who != "witch" or model.held == "":  # botol di tangan diserahkan dulu, jangan sampai terbuang
			_unpin()
			guide = Guide.for_customer(who, i, model)
		return


## Rak sudah berhenti bergerak, jadi sorotannya tepat.
func _shelf_still() -> bool:
	return range(model.shelf.size()).all(func(k): return ui.ingredients[model.shelf[k]].position.distance_to(_shelf_pos(k)) < 2.0)


func _guide_ended() -> void:
	if guide.who != "" and not guide.who in save.met:
		save.met.append(guide.who)
	if not guide.mid:
		save.replay.erase(level_no)
	guide = null
	save.save_file(save_path)


## Buka kartu penjelasan saat tahap tutorialnya tiba.
func _coach_check() -> void:
	if guide == null or model == null or overlay != null or model.finished:
		return
	var target := _tutorial_target()
	if guide == null or target != "cards":
		return
	# penjelasan awal menyorot pesanan, jadi tunggu pelanggan pertama duduk
	if (guide.stage() != "done" and model.waiting().is_empty()) or not _shelf_still():
		return
	match guide.stage():
		"meet_witch", "meet_dragon", "meet_ghost": _coach(_meet_pages(guide.who))
		"intro": _coach(_intro_pages())
		"lesson": _coach(_lesson_pages(model.number))
		"done":
			var pages: Array = MEET_DONE.get(guide.who, []).duplicate()
			if model.number == 1:
				pages = _outro_pages()
			elif not guide.mid:
				pages.append({"title": "Kamu sudah bisa!", "text": "Sekarang lanjutkan sendiri. Waktu dan kesabaran pelanggan mulai berjalan."})
			_coach(pages)


const MEET_DONE := {
	"witch": [{"title": "Rak rapi lagi!", "text": "Begitu Penyihir dilayani, semua bahan kembali ke tempatnya. Layani dia lebih dulu supaya rakmu cepat pulih."}],
	"dragon": [{"title": "Api padam!", "text": "Setiap Naga datang, padamkan kualinya dulu, lalu racik pesanannya. Kalau dibiarkan, api baru padam setelah 8 detik."}],
}


## Perkenalan pelanggan: siapa dia dan apa ulahnya, lalu cara mengatasinya.
func _meet_pages(who: String) -> Array:
	var guest := [_rect_of(ui.customers[_first_waiting()].button)]
	match who:
		"witch":
			return [
				{"title": "Awas, Penyihir!", "text": "Dia iseng. Setiap kali datang, dia mengacak letak semua bahan di rakmu.", "marks": guest},
				{"title": "Cara mengatasinya", "text": "Cari bahan dari gambar dan namanya, bukan dari letaknya. Rak kembali rapi setelah pesanan Penyihir dilayani.", "marks": [Rect2(44, 396, 552, 246)]},
			]
		"dragon":
			return [
				{"title": "Awas, Naga!", "text": "Setiap kali datang, dia bersin api dan satu kualimu terbakar.", "marks": guest},
				{"title": "Cara mengatasinya", "text": "Kuali yang terbakar tidak bisa dipakai dan masakannya berhenti. Ketuk kualinya berkali-kali sampai api padam.", "marks": [_rect_of(ui.cauldrons[guide.pot].button)]},
			]
	return [
		{"title": "Awas, Hantu!", "text": "Pesanannya tersembunyi. Ketuk dia untuk mengintip, tetapi pesanannya menghilang lagi setelah 5 detik.", "marks": guest},
		{"title": "Cara mengatasinya", "text": "Ingat pesanannya, lalu langsung racik. Kalau lupa, ketuk lagi, tetapi setiap mengintip ulang kesabarannya berkurang 3 detik.", "marks": guest},
	]


func _lesson_pages(n: int) -> Array:
	var pages: Array = []
	for lesson in LESSONS[n]:
		var marks: Array = []
		if "pots" in lesson[2] and model.cauldrons.size() < 2:
			continue
		for name: String in lesson[2]:
			marks.append_array(_lesson_rects(name))
		pages.append({"title": lesson[0], "text": lesson[1], "marks": marks})
	return pages


func _lesson_rects(name: String) -> Array:
	match name:
		"heat": return [_rect_of(ui.heat)]
		"board": return [Rect2(ui.board.position + Vector2(10, 84), ui.board.size - Vector2(10, 84))]
		"cauldron": return [_rect_of(ui.cauldrons[0].button)]
		"shelf": return [Rect2(44, 396, 552, 246)]
		"pots": return ui.cauldrons.map(func(w): return _rect_of(w.button))
		"bubbles":
			var all: Array = []
			for w in ui.customers:
				if w.bubble.visible:
					all.append(_rect_of(w.bubble))
			return all
	return [_rect_of(ui.ingredients[name])] if ui.ingredients.has(name) else []


func _rect_of(node: Control) -> Rect2:
	var rect := Rect2(node.position, node.size)
	if node.get_meta("ui", "") == "round":  # area ketuk tombol bulat lebih lebar dari gambarnya
		var spare: float = maxf(0.0, rect.size.x - rect.size.y)
		rect = rect.grow_individual(-spare / 2.0, 0, -spare / 2.0, 0)
	return rect


func _intro_pages() -> Array:
	var slot: int = _first_waiting()
	var w: Dictionary = ui.customers[slot]
	return [
		{"title": "Selamat datang!", "text": "Kamu penjaga toko ramuan. Racik ramuan sesuai pesanan pelanggan. Waktu berhenti selama penjelasan ini."},
		{"title": "Pesanan", "text": "Balon di atas pelanggan menunjukkan ramuan yang dia mau.", "marks": [_rect_of(w.bubble)]},
		{"title": "Kesabaran", "text": "Batang hati ini kesabarannya. Kalau habis, dia pergi sambil marah. Makin cepat dilayani, makin banyak koin.", "marks": [_rect_of(w.bar).grow(14)]},
		{"title": "Koin dan bintang", "text": "Koin dari penjualan mengisi batang ini. Raih minimal 1 bintang untuk menang.", "marks": [Rect2(372, _edge() + 2, 536, 46)]},
		{"title": "Jaga toko", "text": "Kalau 3 pelanggan marah, toko tutup. Angka di jam pasir adalah sisa waktu jualan.", "marks": [Rect2(12, _edge() + 2, 216, 46), Rect2(1000, _edge() + 2, 152, 46)]},
		{"title": "Rak dan kuali", "text": "Ambil bahan dari rak, masukkan ke kuali, lalu aduk. Penyembuh Flu terbuat dari Jamur dan Mint. Ayo coba!", "marks": [Rect2(44, 396, 552, 246), _rect_of(ui.cauldrons[0].button)]},
	]


func _outro_pages() -> Array:
	return [
		{"title": "Hebat!", "text": "Ramuan pertamamu terjual. Kamu dapat koin, dan makin cepat melayani makin banyak koinnya."},
		{"title": "Lupa resep?", "text": "Ketuk tombol Resep, atau ketuk pelanggan saat tanganmu kosong.", "marks": [_rect_of(ui.book)]},
		{"title": "Botol salah?", "text": "Ketuk Tong untuk membuang botol yang salah. Menyerahkan ramuan yang salah membuat pelanggan kurang sabar.", "marks": [_rect_of(ui.bin)]},
		{"title": "Jeda", "text": "Tombol jeda menghentikan permainan kapan saja.", "marks": [_rect_of(ui.pause)]},
		{"title": "Selamat berjualan!", "text": "Sekarang waktu dan kesabaran pelanggan mulai berjalan."},
	]


func _coach(pages: Array) -> void:
	coach_pages = pages
	coach_at = 0
	_coach_show()


func _coach_next() -> void:
	coach_at += 1
	if coach_at < coach_pages.size():
		_coach_show()
		return
	close_overlay()
	if guide != null:
		guide.cards_done(model)
		if guide.finished():
			_guide_ended()
	_refresh()


## Satu kartu penjelasan. Lapisannya menahan ketukan lain dan menghentikan waktu.
func _coach_show() -> void:
	close_overlay()
	var info: Dictionary = coach_pages[coach_at]
	overlay = ColorRect.new()
	overlay.color = Color(0, 0, 0, 0)
	overlay.self_modulate.a = 0.0
	overlay.position = Vector2(-640, -360)
	overlay.size = SIZE * 2
	overlay.set_meta("coach", true)
	screen.add_child(overlay)
	var page := Control.new()
	page.position = Vector2(640, 360)
	overlay.add_child(page)
	_refresh_tip("", Rect2())
	_point(ui.pointer, Rect2())
	ui.hint_box.visible = false
	ui.hint.visible = false
	var marks: Array = info.get("marks", [])
	_light(ui.spot, marks)
	# kartu diletakkan di sisi yang tidak menutupi yang disorot
	var made := _card(page, T.t(info.title), T.t(info.text), CARD_TALL)
	var card: Control = made.root
	if marks.is_empty():
		card.position.y = (SIZE.y - CARD_TALL) / 2.0
	else:
		_place_card(made, marks[0].get_center().y < 390.0)
	var last: bool = coach_at == coach_pages.size() - 1
	if coach_pages.size() > 1:
		for i in coach_pages.size():
			_panel(card, Rect2(46 + i * 30, 160, 20, 20), Color("17863A") if i == coach_at else (Color("8A5A2B") if i < coach_at else Color("C9AE80")), "dot", 0.02)
	ui["coach_next"] = _button(card, Rect2(CARD.x - 252, 140, 216, 52), T.t("Mulai" if last and not (guide != null and guide.mid) else "Lanjut"), GOLD, _coach_next, 28, "tap")


## Selama tutorial hanya ketukan yang ditunjuk yang diterima.
func _tutorial_target() -> String:
	if guide == null or model == null:
		return ""
	var target: String = guide.target(model)
	if guide.finished():
		_guide_ended()
		return ""
	return target


func _allowed(key: String) -> bool:
	var want := _tutorial_target()
	return model != null and overlay == null and (want == "" or want == key)


## Ketukan yang tidak punya suara sendiri tetap berbunyi "tap".
func _heard(before: int) -> void:
	if model.events.size() == before:
		audio.play("tap")
	_refresh()


func _tap_customer(i: int) -> void:
	if _allowed("customer") and (guide == null or i == _first_waiting()):
		var before: int = model.events.size()
		var score: int = model.score
		var at: Vector2 = ui.customers[i].button.position + Vector2(122, 90)
		var empty_hand: bool = model.held == ""
		var left: float = model.slots[i].left if model.slots[i] != null else 0.0
		var result: String = model.tap_customer(i)
		match result:
			"served":
				_fx("coin", at + Vector2(0, 70), 150)
				_fx("heart", at, 110)
				_float("+%d" % (model.score - score), at, Color("FFE14D"))
			"wrong":
				_float("−5", at, Color("FF8A9E"))
			"revealed":
				if model.slots[i].left < left:  # mengintip pesanan hantu lagi
					_float("−3", at, Color("FF8A9E"))
		if empty_hand and result == "selected":  # belum ada ramuannya: tampilkan atau tutup resep
			_pin(i)
		_heard(before)


func _add(id: String) -> void:
	if _allowed(id):
		var before: int = model.events.size()
		var on_board: String = model.board
		if model.add_ingredient(id):
			ui.ingredient_pics[id].set_meta("pop", true)
			var crate: Vector2 = ui.ingredients[id].position + Vector2(48, 36)
			if not Data.INGREDIENTS[id].get("chop", false):
				_fly(id, crate, ui.cauldrons[model.selected].button.position + Vector2(75, 40))
			elif model.board != on_board:
				_fly(id, crate, ui.board.position + Vector2(56, 60))
		_heard(before)


func _tap_board() -> void:
	if _allowed("board"):
		var before: int = model.events.size()
		var held: String = model.board
		var hit: bool = model.tap_board()
		var at: Vector2 = ui.board.position + Vector2(56, 60)
		if hit and model.board == "":  # potongan terbang ke kuali yang benar-benar menerimanya
			_fly("bone_chopped", at, ui.cauldrons[model.selected].button.position + Vector2(75, 40))
		elif hit:  # tiap cincangan memercik
			_magic(at, Color("FFB43C"), 56 if model.board == held else 90)
			ui.board_item.set_meta("pop", true)
		_heard(before)


func _tap_cauldron(i: int) -> void:
	if _allowed("cauldron") and (guide == null or i == guide.pot):
		var before: int = model.events.size()
		model.tap_cauldron(i)
		_heard(before)


func _call_model(method: String, key: String) -> void:
	if _allowed(key):
		model.call(method)
		_refresh()


func _tap_smoke() -> void:
	if model and _allowed("smoke"):
		model.tap_smoke()
		_refresh()


func _process(delta: float) -> void:
	if not lesson.is_empty():
		clock += delta
		_point(lesson.pointer, lesson.rect)
	if model == null or (overlay != null and not overlay.has_meta("live")):
		audio.ambience("loop_bubble", 0.0)
		audio.ambience("loop_fire", 0.0)
		return
	clock += delta
	if guide != null:
		guide.keep(model)
	model.tick(delta)
	var second := ceili(model.time_left)
	if second != last_second and second <= 10 and second > 0:
		audio.play("tick")
	last_second = second
	var stars: int = model.star_count()
	if stars > last_stars and not model.finished:
		audio.play("star", 1.0 + 0.12 * stars)
		_fx("sparkle", ui.stars[stars - 1].position + Vector2(19, 19), 120)
	last_stars = stars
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
				for i in model.slots.size():
					if model.slots[i] != null and model.slots[i].type == "dragon":
						_fx("sneeze", ui.customers[i].button.position + Vector2(122, 150), 240)
				if model.burning() >= 0:
					_fx("explosion", ui.cauldrons[model.burning()].button.position + Vector2(75, 60), 200)
				_vibrate()
			"frog":
				_fx("transform", Vector2(270, 540), 280)
			"swap":
				_fx("sparkle", Vector2(270, 540), 260)
				_float(T.t("Rak diacak!"), Vector2(320, 440), Color("D9B3FF"))
			"tidy":
				audio.play("swap", 1.2)
				_fx("sparkle", Vector2(320, 520), 260)
				_float(T.t("Rak rapi lagi!"), Vector2(320, 440), Color("9BE07A"))
	model.events.clear()
	if model.finished:
		show_result()
	else:
		_meet_check()
		_refresh()
	_coach_check()


func _item_name(id: String) -> String:
	if id == "bone_chopped":
		return T.t("Tulang potong")
	return T.t(Data.INGREDIENTS[id].name)


func _refresh() -> void:
	ui.angry.text = "%s %d/%d" % [T.t("Marah"), model.angry, Data.MAX_ANGRY]
	ui.score.text = "%d / %d" % [model.score, model.target(mini(3, model.star_count() + 1))]
	ui.score_bar.value = float(model.score) / model.target(3)
	for i in 3:
		_show(ui.stars[i], "ico_star" if i < model.star_count() else "ico_star_empty")
	ui.time.text = str(ceili(model.time_left))
	var tone: Color = Color("FF8A9E") if model.time_left <= 10.0 and not model.tutorial else CREAM
	if ui.time.get_theme_color("font_color") != tone:  # mengganti tema tiap bingkai mahal
		ui.time.add_theme_color_override("font_color", tone)
	_refresh_customers()
	_refresh_cauldrons()
	_refresh_shelf()
	_refresh_side()
	_refresh_pin()


func _refresh_customers() -> void:
	_refresh_line()
	for i in model.slots.size():
		var w: Dictionary = ui.customers[i]
		var c = model.slots[i]
		for key in ["button", "bubble", "tag", "who", "bar"]:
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
		# Sejajarkan garis mata tanpa memangkas topi tinggi atau antena.
		var lift: float = CUSTOMER_LIFT.get(c.type, 0)
		w.pic.position = Vector2(22 + slide, w.pic.get_meta("baseline") - lift)
		w.who.text = T.t(info.name)
		var recipe: Dictionary = Data.RECIPES[c.recipe]
		w.order.text = T.t(recipe.name) if c.revealed else T.t("??? Ketuk!")
		_show(w.icon, "potion_" + c.recipe if c.revealed else "")
		w.book.visible = c.revealed
		var ratio: float = c.left / c.max
		w.bar.value = ratio
		w.bar.set_meta("color", Color("5FE070") if ratio > 0.6 else (Color("FFC53A") if ratio >= 0.3 else Color("FF4A5E")))


## Orang di barisan datang satu per satu sambil berjalan, dan maju saat ada tempat kosong.
func _refresh_line() -> void:
	var since: Array = ui.line_since
	while ui.line_queue > model.queue.size():  # yang terdepan sudah maju ke meja
		ui.line_queue -= 1
		since.pop_front()
	var cap: int = 0 if model.tutorial and not model.hold else mini(ui.line.size(), mini(model.queue.size(), (model.number + 1) / 2))
	since.resize(mini(since.size(), cap))
	var full: bool = model.slots.all(func(s): return s != null)
	if full and since.size() < cap and (since.is_empty() or model.elapsed - since[-1] >= LINE_GAP):
		since.append(model.elapsed)
	for k in ui.line.size():
		var pic: Control = ui.line[k]
		if k >= since.size():
			_show(pic, "")
			continue
		var left: float = clampf(1.0 - (model.elapsed - since[k]) / Level.ARRIVE_TIME, 0.0, 1.0)
		pic.position.x = pic.get_meta("home") - left * 140.0
		_show(pic, "customer_%s_%s" % [model.queue[k].customer, "walk" if left > 0.0 else "idle"])


func _refresh_cauldrons() -> void:
	var cooking := 0
	var burning := 0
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
		w.pic.set_meta("selected", i == model.selected and model.cauldrons.size() > 1)
		cooking += int(c.state in [Cauldron.BREWING, Cauldron.READY])
		burning += int(c.on_fire > 0.0)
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
		w.tag.visible = text != ""  # kapsul mengikuti jumlah baris
		var tall := 48.0 if "\n" in text else 30.0
		w.tag.position = Vector2(11, 103 - tall / 2.0)
		w.tag.size = Vector2(128, tall)
		w.bar.visible = progress >= 0.0
		w.bar.value = progress
	audio.ambience("loop_bubble", minf(1.0, cooking * 0.5))
	audio.ambience("loop_fire", 1.0 if burning > 0 else minf(0.5, cooking * 0.25))


func _refresh_shelf() -> void:
	# bahan yang diminta: Buku Resep Pintar
	var wanted: Array = []
	if model.upgrades.get("book", 0) > 0 and model.focus_slot >= 0 and model.slots[model.focus_slot] != null \
			and model.slots[model.focus_slot].revealed:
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
	ui.heat.set_meta("icon", "ico_fire_big" if sel.heat == "high" else "ico_fire")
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
	ui.hand.text = T.t("Tangan kosong") if model.held == "" else T.t(Data.RECIPES[model.held].name if good else "Gagal")

	var smoking: bool = model.smoke > 0.0
	ui.smoke.visible = smoking
	ui.smoke.text = T.t("Usir asap (%d)") % maxi(0, model.wipes_needed() - model.smoke_taps)
	for cloud in ui.smoke_fx:
		cloud.visible = smoking
	var target := _tutorial_target()
	if target == "cards":  # kartu segera terbuka; "Tunggu pelanggan" hanya kalau memang belum ada orang
		target = "" if guide.mid or guide.stage() == "done" or not model.waiting().is_empty() else "wait"
	var buttons := {"stir": ui.stir, "empty": ui.empty, "bin": ui.bin, "heat": ui.heat}
	var blink := 0.75 + 0.25 * absf(sin(clock * 6.0))
	for key in buttons:
		buttons[key].modulate = Color(blink, blink, blink) if key == target else Color.WHITE
	for i in ui.cauldrons.size():
		ui.cauldrons[i].button.modulate = Color(blink, blink, blink) if target == "cauldron" and i == guide.pot else Color.WHITE
	for w in ui.customers:
		w.pic.modulate = Color.WHITE
	var rect := _guide_rect(target)
	if ui.has("tip") and overlay == null:
		if guide == null or target == "":
			_light(ui.spot, [], 0.0)
		elif target == "wait":  # tidak ada yang diketuk: cukup tunjukkan kuali yang sedang bekerja
			_light(ui.spot, [] if model.cauldrons[guide.pot].state == Cauldron.EMPTY else [_rect_of(ui.cauldrons[guide.pot].button)], 0.0)
		elif rect.size != Vector2.ZERO:
			_light(ui.spot, [rect])
		_point(ui.pointer, rect if guide != null else Rect2())
		_refresh_tip(target, rect)
	ui.hint.text = "" if guide != null else _hint()
	ui.hint_box.visible = ui.hint.text != "" and ui.pin == null  # tempatnya sama dengan kartu resep
	ui.hint.visible = ui.hint_box.visible


func _first_waiting() -> int:
	if guide != null:
		return guide.customer(model)
	var w: Array = model.waiting()
	return -1 if w.is_empty() else w[0]


func _hint() -> String:
	if model.frog > 0.0:
		return T.t("Kamu jadi kodok!")
	return ""


## [apa yang harus dilakukan, kenapa] untuk ketukan berikutnya.
func _step(target: String) -> Array:
	var pot = model.cauldrons[guide.pot]
	var slot := _first_waiting()
	var id: String = model.slots[slot].recipe if slot >= 0 else guide.recipe
	var potion: String = T.t(Data.RECIPES[id].name)
	var parts := " + ".join(Data.RECIPES[id].items.map(_item_name))
	match target:
		"wait":
			if guide.stage() == "burn" and pot.state != Cauldron.EMPTY:
				return [T.t("Jangan diambil dulu!"), T.t("Lihat kualinya: ramuan matang yang dibiarkan terlalu lama akan gosong.")]
			if slot < 0:
				return [T.t("Tunggu pelanggan"), T.t("Pelanggan sedang datang. Pesanannya akan muncul di atas kepalanya.")]
			return [T.t("Tunggu, sedang direbus"), T.t("Kuali butuh waktu. Batang di bawah kuali menunjukkan sisa waktunya.")]
		"customer":
			if slot >= 0 and not model.slots[slot].revealed:
				return [T.t("Ketuk hantu ini"), T.t("Pesanan hantu tersembunyi. Buka dulu supaya kamu tahu harus meracik apa.")]
			if model.held != "" or pot.state == Cauldron.READY:
				return [T.t("Serahkan ramuannya"), T.t("%s sudah matang. Ketuk pemesannya supaya kamu dapat koin.") % potion]
			return [T.t("Ketuk pelanggan ini"), T.t("Dia memesan %s. Ketuk dia untuk memilih pesanan yang akan kamu masak.") % potion]
		"cauldron":
			if pot.on_fire > 0.0:
				return [T.t("Ketuk kuali (%d× lagi)") % maxi(1, model.wipes_needed() - pot.fire_taps), T.t("Kualinya terbakar kena bersin Naga. Ketuk sampai apinya padam.")]
			if pot.state == Cauldron.DIRTY:
				return [T.t("Ketuk kuali sampai bersih"), T.t("Ramuan gosong mengotori kuali. Kuali kotor tidak bisa dipakai memasak.")]
			return [T.t("Ketuk kuali"), T.t("Ambil botolnya supaya kuali kosong dan bisa dipakai lagi.")]
		"stir":
			return [T.t("Ketuk ADUK"), T.t("Semua bahan %s sudah masuk. Mengaduk memulai proses merebus.") % potion]
		"empty":
			return [T.t("Ketuk Kosongkan"), T.t("Anggap bahan tadi salah. Kosongkan membuang isi kuali supaya bisa mulai lagi.")]
		"bin":
			return [T.t("Ketuk Tong"), T.t("Botol di tanganmu bukan pesanannya. Buang supaya tanganmu kosong lagi.")]
		"heat":
			var high: bool = pot.heat == "low"
			return [T.t("Ganti ke api besar" if high else "Ganti ke api kecil"), T.t("%s harus dimasak dengan api %s. Api yang salah membuatnya gagal.") % [potion, T.t("besar" if high else "kecil")]]
		"board":
			if model.board == "bone":
				return [T.t("Ketuk talenan (%d× lagi)") % maxi(1, model.chops_needed() - model.chops), T.t("Tulang utuh tidak bisa direbus. Potong dulu sampai jadi potongan.")]
			return [T.t("Ketuk talenan sekali lagi"), T.t("Potongan sudah siap. Ketukan ini memasukkannya ke kuali.")]
		"smoke":
			return [T.t("Ketuk tombol sapu"), T.t("Racikan gagal bisa jadi asap yang menutupi bahan. Sapu sampai bersih.")]
	if guide.stage() == "wrong":
		return [T.t("Ketuk Mint"), T.t("Latihan memperbaiki kesalahan: anggap Mint ini bahan yang salah.")]
	if target == "bone":
		return [T.t("Ketuk Tulang"), T.t("%s butuh tulang potong. Tulang harus ke talenan dulu.") % potion]
	if model.witch_here():
		return [T.t("Ketuk %s") % _item_name(target), T.t("Resep %s: %s. Raknya teracak, jadi cari gambarnya.") % [potion, parts]]
	return [T.t("Ketuk %s") % _item_name(target), T.t("Resep %s: %s. Masukkan bahannya ke kuali satu per satu.") % [potion, parts]]


# ---------------------------------------------------------------- jeda, buku, hasil

func _clear_style(b: Button) -> void:
	for state in ["normal", "hover", "focus", "pressed", "disabled"]:
		b.add_theme_stylebox_override(state, StyleBoxEmpty.new())


func _new_overlay(title: String, sheet: Rect2) -> Control:
	close_overlay()
	stage.pop = true
	audio.play("popup")
	overlay = ColorRect.new()
	overlay.color = Color(0.1, 0.06, 0.15, 0.93)
	overlay.position = Vector2(-640, -360)
	overlay.size = SIZE * 2
	overlay.self_modulate.a = 0.0
	screen.add_child(overlay)
	stage.dim(overlay)
	var page := Control.new()
	page.scale = Vector2.ONE / maxf(1.0, screen.scale.y)  # jendela tetap utuh di layar yang diperbesar
	page.position = Vector2(640, 360) * (Vector2(2, 2) - page.scale)
	overlay.add_child(page)
	_panel(page, sheet, CREAM, "paper")
	_ribbon(page, Rect2(sheet.get_center().x - 260, sheet.position.y - 46, 520, 94), title, PINK, 42)
	return page


func close_overlay() -> void:
	if overlay:
		overlay.queue_free()
		overlay = null


func pause() -> void:
	if model == null or model.finished or (overlay != null and not overlay.has_meta("live")):
		return
	var page := _new_overlay(T.t("Jeda"), Rect2(410, 130, 460, 490))
	_medal(page, Vector2(640, 200), 170, "ico_play", T.t("Lanjut"), GOLD, close_overlay, "tap", 28).set_meta("ink", true)
	_medal(page, Vector2(540, 430), 116, "ico_replay", T.t("Ulang"), WOOD, start_level.bind(level_no), "door", 23).set_meta("ink", true)
	_medal(page, Vector2(740, 430), 116, "ico_map", T.t("Keluar"), WOOD, show_map, "back", 23).set_meta("ink", true)


## Buku resep: waktu tetap berjalan.
func show_book() -> void:
	if model == null or overlay != null or _tutorial_target() != "":
		return
	var page := _new_overlay(T.t("Buku Resep"), Rect2(50, 62, 1180, 566))
	page.position.y += 46.0
	audio.play("page")
	overlay.set_meta("live", true)
	var wanted: Array = []
	for c in model.slots:
		if c != null and c.revealed:
			wanted.append(c.recipe)
	var k := 0
	for id in Data.RECIPES:
		_recipe_card(page, Vector2(78 + (k % 3) * 378, 128 + (k / 3) * 120), id, id in wanted)
		k += 1
	_medal(page, Vector2(1190, 14), 88, "ico_cross", "", WOOD, close_overlay, "page")


## Kartu satu resep: botol, nama, api, dan bahan bernama. Yang sedang dipesan disorot.
func _recipe_card(parent: Control, at: Vector2, id: String, wanted: bool) -> void:
	var recipe: Dictionary = Data.RECIPES[id]
	var open: bool = recipe.unlock <= level_no
	_panel(parent, Rect2(at, Vector2(368, 114)), Color("FFCF4D") if wanted else (Color("E6C890") if open else Color("BBA98C")), "pad", -0.04)
	if not open:
		_icon(parent, at + Vector2(46, 56), 54, "ico_lock")
		_ink(parent, Rect2(at + Vector2(92, 30), Vector2(260, 30)), "? ? ?", 26)
		_ink(parent, Rect2(at + Vector2(92, 62), Vector2(260, 24)), T.t("buka di level %d") % recipe.unlock, 17)
		return
	_image(parent, Rect2(at + Vector2(8, 16), Vector2(68, 82)), "potion_" + id).set_meta("sway", 0.0)
	_ink(parent, Rect2(at + Vector2(86, 4), Vector2(178, 30)), T.t(recipe.name), 22, false)
	if level_no >= 4:
		var high: bool = recipe.heat == "high"
		_icon(parent, at + Vector2(286, 19), 30 if high else 20, "ico_fire")
		_ink(parent, Rect2(at + Vector2(303, 5), Vector2(60, 28)), T.t("besar" if high else "kecil"), 17, false)
	for j in recipe.items.size():
		var x: float = 114.0 + j * 76.0
		var item: String = recipe.items[j]
		if j > 0:
			_ink(parent, Rect2(at + Vector2(x - 46, 44), Vector2(16, 34)), "+", 22)
		_icon(parent, at + Vector2(x, 61), 50, "ing_" + item)
		_ink(parent, Rect2(at + Vector2(x - 32, 87), Vector2(64, 22)), T.t("Potong") if item == "bone_chopped" else _item_name(item), 14)
	if wanted:
		_panel(parent, Rect2(at + Vector2(294, 80), Vector2(70, 28)), PINK, "pill", -0.02)
		_label(parent, Rect2(at + Vector2(302, 81), Vector2(62, 26)), T.t("Dipesan"), 12)


# ---------------------------------------------------------------- kartu resep cepat
func _pin(slot: int) -> void:
	var c = model.slots[slot]
	if _tutorial_target() != "" or c == null or not c.revealed:
		return
	pin_slot = -1 if pin_slot == slot else slot
	audio.play("page")
	_refresh()


func _unpin() -> void:
	pin_slot = -1
	_refresh()


## Resep pesanan menempel di bawah rak; bahan yang sudah masuk kuali terpilih diberi centang.
func _refresh_pin() -> void:
	var c = model.slots[pin_slot] if pin_slot >= 0 else null
	if c == null or not c.revealed or c.state != "waiting":  # pelanggannya sudah dilayani atau pergi
		pin_slot = -1
	var key: String = "" if pin_slot < 0 else "%d:%s" % [pin_slot, c.recipe]
	if key != pin_key:
		pin_key = key
		if ui.pin:
			ui.pin.queue_free()
			ui.pin = null
		if key != "":
			_build_pin(c.recipe)
	if ui.pin == null:
		return
	var pot = model.cauldrons[model.selected]
	var inside: Array = pot.items.duplicate() if pot.state == Cauldron.FILLED else []
	for mark: Dictionary in ui.pin.get_meta("marks"):
		var found := inside.find(mark.item)
		mark.check.visible = found >= 0
		if found >= 0:
			inside.remove_at(found)
	var heat: Control = ui.pin.get_meta("heat") if ui.pin.has_meta("heat") else null
	if heat:
		heat.visible = pot.heat == Data.RECIPES[c.recipe].heat


func _build_pin(id: String) -> void:
	var recipe: Dictionary = Data.RECIPES[id]
	var box := Control.new()
	box.mouse_filter = MOUSE_FILTER_IGNORE
	screen.add_child(box)
	ui.pin = box
	box.position.y = -368.0  # di atas meja layan, supaya tidak terpotong di layar yang diperbesar
	var fire: bool = level_no >= 4
	var wide: float = 250.0 + recipe.items.size() * 92.0 + (104.0 if fire else 0.0) + 56.0
	var x: float = 16.0
	var panel := _panel(box, Rect2(x, 660, wide, 46), CREAM, "pad", 0.06)
	panel.mouse_filter = MOUSE_FILTER_IGNORE
	_image(box, Rect2(x + 12, 658, 40, 48), "potion_" + id).set_meta("sway", 0.0)
	_ink(box, Rect2(x + 58, 661, 180, 44), T.t(recipe.name), 21, false)
	var marks: Array = []
	for j in recipe.items.size():
		var at: float = x + 262.0 + j * 92.0
		if j > 0:
			_ink(box, Rect2(at - 52, 661, 16, 44), "+", 24)
		_icon(box, Vector2(at, 683), 48, "ing_" + recipe.items[j]).set_meta("vfx", true)
		var check := _icon(box, Vector2(at + 24, 696), 26, "ico_check")
		marks.append({"item": recipe.items[j], "check": check})
	var heat: Control = null
	if fire:
		var at: float = x + 250.0 + recipe.items.size() * 92.0
		var high: bool = recipe.heat == "high"
		_icon(box, Vector2(at + 16, 683), 36 if high else 24, "ico_fire")
		_ink(box, Rect2(at + 34, 661, 62, 44), T.t("besar" if high else "kecil"), 18, false)
		heat = _icon(box, Vector2(at + 28, 698), 22, "ico_check")
	_medal(box, Vector2(x + wide - 24, 662), 42, "ico_cross", "", WOOD, _unpin, "back")
	box.set_meta("marks", marks)
	box.set_meta("heat", heat)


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
	stage.glow(_area(Rect2(240, -20, 800, 520)), Color(1.0, 0.8, 0.3, 0.5) if won else Color(0.5, 0.5, 1.0, 0.28))
	_ribbon(screen, Rect2(290, 22, 700, 112), T.t("Level Selesai!" if won else "Gagal"), PINK if won else Color("6E6AA8"), 54)
	var row := _star_row(screen, Vector2(640, 224), 128, 0)
	for i in got:
		var show_star := screen.create_tween()
		show_star.tween_interval(0.7 + i * 0.4)
		show_star.tween_callback(func():
			row[i].set_meta("spin", stage.clock)
			_show(row[i], "ico_star")
			audio.play("star", 1.0 + 0.13 * i)
			_fx("sparkle", row[i].position + Vector2(64, 64), 200))
	_panel(screen, Rect2(330, 326, 620, 200), CREAM, "paper")
	_ink(screen, Rect2(390, 348, 500, 70), T.t("Penjualan %d (target %d)") % [score, need], 30)
	_panel(screen, Rect2(440, 426, 400, 64), Color("35207A"), "pill", -0.03)
	_icon(screen, Vector2(482, 458), 50, "coin")
	_label(screen, Rect2(508, 426, 310, 64), T.t("Koin didapat %d") % gain.coins, 27)
	var next: bool = n < 15 and save.unlocked(n + 1)
	var x := 270.0 if next else 460.0
	_medal(screen, Vector2(x, 562), 112, "ico_map", T.t("Peta"), WOOD, show_map, "tap", 23)
	_medal(screen, Vector2(x + 180, 562), 112, "ico_replay", T.t("Ulang"), WOOD, start_level.bind(n), "door", 23)
	_medal(screen, Vector2(x + 360, 562), 112, "ico_hammer", T.t("Bengkel"), WOOD, show_shop, "tap", 23)
	if next:
		_button(screen, Rect2(750, 562, 350, 126), T.t("Lanjut"), GOLD, show_brief.bind(n + 1), 42, "tap", "ico_play").set_meta("pulse", true)
	if won:
		_fx("confetti", Vector2(640, 200), 520)
