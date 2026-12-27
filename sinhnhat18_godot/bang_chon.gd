class_name BangChon
extends Control
# Mot bang chon (menu chinh, tam dung, cai dat) giong menu_loop ben Python:
# chuot, cham, hoac W/S + ENTER. chon.call(i) khi chon (-1 = ESC).

var tieu_de := ""
var phu := ""
var muc: Array = []
var bat: Array = []
var cho_thoat := true
var tac_gia := false
var nen_toi := false
var sel := 0
var chon: Callable
var chinh: Callable           # chinh.call(i, +1/-1) cho man cai dat (phim trai/phai)
var f_nho: Font
var f_dam: Font
var _t0 := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	f_nho = load("res://font/DejaVuSans.ttf")
	f_dam = load("res://font/DejaVuSans-Bold.ttf")


func dat(td: String, p: String, m: Array, b: Array, thoat: bool) -> void:
	tieu_de = td
	phu = p
	muc = m
	bat = b
	cho_thoat = thoat
	sel = 0
	for i in bat.size():
		if bat[i]:
			sel = i
			break
	_t0 = Time.get_ticks_msec()
	queue_redraw()


func _dt() -> bool:
	return OS.has_feature("mobile") or OS.get_environment("SN18_DT") != ""


func o_muc(i: int) -> Rect2:
	var W := size.x
	var Hh := size.y
	var w := W * (.46 if _dt() else .34)
	var h := Hh * (.085 if _dt() else .070)
	var buoc := Hh * (.100 if _dt() else .082)
	return Rect2(W / 2 - w / 2, Hh * .36 + i * buoc, w, h)


func _process(_d: float) -> void:
	if size.y < 50:
		size = get_viewport_rect().size
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if Time.get_ticks_msec() - _t0 < 250:
		return
	var p = null
	if e is InputEventMouseMotion:
		for i in muc.size():
			if bat[i] and o_muc(i).has_point(e.position):
				sel = i
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		p = e.position
	if e is InputEventScreenTouch and e.pressed:
		p = e.position
	if p != null:
		for i in muc.size():
			if bat[i] and o_muc(i).has_point(p):
				sel = i
				_chon(i)
				return
	accept_event()


func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventKey and e.pressed and not e.echo):
		return
	if Time.get_ticks_msec() - _t0 < 250:
		return
	match e.keycode:
		KEY_ESCAPE:
			if cho_thoat:
				_chon(-1)
		KEY_UP, KEY_W:
			for _i in muc.size():
				sel = (sel - 1 + muc.size()) % muc.size()
				if bat[sel]:
					break
		KEY_DOWN, KEY_S:
			for _i in muc.size():
				sel = (sel + 1) % muc.size()
				if bat[sel]:
					break
		KEY_LEFT, KEY_A:
			if chinh.is_valid():
				chinh.call(sel, -1)
		KEY_RIGHT, KEY_D:
			if chinh.is_valid():
				chinh.call(sel, 1)
		KEY_ENTER, KEY_SPACE, KEY_E, KEY_KP_ENTER:
			if sel >= 0 and sel < bat.size() and bat[sel]:
				_chon(sel)
	get_viewport().set_input_as_handled()


func _chon(i: int) -> void:
	_t0 = Time.get_ticks_msec()
	if chon.is_valid():
		chon.call(i)


func _chu(s: String, at: Vector2, sz: int, col: Color, f: Font = null) -> void:
	if f == null:
		f = f_nho
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
	draw_string(f, Vector2(at.x - w / 2 + 2, at.y + 2), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, Color(0, 0, 0, col.a * .8))
	draw_string(f, Vector2(at.x - w / 2, at.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col)


func _draw() -> void:
	var W := size.x
	var Hh := size.y
	if Hh < 50:
		return
	if nen_toi:
		draw_rect(Rect2(0, 0, W, Hh), Color(0, 0, 0, 185 / 255.0))
	_chu(tieu_de, Vector2(W / 2, Hh * .19), int(Hh / 11), Color8(226, 220, 208), f_dam)
	if phu != "":
		_chu(phu, Vector2(W / 2, Hh * .27), int(maxf(13, Hh / 38)), Color8(126, 122, 120))
	var sz := int(maxf(16, Hh / 28))
	for i in muc.size():
		var r := o_muc(i)
		var col: Color
		if not bat[i]:
			col = Color8(74, 72, 70)
		elif i == sel:
			col = Color8(246, 240, 226)
			draw_rect(r, Color(1, 1, 1, 26 / 255.0))
			draw_rect(r, Color8(214, 206, 190), false, 2.0)
		else:
			col = Color8(162, 158, 152)
		_chu(muc[i], Vector2(r.position.x + r.size.x / 2, r.position.y + r.size.y / 2 + sz * .36), sz, col)
	var goi_y := "chạm để chọn" if _dt() else "bấm chuột hoặc W/S + ENTER"
	if cho_thoat:
		goi_y += "  ·  ESC quay lại" if not _dt() else ""
	_chu(goi_y, Vector2(W / 2, Hh * .90), int(maxf(12, Hh / 44)), Color8(112, 110, 108))
	if tac_gia:
		_chu("một trò chơi của  khoichide9A8", Vector2(W / 2, Hh * .955), int(maxf(12, Hh / 44)),
				Color8(104, 100, 98))
