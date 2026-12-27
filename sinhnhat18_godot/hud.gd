extends Control
# Chu, thanh do va nut cam ung (giong ban dien thoai cua ban Python).

var game
var f_nho: Font
var f_vua: Font
# nut cam ung: id, x (phan W), y (phan H), ban kinh (phan H), chu
const NUT := [
	["ban", .895, .66, .105, "Bắn"],
	["dung", .765, .80, .078, "Dùng"],
	["nhay", .925, .40, .066, "Nhảy"],
	["ngoi", .800, .54, .060, "Ngồi"],
	["dung2", .955, .085, .045, "II"],
]
const GAT := [.15, .70, .115]
const THANH_DO_AN := 4.0
var ngon := {}              # chi so ngon tay -> vai tro
var gat_tam := Vector2.ZERO
var gat_d := Vector2.ZERO
var bam := {}
var td_t := 0.0             # lan cuoi dung thanh do
var td_k := 0.0             # 0 hien, 1 da tut
var td_dau := ""
var o_rect := []            # khung tung o thanh do
var doi_rect := Rect2()
var mui_rect := Rect2()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	f_nho = load("res://font/DejaVuSans.ttf")
	f_vua = load("res://font/DejaVuSans-Bold.ttf")


func _process(dt: float) -> void:
	if size != get_viewport_rect().size:
		size = get_viewport_rect().size
	# thanh do tu tut xuong sau 4 giay khong cham
	var dau := str(game.hand) + str(game.slots.map(func(s): return s["have"]))
	if dau != td_dau:
		td_dau = dau
		td_t = game.t_tong
	var muc := 1.0 if (game.dien_thoai and game.t_tong - td_t >= THANH_DO_AN) else 0.0
	td_k += clampf(muc - td_k, -dt * 4.0, dt * 4.0)
	# can gat
	if game.dien_thoai:
		var r := size.y * GAT[2]
		var v := gat_d / r
		if v.length() < .28:
			v = Vector2.ZERO
		game.go["move"] = Vector2(v.x, -v.y).limit_length(1.0)
		game.go["sprint"] = v.length() > 1.15 and v.y < 0
	queue_redraw()


func _vi_tri_nut(n) -> Array:
	return [Vector2(size.x * n[1], size.y * n[2]), size.y * n[3]]


func _input(ev: InputEvent) -> void:
	if not game.dien_thoai:
		return
	if not (ev is InputEventScreenTouch or ev is InputEventScreenDrag):
		return
	ev = make_input_local(ev)
	var p: Vector2 = ev.position
	if ev is InputEventScreenTouch:
		if ev.pressed:
			_cham_xuong(ev.index, p)
		else:
			_tha(ev.index, p)
	else:
		var n = ngon.get(ev.index)
		if n == null:
			return
		if n["vai"] == "gat":
			gat_d = (p - gat_tam).limit_length(size.y * GAT[2] * 1.3)
		elif n["vai"] == "nhin":
			game.go["look"] += ev.relative * 1.25
			n["di"] += ev.relative.length()
		elif n["vai"] == "mo" and n["y0"] - p.y > size.y * .04:
			td_t = game.t_tong
			n["vai"] = "o"


func _cham_xuong(i: int, p: Vector2) -> void:
	for n in NUT:
		var vt := _vi_tri_nut(n)
		if p.distance_to(vt[0]) < vt[1] * 1.15:
			ngon[i] = {"vai": "nut", "id": n[0]}
			bam[n[0]] = true
			match n[0]:
				"dung": game.go["dung"] = true
				"nhay": game.go["nhay"] = true
				"ngoi": game.crouch = not game.crouch
				"dung2": game.toast("Bản thử: chưa có màn tạm dừng", 2.0)
			return
	if td_k > .3 and p.y > size.y * .84 and absf(p.x - size.x / 2) < size.x * .22:
		ngon[i] = {"vai": "mo", "y0": p.y}
		return
	if td_k < .3:
		if doi_rect.grow(6).has_point(p):
			game.doi_tay()
			td_t = game.t_tong
			ngon[i] = {"vai": "o"}
			return
		for k in o_rect.size():
			if o_rect[k].grow(4).has_point(p):
				game.chon_o(k)
				td_t = game.t_tong
				ngon[i] = {"vai": "o"}
				return
	if p.x < size.x * .42:
		ngon[i] = {"vai": "gat"}
		gat_tam = p
		gat_d = Vector2.ZERO
	else:
		ngon[i] = {"vai": "nhin", "di": 0.0, "t": game.t_tong}


func _tha(i: int, p: Vector2) -> void:
	var n = ngon.get(i)
	if n == null:
		return
	ngon.erase(i)
	match n["vai"]:
		"gat":
			gat_d = Vector2.ZERO
		"nut":
			bam.erase(n["id"])
		"mo":
			td_t = game.t_tong
		"nhin":
			if n["di"] < 14 and game.t_tong - n["t"] < .28:
				game.go["dung"] = true


# ------------------------------------------------------------------ ve
func _chu(s: String, p: Vector2, sz: int, col: Color, giua := true, f: Font = null) -> void:
	if f == null:
		f = f_nho
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
	var x := p.x - w / 2 if giua else p.x
	draw_string(f, Vector2(x + 1, p.y + 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, Color(0, 0, 0, col.a))
	draw_string(f, Vector2(x, p.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col)


func _draw() -> void:
	if size.y < 50:
		return
	var W := size.x
	var Hh := size.y
	var szn := int(Hh * .028)
	# muc tieu + fps
	_chu("▸  " + game.objective, Vector2(14, Hh * .045), szn, Color(.92, .9, .86), false)
	_chu("%d FPS" % Engine.get_frames_per_second(), Vector2(W * .80, Hh * .045), szn,
			Color(.6, .9, .6), false)
	if game.prompt != "":
		_chu(game.prompt, Vector2(W / 2, Hh * .62), int(Hh * .032), Color(.96, .94, .86))
	if game.toast_t > 0:
		var a := clampf(game.toast_t / .5, 0.0, 1.0)
		_chu(game.toast_txt, Vector2(W / 2, Hh * .80), int(Hh * .03), Color(.94, .86, .6, a))
	# den pin
	if game.torch_hand() != null:
		_chu("Đèn %s · pin %d%% · dự phòng %d" % ["BẬT" if game.torch_on else "tắt",
				int(clampf(game.torch_batt / 210.0, 0, 1) * 100), game.batt],
				Vector2(14, Hh * .86), szn, Color(.9, .88, .8), false)
	# tam ngam
	draw_circle(Vector2(W / 2, Hh / 2), 2.0, Color(1, 1, 1, .7))
	_ve_thanh_do(W, Hh)
	if game.dien_thoai:
		_ve_cam_ung(W, Hh)


func _ve_thanh_do(W: float, Hh: float) -> void:
	var n: int = game.slots.size()
	var bw := Hh * .074
	var gap := Hh * .008
	var tot := n * bw + (n - 1) * gap + (gap * 3 + bw if game.dien_thoai else 0.0)
	var x0 := W / 2 - tot / 2
	var yy := Hh * .905 + td_k * (Hh * .095 + 6)
	var nhap := .5 + .5 * sin(game.t_tong * 3.0)
	o_rect = []
	for i in n:
		var r := Rect2(x0 + i * (bw + gap), yy, bw, bw)
		o_rect.append(r)
		var st: Dictionary = game.slots[i]
		var isR: bool = game.hand["R"] == i
		var isL: bool = game.hand["L"] == i and i != 0
		draw_rect(r, Color(0, 0, 0, .59 if (isL or isR) else .37))
		if isR:
			draw_rect(r.grow(2), Color(.89, .2, .17) if game.dien_thoai else Color(.93, .91, .85), false, 3)
		elif isL:
			draw_rect(r.grow(1), Color(.51, .69, .86), false, 2)
		elif game.dien_thoai and st["have"]:
			var c := (90 + 120 * nhap) / 255.0
			draw_rect(r, Color(c, c, c), false, 2)
		else:
			draw_rect(r, Color(.33, .32, .31), false, 1)
		_chu(str(i + 1), r.position + Vector2(4, Hh * .02), int(Hh * .018), Color(.6, .58, .55), false)
		if st["have"] and st["id"] != "tay":
			_ve_icon(st["id"], r.get_center(), bw)
	if game.dien_thoai:
		doi_rect = Rect2(x0 + n * (bw + gap) + gap * 2, yy, bw, bw)
		draw_rect(doi_rect, Color(.12, .31, .67, .67))
		draw_rect(doi_rect, Color(.47, .67, .94), false, 2)
		_ve_mui_xoay(doi_rect.get_center(), bw * .30, Color(.93, .94, .98))
	if td_k > .5:
		var a := (110 + 120 * (.5 + .5 * sin(game.t_tong * 4.0))) / 255.0
		var c := Vector2(W / 2, Hh * .955)
		for j in 2:
			var y0 := c.y - j * Hh * .026
			draw_polyline([Vector2(c.x - Hh * .036, y0 + Hh * .015), Vector2(c.x, y0),
					Vector2(c.x + Hh * .036, y0 + Hh * .015)], Color(.94, .93, .89, a), 4)
	if td_k > .3:
		o_rect = []
		doi_rect = Rect2()


func _ve_icon(id: String, c: Vector2, bw: float) -> void:
	if id == "den":
		var s := bw * .5
		draw_rect(Rect2(c.x - s * .55, c.y - s * .14, s * .7, s * .28), Color(.35, .35, .38))
		draw_colored_polygon([Vector2(c.x + s * .15, c.y - s * .14), Vector2(c.x + s * .5, c.y - s * .3),
				Vector2(c.x + s * .5, c.y + s * .3), Vector2(c.x + s * .15, c.y + s * .14)], Color(.55, .55, .6))
		draw_circle(Vector2(c.x + s * .5, c.y), s * .2, Color(1, .95, .7))
	else:
		_chu(game.slots.filter(func(s): return s["id"] == id)[0]["label"].left(3), c + Vector2(0, bw * .1),
				int(bw * .28), Color(.9, .88, .8))


func _ve_mui_xoay(c: Vector2, r: float, col: Color) -> void:
	for a0 in [0.25, PI + 0.25]:
		var pts := PackedVector2Array()
		for t in 11:
			var a: float = a0 + t * 2.3 / 10.0
			pts.append(c + Vector2(cos(a), -sin(a)) * r)
		draw_polyline(pts, col, 3)
		var a: float = a0 + 2.3
		var e := pts[10]
		var tg := Vector2(-sin(a), -cos(a))
		var nm := Vector2(cos(a), -sin(a))
		var k := r * .45
		draw_colored_polygon([e + tg * k, e + nm * k * .6, e - nm * k * .6], col)


func _ve_cam_ung(W: float, Hh: float) -> void:
	# can gat
	var gc := Vector2(W * GAT[0], Hh * GAT[1])
	var gr := Hh * GAT[2]
	var tam := gat_tam if ngon.values().any(func(n): return n["vai"] == "gat") else gc
	draw_circle(tam, gr, Color(1, 1, 1, .08))
	draw_arc(tam, gr, 0, TAU, 40, Color(1, 1, 1, .25), 2)
	draw_circle(tam + gat_d, gr * .42, Color(1, 1, 1, .2))
	for n in NUT:
		var vt := _vi_tri_nut(n)
		var on: bool = bam.has(n[0]) or (n[0] == "ngoi" and game.crouch)
		draw_circle(vt[0], vt[1], Color(1, 1, 1, .22 if on else .08))
		draw_arc(vt[0], vt[1], 0, TAU, 40, Color(1, 1, 1, .3), 2)
		_chu(n[4], vt[0] + Vector2(0, Hh * .01), int(Hh * .026), Color(1, 1, 1, .8))
