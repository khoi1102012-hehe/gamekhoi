extends Control
# Chu, thanh do, man o khoa / ket, to giay va nut cam ung (giong ban Python).

var game
var f_nho: Font
var f_dam: Font
const NUT := [
	["ban", .895, .66, .105, "Bắn"],
	["dung", .765, .80, .078, "Dùng"],
	["nhay", .925, .40, .066, "Nhảy"],
	["ngoi", .800, .54, .060, "Ngồi"],
	["dung2", .955, .085, .045, "II"],
]
const GAT := [.15, .70, .115]
const THANH_DO_AN := 4.0
const PHIM_DT := [["[E] / chuột", "[Dùng]"], ["[E]", "[Dùng]"], ["[F]", "[chạm lại ô đèn]"],
		["[G]", "[chạm lại ô đèn]"], ["[R]", "[chạm lại ô đèn]"], ["Nhấn R", "Chạm lại ô đèn"],
		["R nạp đạn", "chạm lại ô súng: nạp đạn"], ["[Shift]", "[Ngồi]"], ["[Space]", "[Nhảy]"],
		["bấm chuột để ném", "bấm Ném để ném"], ["[C]", "[ô xanh]"], ["C để đảo tay", "ô xanh để đảo tay"], ["Bấm  E", "Bấm  Dùng"],
		["chuột trái", "chạm"], ["chuột để", "chạm để"]]
const MAU_NOI := {"Cổng": Color8(226, 66, 54), "Minh": Color8(150, 185, 235), "Thảo": Color8(236, 160, 175),
		"Khoa": Color8(160, 215, 170), "Đầu Lâu": Color8(226, 220, 198), "Bộ Xương": Color8(226, 220, 198),
		"Chúa Quỷ": Color8(228, 64, 48), "Con quái": Color8(214, 74, 82), "Chàng trai": Color8(170, 196, 226),
		"Gã lạ mặt": Color8(150, 140, 130), "Tên cầm đầu": Color8(196, 120, 110), "Cái xác": Color8(176, 184, 150),
		"Mẹ": Color8(214, 150, 170), "": Color8(190, 190, 195)}
const GO_CPS := 22.0
const GO_NGHI := {",": .16, ";": .22, ":": .22, ".": .32, "!": .32, "?": .32}

var ngon := {}
var gat_tam := Vector2.ZERO
var gat_d := Vector2.ZERO
var bam := {}
var td_t := 0.0
var td_k := 0.0
var td_dau := ""
var o_rect := []
var doi_rect := Rect2()
var icon := {}
var giay_tx := {}
var go_key = null
var go_t := 0.0
var go_het := false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	f_nho = load("res://font/DejaVuSans.ttf")
	f_dam = load("res://font/DejaVuSans-Bold.ttf")
	for id in ["den", "sung", "giay", "ma_cua", "ma_ket", "khoa_ket", "tim", "dau_lau", "xuong", "gay_sat",
			"shotgun", "sot", "thanh", "thanhgia", "cuon", "chai"]:
		var p := "res://du_lieu/hinh/icon_%s.png" % id
		if ResourceLoader.exists(p):
			icon[id] = load(p)
	for id in ["giay", "ma_cua", "ma_ket"]:
		var p := "res://du_lieu/hinh/giay_%s.png" % id
		if ResourceLoader.exists(p):
			giay_tx[id] = load(p)


func doi_phim(s: String) -> String:
	if game.dien_thoai:
		for ab in PHIM_DT:
			s = s.replace(ab[0], ab[1])
	return s


# ---- chu thoai chay ra tung chu
func _go_so_chu(key: String, tx: String, dt: float) -> int:
	if key != go_key:
		go_key = key
		go_t = 0.0
		go_het = false
	go_t += dt
	if go_het:
		return tx.length()
	var t := 0.0
	for i in tx.length():
		t += 1.0 / GO_CPS
		if t > go_t:
			return i
		var c := tx[i]
		if GO_NGHI.has(c) and i + 1 < tx.length() and tx[i + 1] in [" ", "…"]:
			t += GO_NGHI[c]
	go_het = true
	return tx.length()


func go_dang_chay() -> bool:
	return go_key != null and not go_het


func go_hien_het() -> void:
	go_het = true


func _process(dt: float) -> void:
	if size != get_viewport_rect().size:
		size = get_viewport_rect().size
	var dau := str(game.hand) + str(game.slots.map(func(s): return s["have"]))
	if dau != td_dau:
		td_dau = dau
		td_t = game.total
	var muc := 1.0 if (game.dien_thoai and game.total - td_t >= THANH_DO_AN) else 0.0
	td_k += clampf(muc - td_k, -dt * 4.0, dt * 4.0)
	if game.dien_thoai:
		var r := size.y * GAT[2]
		var v := gat_d / r
		if v.length() < .28:
			v = Vector2.ZERO
		game.go["move"] = Vector2(v.x, -v.y).limit_length(1.0)
		game.go["sprint"] = v.length() > 1.15 and v.y < 0
		game.giu_ban = bam.has("ban") or ngon.values().any(func(n): return n["vai"] == "zoom")
	if not _ve_sub:
		go_key = null
	queue_redraw()


func _vi_tri_nut(n) -> Array:
	return [Vector2(size.x * n[1], size.y * n[2]), size.y * n[3]]


# ------------------------------------------------------------------ cam ung
func _input(ev: InputEvent) -> void:
	if game.xong == "xem":
		return
	if game.xong != "":
		if (ev is InputEventScreenTouch or ev is InputEventMouseButton or ev is InputEventKey) \
				and ev.pressed and Time.get_ticks_msec() / 1000.0 > _xong_t + 0.8:
			if game.xong == "chet":
				game.lam_lai()
			else:
				Luu.ve_menu()
		return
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
			game.go["look"] += ev.relative * 1.25 * float(Luu.opt["nhay"])
			n["di"] += ev.relative.length()
		elif n["vai"] == "zoom":
			game._chuot_zoom(p)
		elif n["vai"] == "mo" and n["y0"] - p.y > size.y * .04:
			td_t = game.total
			n["vai"] = "o"


func _cham_xuong(i: int, p: Vector2) -> void:
	game.vua_cham = true
	for n in NUT:
		if not _nut_co(n[0]):
			continue
		var vt := _vi_tri_nut(n)
		if p.distance_to(vt[0]) < vt[1] * 1.15:
			ngon[i] = {"vai": "nut", "id": n[0]}
			bam[n[0]] = true
			match n[0]:
				"ban":
					if game.zoom == null:
						game.bam_phim("shoot")
				"dung": game.bam_phim("interact")
				"nhay": game.bam_phim("jump")
				"ngoi": game.go["crouch"] = not game.go["crouch"]
				"dung2":
					if game.zoom != null:
						game.bam_phim("rmb")
					else:
						game.tam_dung()
			return
	if game.zoom != null:                   # dang cam o khoa / ket: cham = bam chuot
		game._chuot_zoom(p)
		game.bam_phim("shoot")
		ngon[i] = {"vai": "zoom"}
		return
	if td_k > .3 and p.y > size.y * .84 and absf(p.x - size.x / 2) < size.x * .22:
		ngon[i] = {"vai": "mo", "y0": p.y}
		return
	if td_k < .3:
		if doi_rect.grow(6).has_point(p):
			game.bam_phim("swap")
			td_t = game.total
			ngon[i] = {"vai": "o"}
			return
		for k in o_rect.size():
			if o_rect[k].grow(4).has_point(p):
				game.chon_o(k)
				td_t = game.total
				ngon[i] = {"vai": "o"}
				return
	if p.x < size.x * .42:
		ngon[i] = {"vai": "gat"}
		gat_tam = p
		gat_d = Vector2.ZERO
	else:
		ngon[i] = {"vai": "nhin", "di": 0.0, "t": game.total}


func _tha(i: int, _p: Vector2) -> void:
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
			td_t = game.total
		"nhin":
			if n["di"] < 14 and game.total - n["t"] < .28:
				game.bam_phim("interact")


# ------------------------------------------------------------------ ve
func _chu(s: String, p: Vector2, sz: int, col: Color, giua := true, f: Font = null, bong := true) -> void:
	if f == null:
		f = f_nho
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
	var x := p.x - w / 2 if giua else p.x
	if bong:
		draw_string(f, Vector2(x + 2, p.y + 2), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, Color(0, 0, 0, col.a * .8))
	draw_string(f, Vector2(x, p.y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col)


func _rong(s: String, sz: int, f: Font = null) -> float:
	return (f if f else f_nho).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x


func _ngat_dong(tx: String, sz: int, w: float) -> Array:
	var dong := []
	var cur := ""
	for tu in tx.split(" "):
		var thu := tu if cur == "" else cur + " " + tu
		if _rong(thu, sz) > w and cur != "":
			dong.append(cur)
			cur = tu
		else:
			cur = thu
	if cur != "":
		dong.append(cur)
	return dong


var _xong_t := 0.0


var _ve_sub := false


func _draw() -> void:
	_ve_sub = false
	if size.y < 50:
		return
	var W := size.x
	var Hh := size.y
	var g = game
	var sz_nho := int(maxf(13, Hh / 42))
	var sz_sub := int(maxf(16, Hh / 30))
	var sz_obj := int(maxf(14, Hh / 38))
	var sz_msg := int(maxf(26, Hh / 15))
	if g.an_hud:
		return
	if g.xong == "xem":
		_chu("ĐÃ CHẾT — đang xem bạn kia chơi", Vector2(W / 2, Hh * .90), int(Hh / 30), Color8(178, 40, 40), true, f_dam)
		_chu("bạn kia sống sót tới cửa sau thì bạn được đi cùng", Vector2(W / 2, Hh * .95), int(Hh / 46),
				Color8(150, 120, 116))
		return
	if g.xong != "":
		_ve_xong(W, Hh)
		return
	_xong_t = Time.get_ticks_msec() / 1000.0   # (game.total dung lai khi da chet / het cua)
	if g.has_method("hud_items"):          # canh moi (mo dau, cua 2..5): ve theo danh sach nhu ban Python
		_ve_theo_muc(W, Hh, g.hud_items())
		if g.has_method("ve_hud"):
			g.ve_hud(self, W, Hh)
		if Luu.opt["fps"]:
			_chu("%d FPS" % Engine.get_frames_per_second(), Vector2(W * .86, Hh * .035), int(Hh * .022),
					Color(.6, .9, .6, .6), false)
		if g.dien_thoai and (not g.locked or g.zoom != null):
			_ve_cam_ung(W, Hh)
		elif g.dien_thoai:
			_ve_cam_ung(W, Hh, false, true)
		return
	if g.eyelid > 0:
		var h: float = g.eyelid * (Hh / 2 + 2)
		draw_rect(Rect2(0, 0, W, h), Color.BLACK)
		draw_rect(Rect2(0, Hh - h, W, h), Color.BLACK)
	var HL: float = g.H["HU_LAO"]
	if g.scare_t > 0 and g.scare_t < HL + 1.75:
		var s: float = g.scare_t
		var v: float
		if s < g.H["HU_DUNG"]:
			v = .45 * minf(1.0, s / g.H["HU_LUI"])
		elif s < HL:
			v = .45 + .35 * (s - g.H["HU_DUNG"]) / (HL - g.H["HU_DUNG"])
		else:
			v = .92 + .08 * sin((s - HL) * 40)
		_ve_vien_den(W, Hh, v)
		if g.red > 0.01:
			draw_rect(Rect2(0, 0, W, Hh), Color8(150, 8, 8, int(235 * minf(.82, g.red))))
		return
	# to giay cam tay (duoi chu)
	if g.area == "house" and g.zoom == null:
		var gi = g.giay_hand()
		if gi != null:
			_ve_giay(W, Hh, g.doc_k, gi, g.holding(gi))
	if g.near_mon < 7.0 and g.area == "house":
		var dv := clampf(1.0 - g.near_mon / 7.0, 0, 1)
		for i in 26:
			draw_rect(Rect2(i * 3, i * 2, W - i * 6, Hh - i * 4),
					Color8(90, 0, 0, int((8 + i * 5) * dv * .75)), false, 4)
	if g.red > 0.01:
		draw_rect(Rect2(0, 0, W, Hh), Color8(150, 8, 8, int(235 * minf(.82, g.red))))
	if g.fade > 0.001:
		draw_rect(Rect2(0, 0, W, Hh), Color(0, 0, 0, minf(1.0, g.fade)))
	if g.objective != "":
		_chu("▸  " + g.objective, Vector2(W * .025, Hh * .030 + sz_nho), sz_nho, Color8(230, 220, 190), false)
	if g.prompt != "" and g.zoom == null:
		var tx := doi_phim(g.prompt)
		var w := _rong(tx, sz_obj)
		draw_rect(Rect2(W / 2 - w / 2 - 14, Hh * .70, w + 28, sz_obj + 14), Color(0, 0, 0, .55))
		_chu(tx, Vector2(W / 2, Hh * .70 + 7 + sz_obj * .85), sz_obj, Color8(255, 240, 180), true, null, false)
	if g.note != "":
		_chu(doi_phim(g.note), Vector2(W / 2, Hh * .655), sz_nho, Color8(236, 206, 140))
	if g.sub != null:
		_ve_sub = true
		_ve_thoai(W, Hh, g.sub[0], g.sub[1], sz_sub)
	if g.dead_t > 0:
		_chu("BẠN ĐÃ CHẾT", Vector2(W / 2 + randf_range(-2, 2), Hh * .44 + randf_range(-1, 1)), sz_msg,
				Color8(172, 20, 24), true, f_dam)
	if Luu.opt["fps"]:
		_chu("%d FPS" % Engine.get_frames_per_second(), Vector2(W * .86, Hh * .035), int(Hh * .022),
				Color(.6, .9, .6, .6), false)
	if g.area != "house":
		if g.dien_thoai and not g.locked:
			_ve_cam_ung(W, Hh)
		elif g.dien_thoai:
			_ve_cam_ung(W, Hh, false, true)
		return
	if g.phase == "CONG":                   # canh cong noi: chi can nut Dung de noi tiep
		if g.dien_thoai and g.prompt != "":
			_ve_cam_ung(W, Hh, true)
		return
	# goc trai duoi: den + sung
	var bits := []
	if g.inv["torch"] and g.torch_hand() != null:
		bits.append("Đèn %s · pin %d%% · dự phòng %d" % ["BẬT" if g.torch_on else "tắt",
				maxi(0, int(g.torch_batt / 210 * 100)), g.inv["batt"]])
	if g.inv["gun"]:
		if g.nap > 0:
			var n := int(round((1.0 - g.nap / g.H["NAP_LAU"]) * 10))
			bits.append("Nạp đạn  " + "█".repeat(n) + "·".repeat(10 - n))
		else:
			bits.append(doi_phim("Súng  %d/%d viên  (dự trữ %d)   ·  R nạp đạn" % [g.inv["ammo"],
					int(g.H["BANG_DAN"]), g.du_tru()]))
	var y := Hh * .86
	for b in bits:
		_chu(b, Vector2(W * .03, y + sz_nho), sz_nho, Color8(176, 176, 170), false)
		y += Hh * .035
	if g.zoom != null:
		_ve_zoom(W, Hh, g.zoom)
	if g.canh_bao_t > 0 and int(g.canh_bao_t * 7) % 2 == 0:
		_chu("TRỐN ĐI!", Vector2(W / 2 + randf_range(-3, 3), Hh * .36), sz_msg, Color8(220, 24, 20), true, f_dam)
	if g.doc_k < .5 and g.zoom == null:
		_ve_tam_ngam(W, Hh, g.gun_hand() != null)
	if g.zoom == null and g.phase == "HOUSE":
		_ve_thanh_do(W, Hh)
	if g.dien_thoai and (not g.locked or g.zoom != null):
		_ve_cam_ung(W, Hh)
	elif g.dien_thoai:
		_ve_cam_ung(W, Hh, false, true)


func _nut_co(id: String) -> bool:
	return game.nut_hien.is_empty() or id in game.nut_hien


# ------------------------------------------------------------------ ve theo danh sach (UI.draw ben Python)
func _ve_theo_muc(W: float, Hh: float, items: Array) -> void:
	var g = game
	var sz_nho := int(maxf(13, Hh / 42))
	var sz_sub := int(maxf(16, Hh / 30))
	var sz_obj := int(maxf(14, Hh / 38))
	var sz_msg := int(maxf(26, Hh / 15))
	var sz_big := int(maxf(30, Hh / 12))
	if g.eyelid > 0:
		var h: float = g.eyelid * (Hh / 2 + 2)
		draw_rect(Rect2(0, 0, W, h), Color.BLACK)
		draw_rect(Rect2(0, Hh - h, W, h), Color.BLACK)
	for it in items:
		if it[0] == "giay" and g.has_method("ve_giay_muc"):
			g.ve_giay_muc(self, W, Hh, it[1])
	for it in items:
		match it[0]:
			"vien_den":
				_ve_vien_den(W, Hh, it[1])
			"dread":
				var v: float = it[1]
				for i in 26:
					var a := (8 + i * 5) / 255.0 * v * 190.0 / 255.0
					draw_rect(Rect2(i * 3, i * 2, W - i * 6, Hh - i * 4), Color(90 / 255.0, 0, 0, a), false, 4.0)
			"red":
				draw_rect(Rect2(0, 0, W, Hh), Color8(150, 8, 8, int(235 * minf(1.0, it[1]))))
			"vien_quy":
				_ve_vien_quy(W, Hh, it[1][0], it[1][1], it[1][2])
	if g.fade > 0.001:
		draw_rect(Rect2(0, 0, W, Hh), Color(0, 0, 0, minf(1.0, g.fade)))
	for it in items:
		var v = it[1] if it.size() > 1 else null
		match it[0]:
			"obj":
				_chu("▸  " + v, Vector2(W * .025, Hh * .030 + sz_nho), sz_nho, Color8(230, 220, 190), false)
			"prompt":
				var tx := doi_phim(v)
				var w := _rong(tx, sz_obj)
				draw_rect(Rect2(W / 2 - w / 2 - 14, Hh * .70, w + 28, sz_obj + 14), Color(0, 0, 0, .55))
				_chu(tx, Vector2(W / 2, Hh * .70 + 7 + sz_obj * .85), sz_obj, Color8(255, 240, 180), true, null, false)
			"note":
				_chu(doi_phim(v), Vector2(W / 2, Hh * .655), sz_nho, Color8(236, 206, 140))
			"sub":
				_ve_sub = true
				_ve_thoai(W, Hh, v[0], v[1], sz_sub, v.size() > 2 and v[2], v.size() < 4 or v[3])
			"hotbar":
				_ve_thanh_do(W, Hh)
			"white":
				draw_rect(Rect2(0, 0, W, Hh), Color8(255, 244, 214, int(255 * minf(1.0, v))))
			"phu":
				draw_rect(Rect2(0, 0, W, Hh), Color8(v[0], v[1], v[2], int(255 * clampf(v[3], 0.0, 1.0))))
			"msg":
				_chu(v, Vector2(W / 2 + randf_range(-2, 2), Hh * .44 + randf_range(-1, 1)), sz_msg,
						Color8(172, 20, 24), true, f_dam)
			"corner":
				var y := Hh * .86
				for b in v:
					_chu(doi_phim(b), Vector2(W * .03, y + sz_nho), sz_nho, Color8(176, 176, 170), false)
					y += Hh * .035
			"cross":
				_ve_tam_ngam(W, Hh, bool(v))
			"canh_bao":
				if int(v * 7) % 2 == 0:
					_chu("TRỐN ĐI!", Vector2(W / 2 + randf_range(-3, 3), Hh * .36), sz_msg, Color8(220, 24, 20), true, f_dam)
			"title":
				_chu(v, Vector2(W / 2, Hh * .40 + sz_big * .35), sz_big, Color8(226, 222, 214), true, f_dam)
			"title2":
				_chu(v, Vector2(W / 2, Hh * .54 + sz_nho * .35), sz_nho, Color8(128, 126, 126))
			"title_mau":
				_chu_mau(W, Hh, v, "", 0, .40, sz_big)
			"msg_mau":
				_chu_mau(W, Hh, v[0], v[0], v[1], .44, sz_msg)


# ---- vien kinh di o man "MAY LA VAT HIEN TE": mau chay tu tren xuong, hai ban tay vuot
# bam vao hai mep man hinh bop lai, man hinh nut ra o dau mong.
var _vq_rng := RandomNumberGenerator.new()
var _vq_giot := []
var _vq_nut := []
var _vq_toa := GradientTexture2D.new()


func _vq_chuan_bi() -> void:
	_vq_rng.seed = 18181818
	for i in 34:
		_vq_giot.append([_vq_rng.randf(), _vq_rng.randf_range(.04, .62), _vq_rng.randf_range(2.5, 11.0),
				_vq_rng.randf_range(0.0, 2.6), _vq_rng.randf_range(.25, .9)])
	for i in 8:                              # vet nut: moi mong tay mot chum
		var nhanh := []
		for j in 4:
			var duong := [Vector2.ZERO]
			var g := _vq_rng.randf_range(0, TAU)
			var p := Vector2.ZERO
			for _k in 6:
				g += _vq_rng.randf_range(-.7, .7)
				p += Vector2(cos(g), sin(g)) * _vq_rng.randf_range(.012, .03)
				duong.append(p)
			nhanh.append(duong)
		_vq_nut.append(nhanh)
	var gr := Gradient.new()
	gr.set_color(0, Color(0, 0, 0, 0))
	gr.set_color(1, Color(.32, 0, 0, .95))
	gr.add_point(.55, Color(.18, 0, 0, 0))
	_vq_toa.gradient = gr
	_vq_toa.fill = GradientTexture2D.FILL_RADIAL
	_vq_toa.fill_from = Vector2(.5, .5)
	_vq_toa.fill_to = Vector2(1.08, 1.08)
	_vq_toa.width = 256
	_vq_toa.height = 144


func _ve_vien_quy(W: float, Hh: float, v: float, tt: float, rung: float) -> void:
	if _vq_giot.is_empty():
		_vq_chuan_bi()
	var k := clampf(tt / 2.4, 0, 1)                   # ban tay bo vao trong 2,4 s dau
	k = k * k * (3 - 2 * k)
	var bop := clampf(v, 0, 1)
	var j := Vector2(sin(tt * 53) * 5, sin(tt * 41) * 3) * rung * Hh / 720.0
	# 1) toi do o bon goc
	draw_texture_rect(_vq_toa, Rect2(0, 0, W, Hh), false, Color(1, 1, 1, .55 + .45 * bop))
	# 2) mau chay tu mep tren
	var mau := Color8(96, 2, 6)
	var mau2 := Color8(130, 6, 10)
	var day := Hh * (.018 + .022 * k)
	var song := PackedVector2Array([Vector2(0, 0)])
	for i in 25:
		var x := W * i / 24.0
		song.append(Vector2(x, day * (1.0 + .6 * sin(i * 1.7 + 0.3) * sin(i * .45))))
	song.append(Vector2(W, 0))
	draw_colored_polygon(song, mau)
	for g in _vq_giot:
		var lo: float = clampf((tt - g[3]) * g[4] * .5, 0, 1)
		if lo <= 0:
			continue
		var x: float = g[0] * W
		var w: float = g[2] * Hh / 720.0
		var h: float = g[1] * Hh * lo
		draw_rect(Rect2(x - w / 2, 0, w, day + h), mau)
		draw_rect(Rect2(x - w * .15, 0, w * .3, day + h * .96), mau2)
		draw_circle(Vector2(x, day + h), w * .85, mau2)
	# 3) hai ban tay vuot bam vao hai mep
	var moc := []
	var da := Color8(104, 90, 84)
	var da_toi := Color8(58, 44, 42)
	var vien := Color8(26, 8, 8)
	var lo := W * .055 * (.4 + .6 * k)                  # mu ban tay lo vao bao nhieu
	for s: float in [-1.0, 1.0]:
		var x0: float = (0.0 if s < 0 else W)
		var xm := x0 - s * lo                            # mep trong cua long ban tay
		var yc := Hh * .52 + j.y
		var cao := Hh * .34
		# long ban tay (hinh thang bo goc, phan lon nam ngoai man hinh)
		var lb := PackedVector2Array([Vector2(x0 + s * W * .05, yc - cao * .55), Vector2(xm, yc - cao * .5),
				Vector2(xm - s * W * .008, yc + cao * .5), Vector2(x0 + s * W * .05, yc + cao * .62)])
		draw_colored_polygon(lb, da_toi)
		draw_polyline(lb, vien, 3.0 * Hh / 720.0)
		for f in 4:
			var y0 := yc - cao * .42 + cao * .28 * f
			var dai := W * (.12 + .035 * sin(f * 2.3 + 1)) * (.3 + .7 * k)
			if f == 3:
				dai *= .8
			var cong := (.2 + .6 * bop)
			var huong := (-.22 + .15 * f)
			var pts := [Vector2(xm + s * W * .006, y0)]
			var p: Vector2 = pts[0]
			for d in 3:
				var l: float = dai * [.46, .32, .22][d]
				p += Vector2(-s * cos(huong), sin(huong)) * l
				pts.append(p + j * (d + 1) / 3.0)
				huong += cong * (1.0 if f < 2 else -1.0) * .75
			var day0 := Hh * (.05 - .005 * f)
			var trai := PackedVector2Array()
			var phai := PackedVector2Array()
			for i in pts.size():
				var a: Vector2 = pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]
				var nv := Vector2(-a.y, a.x).normalized()
				var r := day0 * (1.0 - .45 * i / float(pts.size() - 1)) / 2
				trai.append(pts[i] + nv * r)
				phai.append(pts[i] - nv * r)
			phai.reverse()
			var ngon := trai + phai
			draw_colored_polygon(ngon, da)
			draw_polyline(ngon + PackedVector2Array([ngon[0]]), vien, 3.0 * Hh / 720.0)
			for i in range(1, pts.size() - 1):            # nep khop ngon
				var a2: Vector2 = (pts[i + 1] - pts[i - 1]).normalized()
				var nv3 := Vector2(-a2.y, a2.x) * day0 * .32
				draw_line(pts[i] - nv3, pts[i] + nv3, da_toi, 2.0 * Hh / 720.0)
			# vet mau tren ngon
			draw_line(pts[0], pts[1].lerp(pts[2], .5), Color8(120, 10, 14, 200), day0 * .18)
			# mong vuot dai, vang ngà
			var cuoi: Vector2 = pts[pts.size() - 1]
			var hu: Vector2 = (cuoi - pts[pts.size() - 2]).normalized()
			var nv2 := Vector2(-hu.y, hu.x)
			var rv := day0 * .3
			var dinh := cuoi + hu * day0 * 1.5 + nv2 * day0 * .35 * (1.0 if f < 2 else -1.0)
			draw_colored_polygon(PackedVector2Array([cuoi + nv2 * rv, dinh, cuoi - nv2 * rv]), Color8(206, 190, 150))
			draw_polyline(PackedVector2Array([cuoi + nv2 * rv, dinh, cuoi - nv2 * rv]), vien, 1.5 * Hh / 720.0)
			moc.append(dinh)
	# 4) man hinh nut ra o dau mong khi bop chat
	if bop > .75:
		var nut := clampf((bop - .75) / .25, 0, 1)
		for i in mini(moc.size(), _vq_nut.size()):
			for duong in _vq_nut[i]:
				var pl := PackedVector2Array()
				var n := maxi(2, int(duong.size() * nut))
				for q in n:
					pl.append(moc[i] + duong[q] * Hh * 1.6)
				draw_polyline(pl, Color(1, .9, .9, .55 * nut), 1.6 * Hh / 720.0)


func _chu_mau(W: float, Hh: float, full: String, _x: String, n: int, yk: float, sz: int) -> void:
	# chu do mau chay (chu_mau / chu_mau_danh ben Python). n = 0: ca cau.
	var sc := Hh / 720.0
	var txt := full if n <= 0 else full.substr(0, n)
	var tw_full := _rong(full, sz, f_dam)
	var x0 := maxf(4 * sc, W / 2 - tw_full / 2)
	var tw := _rong(txt, sz, f_dam)
	var cy := Hh * yk
	var ybot := cy + sz * .45 - 6 * sc
	var rng := RandomNumberGenerator.new()
	rng.seed = 1907 if n > 0 else full.length() * 31 + 7
	for _i in (46 if n > 0 else 22):
		var x := x0 + rng.randf() * maxf(1, tw_full)
		var w := maxf(2, rng.randi_range(2, 7) * sc)
		var h := rng.randf_range(10 * sc, 100 * sc)
		if x > x0 + tw:
			continue
		draw_rect(Rect2(x, ybot, w, h), Color8(104, 4, 8))
		draw_circle(Vector2(x + w / 2, ybot + h), maxf(2, w * .9), Color8(122, 6, 10))
	var j := Vector2(randi_range(-2, 2), randi_range(-1, 1)) if n > 0 else Vector2.ZERO
	var yt := cy + sz * .35
	draw_string(f_dam, Vector2(x0, yt) + j + Vector2(3, 3) * sc, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, Color8(30, 0, 0))
	draw_string(f_dam, Vector2(x0, yt) + j, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, sz,
			Color8(178, 12, 16) if n > 0 else Color8(158, 10, 14))


func _ve_xong(W: float, Hh: float) -> void:
	if game.xong == "chet":
		draw_rect(Rect2(0, 0, W, Hh), Color8(9, 3, 4))
		_chu("BẠN ĐÃ CHẾT", Vector2(W / 2, Hh * .42), int(Hh / 12), Color8(158, 10, 14), true, f_dam)
		_chu("Cả hai đều chết. Đang chơi lại cửa này…" if Mang.on else "Làm lại từ đầu.",
				Vector2(W / 2, Hh * .60), int(Hh / 30), Color8(168, 120, 112))
		_chu("Ở đây không có hồi sinh. Chết là mất hết.", Vector2(W / 2, Hh * .67), int(Hh / 42),
				Color8(118, 92, 90))
	else:
		draw_rect(Rect2(0, 0, W, Hh), Color.BLACK)
		_chu("HẾT CỬA %d" % game.so_cua, Vector2(W / 2, Hh * .42), int(Hh / 12), Color8(226, 222, 214), true, f_dam)
		_chu("Bản Godot mới làm tới đây — cửa %d đang làm tiếp." % (game.so_cua + 1), Vector2(W / 2, Hh * .56),
				int(Hh / 34), Color8(150, 146, 140))
		_chu("Đã lưu: lần sau bấm Tiếp tục là vào thẳng cửa %d." % (game.so_cua + 1), Vector2(W / 2, Hh * .63),
				int(Hh / 42), Color8(120, 116, 112))
	var goi := "chơi lại" if game.xong == "chet" else "về menu"
	_chu(("chạm để " if game.dien_thoai else "bấm phím bất kỳ để ") + goi,
			Vector2(W / 2, Hh * .86), int(Hh / 42), Color8(96, 76, 76))


var _vd_img: Image
var _vd_tx: ImageTexture
var _vd_v := -1.0


func _ve_vien_den(W: float, Hh: float, v: float) -> void:
	# vien den mo tu 4 goc vao giua (giong ban Python: tinh o anh nho roi phong to)
	v = clampf(v, 0, 1)
	var w := 96
	var h := 54
	if _vd_img == null:
		_vd_img = Image.create(w, h, false, Image.FORMAT_RGBA8)
		_vd_tx = ImageTexture.create_from_image(_vd_img)
	if absf(v - _vd_v) > .004:
		_vd_v = v
		var r0 := .78 - .62 * v
		var day := maxf(.05, .55 - .25 * v)
		for y in h:
			for x in w:
				var r := Vector2((x + .5 - w / 2.0) / (w / 2.0), (y + .5 - h / 2.0) / (h / 2.0)).length() / 1.4142
				var a := pow(clampf((r - r0) / day, 0, 1), 1.6)
				_vd_img.set_pixel(x, y, Color(0, 0, 0, a))
		_vd_tx.update(_vd_img)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	draw_texture_rect(_vd_tx, Rect2(0, 0, W, Hh), false)


func _ve_thoai(W: float, Hh: float, sp: String, tx: String, sz: int, cho_bam := false, go := true) -> void:
	var col: Color = MAU_NOI.get(sp, Color8(210, 210, 210))
	var y := Hh * .80
	if sp != "":
		_chu(sp, Vector2(W / 2, y - Hh * .045), int(maxf(14, Hh / 36)), col, true, f_dam)
	var dong := _ngat_dong(tx, sz, W * .74)
	var ca := " ".join(dong)
	var con := _go_so_chu(sp + "|" + ca, ca, get_process_delta_time()) if go else ca.length()
	var da_het := con >= ca.length()
	var body := col if sp != "" else Color8(180, 180, 188)
	for ln in dong:
		var k := clampi(con, 0, ln.length())
		con -= ln.length() + 1
		var du: String = ln if sp != "" else "( " + ln + " )"
		var x0 := W / 2 - _rong(du, sz) / 2
		var hien: String = ln.left(k) if sp != "" else "( " + ln.left(k) + (" )" if k == ln.length() else "")
		if k > 0:
			_chu(hien, Vector2(x0, y + sz), sz, body, false)
		y += sz * 1.3
	if cho_bam and da_het:
		_chu(doi_phim("[E] tiếp"), Vector2(W / 2, y + Hh * .018 + sz * .7), int(maxf(13, Hh / 42)), Color8(170, 168, 158))


func _ve_tam_ngam(W: float, Hh: float, sung: bool) -> void:
	var c := Vector2(W / 2, Hh / 2)
	if not sung:
		draw_circle(c, maxf(2, Hh / 360), Color8(226, 226, 226))
		return
	draw_circle(c, 2, Color8(230, 226, 210))
	for d in [Vector2(-9, 0), Vector2(9, 0), Vector2(0, -9), Vector2(0, 9)]:
		draw_line(c + d, c + d / 2, Color8(200, 196, 180), 1)


func _ve_giay(W: float, Hh: float, k: float, tay: String, gid: String) -> void:
	var tx: Texture2D = giay_tx.get(gid)
	if tx == null:
		return
	k = k * k * (3 - 2 * k)
	var sd := 1.0 if tay == "R" else -1.0
	var ph := Hh * .74
	var sc := (.36 + .64 * k) * ph / tx.get_height()
	var goc := deg_to_rad((14 * sd) * (1 - k) + (1.5 * sd) * k)
	var cx := W / 2 + sd * W * .30 * (1 - k)
	var cy := Hh * (1.02 * (1 - k) + .47 * k)
	var sz := tx.get_size() * sc
	draw_set_transform(Vector2(cx + 6, cy + 8), goc, Vector2.ONE)
	draw_texture_rect(tx, Rect2(-sz / 2, sz), false, Color(0, 0, 0, .43))
	draw_set_transform(Vector2(cx, cy), goc, Vector2.ONE)
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	draw_texture_rect(tx, Rect2(-sz / 2, sz), false)
	draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)


func _ve_zoom(W: float, Hh: float, z: Dictionary) -> void:
	var g = game
	var vao: float = minf(1.0, z["t"] / .25)
	draw_rect(Rect2(0, 0, W, Hh), Color(0, 0, 0, .69 * vao))
	var sc := .82 + .18 * vao * vao * (3 - 2 * vao)
	var cx: float = W / 2 + sin(z["t"] * 70) * 9 * z["rung"]
	var cy := Hh * .47
	var U := Hh * sc
	var sz_big := int(maxf(30, Hh / 12))
	if z["kind"] == "khoa_so":
		var ZK: Dictionary = g.H["ZK"]
		var mo := clampf(z["ok"] * 3, 0, 1)
		var bw: float = U * ZK["bw"]
		var bh: float = U * ZK["bh"]
		var ky: float = cy - bh * .5 - U * .07 * mo
		var r: float = U * ZK["r_cang"]
		draw_arc(Vector2(cx, ky), r, PI, TAU, 24, Color8(160, 160, 168), U * .045)
		draw_rect(Rect2(cx - r - U * .022, ky, U * .045, U * .09), Color8(150, 150, 158))
		draw_rect(Rect2(cx + r - U * .022, ky, U * .045, U * .09 * (1 - mo)), Color8(150, 150, 158))
		var body := Rect2(cx - bw / 2, cy - bh / 2, bw, bh)
		draw_rect(body.grow(4), Color8(120, 92, 34))
		draw_rect(body, Color8(196, 158, 66))
		draw_rect(Rect2(body.position.x + 8, body.position.y + 6, bw - 16, bh * .16), Color8(226, 192, 100))
		var n: int = z["so"].size()
		for i in n:
			var bb: Array = g.zk_banh(ZK, i, n)
			var x: float = cx + bb[0] * U
			var y: float = cy + bb[1] * U
			var ww: float = bb[2] * U
			var wh: float = bb[3] * U
			for sg in [-1, 1]:
				var ty: float = y - 8 if sg < 0 else y + wh + 8
				draw_colored_polygon([Vector2(x + ww / 2, ty + sg * 7), Vector2(x + ww / 2 - 8, ty),
						Vector2(x + ww / 2 + 8, ty)], Color8(120, 92, 34))
			draw_rect(Rect2(x, y, ww, wh), Color8(26, 20, 14))
			var v: int = z["so"][i]
			for row in [[-1, .55, Color8(110, 100, 86)], [1, .55, Color8(110, 100, 86)], [0, 1.0, Color8(240, 232, 214)]]:
				var s2 := int(sz_big * row[1])
				var tx := str((v + row[0] + 10) % 10)
				_chu(tx, Vector2(x + ww / 2, y + wh / 2 + s2 * .36 - row[0] * wh * .36), s2, row[2], true, f_dam, false)
			if i == z["sel"]:
				draw_rect(Rect2(x - 4, y - 4, ww + 8, wh + 8), Color8(255, 236, 170), false, 3)
	else:
		var ZT: Dictionary = g.H["ZT"]
		var chua_cam: bool = z["chia"] < 1.0
		var mo := clampf(z["ok"] * 1.6, 0, 1)
		var sz: float = U * ZT["sz"]
		var cua := Rect2(cx - sz / 2, cy - sz / 2, sz, sz)
		draw_rect(cua.grow(8), Color8(14, 14, 16))
		var rong := maxf(6, sz * (1 - .85 * mo))
		var cua2 := Rect2(cua.position, Vector2(rong, sz))
		draw_rect(cua2, Color8(82, 86, 94))
		draw_rect(Rect2(cua2.position, Vector2(cua2.size.x, 10)), Color8(112, 116, 126))
		draw_rect(cua2, Color8(46, 48, 54), false, 6)
		if mo < .3:
			for o in [Vector2(.07, .07), Vector2(.93, .07), Vector2(.07, .93), Vector2(.93, .93)]:
				draw_circle(cua.position + o * sz, U * .012, Color8(130, 134, 142))
			var d := Vector2(cx + ZT["dx"] * U, cy)
			var R: float = U * ZT["R"]
			for sg in [-1, 1]:
				var ax: float = d.x + sg * (R + U * .045)
				draw_colored_polygon([Vector2(ax + sg * 9, d.y), Vector2(ax, d.y - 9), Vector2(ax, d.y + 9)],
						Color8(150, 154, 164))
			draw_circle(d, R + U * .02, Color8(30, 30, 34))
			draw_circle(d, R, Color8(150, 152, 160))
			draw_circle(d, R * .45, Color8(100, 102, 110))
			draw_circle(d - Vector2(0, 2), R * .40, Color8(138, 140, 150))
			if not chua_cam:
				_chu("Bấm" if not g.dien_thoai else "Chạm", d + Vector2(0, sz_big * .14), int(maxf(13, Hh / 42)),
						Color8(60, 60, 68, 170), true, null, false)
			for so in 10:
				var a: float = z["goc"] + so * TAU / 10 - PI / 2
				var tp := d + Vector2(cos(a), sin(a)) * R * .74
				_chu(str(so), tp + Vector2(0, Hh * .012), int(maxf(14, Hh / 36)), Color8(20, 20, 24), true, f_dam, false)
				draw_line(d + Vector2(cos(a), sin(a)) * R * .92, d + Vector2(cos(a), sin(a)) * R, Color8(40, 40, 46), 2)
			draw_colored_polygon([Vector2(d.x, d.y - R - U * .005), Vector2(d.x - U * .02, d.y - R - U * .045),
					Vector2(d.x + U * .02, d.y - R - U * .045)], Color8(200, 30, 26))
			var n: int = String(g.H["CODE"]).split(" ").size()
			for i in n:
				var bx := d.x - (n * 26) / 2.0 + i * 26
				var by := d.y + R + U * .045
				draw_rect(Rect2(bx, by, 22, 22), Color8(24, 24, 28))
				if i < z["nhap"].size():
					draw_circle(Vector2(bx + 11, by + 11), 6, Color8(120, 230, 140))
			var k := Vector2(cx + ZT["kx"] * U, cy)
			draw_circle(k, U * ZT["kr"], Color8(34, 34, 38))
			draw_arc(k, U * ZT["kr"], 0, TAU, 24, Color8(150, 130, 70), 3)
			draw_rect(Rect2(k.x - 3, k.y - U * .025, 6, U * .05), Color8(6, 6, 8))
			if z["chia"] > 0:
				var k1 := minf(1.0, z["chia"] / .55)
				var quay := maxf(0.0, (z["chia"] - .55) / .45)
				var dep := maxf(.34, absf(cos(quay * PI / 2)))
				var kw := U * .30
				var kh := U * .10 * dep
				var ox: float = k.x - U * .012 + (1 - k1) * U * .25
				var vang := Color8(214, 180, 80)
				draw_rect(Rect2(ox, k.y - 4 * dep, kw * .62, 8 * dep), vang)
				draw_rect(Rect2(ox + kw * .08, k.y + 4 * dep, 8, 10 * dep), vang)
				draw_rect(Rect2(ox + kw * .22, k.y + 4 * dep, 8, 7 * dep), vang)
				draw_set_transform(Vector2(ox + kw * .80, k.y), 0, Vector2(1, dep))
				draw_circle(Vector2.ZERO, U * .045, vang)
				draw_circle(Vector2.ZERO, U * .02, Color8(82, 86, 94))
				draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
			draw_rect(Rect2(cua.position.x + sz * .06, cy - U * .10, U * .035, U * .20), Color8(60, 62, 68))
		if z["bao"] != "" and z["rung"] > 0:
			_chu(z["bao"], Vector2(W / 2, Hh * .10), int(maxf(16, Hh / 30)), Color8(230, 200, 150))
		if mo <= 0:
			var KG: Array = g.H["KET_GOI_Y"]
			var goi: String = KG[0] if chua_cam else KG[1]
			if g.dien_thoai:
				goi = goi.replace("bấm vào ổ khoá", "chạm vào ổ khoá").replace(
						"Xoay núm bằng A / D hoặc bấm vào hai bên núm — đúng số thì bấm nút ở giữa",
						"Chạm vào hai bên núm để xoay — đúng số thì chạm nút ở giữa")
			_chu(goi, Vector2(W / 2, cy + sz / 2 + U * .05 + Hh * .03), int(maxf(13, Hh / 42)),
					Color8(206, 198, 186, int(150 * vao)), true, null, false)


func _ve_thanh_do(W: float, Hh: float) -> void:
	var n: int = game.slots.size()
	var bw := Hh * .074
	var gap := Hh * .008
	var tot := n * bw + (n - 1) * gap + (gap * 3 + bw if game.dien_thoai else 0.0)
	var x0 := W / 2 - tot / 2
	var yy := Hh * .905 + td_k * (Hh * .095 + 6)
	var nhap := .5 + .5 * sin(game.total * 3.0)
	o_rect = []
	for i in n:
		var r := Rect2(x0 + i * (bw + gap), yy, bw, bw)
		o_rect.append(r)
		var st: Dictionary = game.slots[i]
		var isR: bool = game.hand["R"] == i
		var isL: bool = game.hand["L"] == i and i != 0
		draw_rect(r, Color(0, 0, 0, .59 if (isL or isR) else .37))
		if isR:
			draw_rect(r.grow(2), Color8(226, 52, 44) if game.dien_thoai else Color8(236, 232, 216), false, 3)
		elif isL:
			draw_rect(r.grow(1), Color8(130, 176, 220), false, 2)
		elif game.dien_thoai and st["have"]:
			var c := (90 + 120 * nhap) / 255.0
			draw_rect(r, Color(c, c, c), false, 2)
		else:
			draw_rect(r, Color8(84, 82, 80), false, 1)
		_chu(str(i + 1), r.position + Vector2(4, Hh * .02), int(Hh * .018),
				Color8(210, 206, 198) if (isL or isR) else Color8(110, 108, 104), false, null, false)
		if st["have"] and icon.has(st["id"]):
			var s := bw * .72
			texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			draw_texture_rect(icon[st["id"]], Rect2(r.get_center() - Vector2(s, s) / 2 + Vector2(0, bw * .04),
					Vector2(s, s)), false)
			if int(st.get("so", 0)) > 1:
				_chu(str(st["so"]), r.position + Vector2(bw - 4, bw - 4), int(Hh * .02),
						Color8(240, 236, 220), false, null, true)
	if game.dien_thoai:
		doi_rect = Rect2(x0 + n * (bw + gap) + gap * 2, yy, bw, bw)
		draw_rect(doi_rect, Color8(30, 80, 170, 170))
		draw_rect(doi_rect, Color8(120, 170, 240), false, 2)
		_ve_mui_xoay(doi_rect.get_center(), bw * .30, Color8(236, 240, 250))
	if td_k > .5:
		var a := (110 + 120 * (.5 + .5 * sin(game.total * 4.0))) / 255.0
		var c := Vector2(W / 2, Hh * .955)
		for j in 2:
			var y0 := c.y - j * Hh * .026
			draw_polyline([Vector2(c.x - Hh * .036, y0 + Hh * .015), Vector2(c.x, y0),
					Vector2(c.x + Hh * .036, y0 + Hh * .015)], Color(.94, .93, .89, a), 4)
	if td_k > .3:
		o_rect = []
		doi_rect = Rect2()


func _ve_mui_xoay(c: Vector2, r: float, col: Color) -> void:
	for a0 in [0.25, PI + 0.25]:
		var pts := PackedVector2Array()
		for tt in 11:
			var a: float = a0 + tt * 2.3 / 10.0
			pts.append(c + Vector2(cos(a), -sin(a)) * r)
		draw_polyline(pts, col, 3)
		var a: float = a0 + 2.3
		var e := pts[10]
		var tg := Vector2(-sin(a), -cos(a))
		var nm := Vector2(cos(a), -sin(a))
		var k := r * .45
		draw_colored_polygon([e + tg * k, e + nm * k * .6, e - nm * k * .6], col)


func _ve_cam_ung(W: float, Hh: float, chi_dung := false, chi_ii := false) -> void:
	if chi_ii:                              # dang bi khoa (thoai, canh dien): van hien nut II de tam dung
		for n in NUT:
			if n[0] == "dung2" and _nut_co("dung2"):
				var vt := _vi_tri_nut(n)
				draw_circle(vt[0], vt[1], Color(1, 1, 1, .08))
				draw_arc(vt[0], vt[1], 0, TAU, 40, Color(1, 1, 1, .3), 2)
				_chu(n[4], vt[0] + Vector2(0, Hh * .01), int(Hh * .026), Color(1, 1, 1, .8), true, null, false)
		return
	var gc := Vector2(W * GAT[0], Hh * GAT[1])
	var gr := Hh * GAT[2]
	if game.zoom == null and not chi_dung:
		var tam := gat_tam if ngon.values().any(func(n): return n["vai"] == "gat") else gc
		draw_circle(tam, gr, Color(1, 1, 1, .08))
		draw_arc(tam, gr, 0, TAU, 40, Color(1, 1, 1, .25), 2)
		draw_circle(tam + gat_d, gr * .42, Color(1, 1, 1, .2))
	for n in NUT:
		if not _nut_co(n[0]):
			continue
		if (game.zoom != null or chi_dung) and n[0] != "dung" and n[0] != "dung2":
			continue
		if chi_dung and n[0] == "dung2":
			continue
		var vt := _vi_tri_nut(n)
		var on: bool = bam.has(n[0]) or (n[0] == "ngoi" and game.go["crouch"])
		draw_circle(vt[0], vt[1], Color(1, 1, 1, .22 if on else .08))
		draw_arc(vt[0], vt[1], 0, TAU, 40, Color(1, 1, 1, .3), 2)
		var nhan: String = n[4]
		if n[0] == "ban" and game.has_method("nhan_nut_ban"):
			nhan = game.nhan_nut_ban()
		if game.zoom != null and n[0] == "dung2":
			nhan = "✕"
		elif game.zoom != null and n[0] == "dung":
			nhan = "Chốt"
		_chu(nhan, vt[0] + Vector2(0, Hh * .01), int(Hh * .026), Color(1, 1, 1, .8), true, null, false)
