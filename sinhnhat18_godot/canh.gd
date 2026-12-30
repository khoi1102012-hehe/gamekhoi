class_name Canh
extends Node3D
# Phan dung chung cho moi canh (mo dau, cua 1..5): camera, den, am thanh, chu tren man hinh,
# gom phim / cam ung, tam dung. Moi canh ke thua lop nay va viet bat_dau(), update(), frame().

var H: Dictionary                 # hang so (chung.json)
var sh: Shader
var khu: Khu                      # khu dang o
var N: Dictionary                 # ten -> NutP cua khu dang o
var cam: Camera3D
var env: Environment
var am: Am
var hud: Control
var area := "chasm"
var phase := "NAM"
var t := 0.0
var total := 0.0
var sub = null                    # [nguoi_noi, chu, het_luc]
var sub_t0 := 0.0
var objective := ""
var prompt := ""
var note := ""
var note_t := 0.0
var fade := 1.0
var eyelid := 0.0
var red := 0.0
var events: Array = []
var fired := {}
var locked := true
var dead_t := 0.0
var scare_t := 0.0
var xong := ""                    # "chet" / "het_cua"
var vua_cham := false             # dien thoai: co ngon cham xuong tu khung truoc (hud dat)
var da_nhac := {}
var pos := Vector3.ZERO
var yaw := 0.0
var pitch := -0.25
var vel_y := 0.0
var on_ground := false
var coyote := 0.0
var jump_buf := 0.0
var crouch := false
var bob := 0.0
var step_t := 0.0
var inv := {"torch": false, "batt": 0, "gun": false, "ammo": 0, "box": 0, "le": 0}
var torch_on := false
var torch_batt := 0.0
var doc_k := 0.0
var recoil := 0.0
var muzzle := 0.0
var nap := 0.0
var nap_i := 0
var slots := [
	{"id": "tay", "label": "Trống", "have": true},
	{"id": "den", "label": "Đèn pin", "have": false},
	{"id": "sung", "label": "Súng", "have": false},
	{"id": "giay", "label": "Mảnh giấy", "have": false},
	{"id": "ma_cua", "label": "Mật mã cửa", "have": false},
	{"id": "ma_ket", "label": "Mật mã két", "have": false},
	{"id": "khoa_ket", "label": "Chìa khoá két", "have": false},
	{"id": "tim", "label": "Trái tim", "have": false},
]
var hand := {"L": 0, "R": 0}
var zoom = null
var canh_bao_t := 0.0
var platforms: Array = []
var blockers: Array = []
var near_mon := 99.0
var dien_thoai := false
var so_cua := 1                # cua may (de hien HET CUA ...)
var an_hud := false
var nut_hien: Array = []         # nut cam ung can hien (rong = tat ca)            # menu: khong ve chu / nut cua canh
var go := {"move": Vector2.ZERO, "look": Vector2.ZERO, "sprint": false, "crouch": false}
var inp := {}
var chuot_zoom := Vector2(9, 9)
var giu_ban := false
var _last_w := -1.0
var ban_hinh: BanHinh = null      # che do 2 nguoi: nhan vat cua nguoi choi kia


# lop lam mo man hinh: dat mo_v > 0 (va mo_kieu "choang" / "bop") moi khung
var mo_rect: ColorRect
var mo_v := 0.0
var mo_kieu := "choang"


func ap_mo() -> void:
	var v := clampf(mo_v, 0, 1)
	mo_rect.visible = v > 0.01
	if not mo_rect.visible:
		return
	var m: ShaderMaterial = mo_rect.material
	var Hh := get_viewport().get_visible_rect().size.y
	var sc := Hh / 720.0
	if mo_kieu == "bop":
		m.set_shader_parameter("buoc", (2.0 + 26.0 * v) * .35 * sc)
		m.set_shader_parameter("a", minf(1.0, .25 + v))
		m.set_shader_parameter("bong", 0.0)
		m.set_shader_parameter("toi", 0.0)
	else:
		var W := get_viewport().get_visible_rect().size.x
		m.set_shader_parameter("buoc", (6.0 + 10.0 * v) * .45 * sc)
		m.set_shader_parameter("a", minf(1.0, .35 + .75 * v))
		var lech := W * .03 * v * (.6 + .4 * sin(total * 1.7))
		m.set_shader_parameter("lech", Vector2(lech, lech * .3 * sin(total * 1.1)))
		m.set_shader_parameter("bong", 110.0 / 255.0 * v)
		m.set_shader_parameter("toi", v * (.08 + .14 * maxf(0.0, sin(total * 2.3))))


func _ready() -> void:
	dien_thoai = OS.has_feature("mobile") or OS.get_environment("SN18_DT") != ""
	H = JSON.parse_string(FileAccess.get_file_as_string("res://du_lieu/chung.json"))
	sh = load("res://the_gioi.gdshader")
	cam = Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.fov = H["FOV"]
	cam.near = 0.06
	cam.far = 120.0
	add_child(cam)
	var we := WorldEnvironment.new()
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	we.environment = env
	add_child(we)
	am = Am.new()
	add_child(am)
	hud = preload("res://hud.gd").new()
	hud.game = self
	var lop := CanvasLayer.new()
	add_child(lop)
	mo_rect = ColorRect.new()
	mo_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var vm := ShaderMaterial.new()
	vm.shader = load("res://mo_man.gdshader")
	mo_rect.material = vm
	mo_rect.visible = false
	lop.add_child(mo_rect)
	mo_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	lop.add_child(hud)
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	get_tree().set_quit_on_go_back(false)    # nut Quay lai tren dien thoai: tam dung, khong thoat
	bat_dau()
	if Mang.on and not an_hud and not Mang.chu:
		pos += Basis(Vector3.UP, yaw) * Vector3(0.8, 0, 0)    # khach dung lech sang phai chu phong
	if Mang.on and not an_hud:
		ban_hinh = BanHinh.new()
		add_child(ban_hinh)
		ban_hinh.tao(sh)
	if not dien_thoai and not an_hud:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		if an_hud:                         # dang o menu chinh: thoat game nhu binh thuong
			Luu.thoat()
		elif Luu._menu == null and xong == "":
			tam_dung()
	elif what == NOTIFICATION_APPLICATION_PAUSED:
		# bi chuyen sang app khac / tat man hinh: tam dung + luu, quay lai khong bi quai giet
		if not an_hud and Luu._menu == null and xong == "":
			tam_dung()


# ------------------------------------------------------------------ canh con viet lai
func bat_dau() -> void:
	pass


func update(_dt: float) -> void:
	pass


func frame() -> void:
	pass


func thu_tu_dong() -> void:
	pass


func holding(_h) -> String:
	return ""


func gun_hand():
	return null


func giay_hand():
	return null


func torch_hand():
	return null


func du_tru() -> int:
	return 0


func chon_o(_i: int) -> void:
	pass


# het cua: sang cua sau (mang do theo). Cua sau chua lam thi hien man "het cua".
func het_cua(stage_tiep: String, mang: Dictionary) -> void:
	var s := {"stage": stage_tiep, "inv": mang}
	if Luu.co_canh(stage_tiep):
		Luu.vao(stage_tiep, s)
	else:
		Luu.luu(s)
		xong = "het_cua"


func tam_dung() -> void:
	Luu.tam_dung(self)


# ------------------------------------------------------------------ tien ich
static func v3(a) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func den_tu(d, it_moi = null) -> Dictionary:
	if d == null:
		return {}
	var L := {"pos": v3(d["pos"]), "col": v3(d["col"]), "it": float(d["it"]), "r": float(d["r"])}
	if d.has("dir"):
		L["dir"] = v3(d["dir"])
		L["cos_in"] = d["cos_in"]
		L["cos_out"] = d["cos_out"]
	if it_moi != null:
		L["it"] = it_moi
	return L


func say(text: String, dur: float = -1.0, who: String = "") -> void:
	if dur < 0:
		dur = maxf(2.4, minf(6.5, 1.2 + text.length() * .062))
	sub = [who, text, total + dur]
	sub_t0 = total


func toast(text: String, dur: float = 2.6) -> void:
	note = text
	note_t = total + dur


func nhac_phim(key: String, text: String, dur: float = 4.5) -> void:
	if da_nhac.has(key):
		return
	da_nhac[key] = true
	toast(text, dur)


func ev(ten: String, vol: float = 1.0) -> void:
	events.append([ten, vol])


func goto_(ph: String) -> void:
	phase = ph
	t = 0.0


func _dat_den(ds: Array, e: Vector3, amb: Array, fog: Array, grain: float = 2.2) -> void:
	var lp := []
	var lc := []
	var ld := []
	var li := []
	for i in 8:
		if i < ds.size():
			var l: Dictionary = ds[i]
			var p: Vector3 = l["pos"]
			var c: Vector3 = l["col"]
			lp.append(Vector4(p.x, p.y, p.z, l["r"]))
			lc.append(Vector4(c.x, c.y, c.z, l["it"]))
			if l.has("dir"):
				var dv: Vector3 = l["dir"]
				ld.append(Vector4(dv.x, dv.y, dv.z, l["cos_out"]))
				li.append(l["cos_in"])
			else:
				ld.append(Vector4(0, 0, 0, -2.0))
				li.append(1.0)
		else:
			lp.append(Vector4(0, 0, 0, 1))
			lc.append(Vector4.ZERO)
			ld.append(Vector4(0, 0, 0, -2.0))
			li.append(1.0)
	var ds_vat: Array = khu.vats
	if ban_hinh != null:
		ds_vat = ds_vat + ban_hinh.vats()
	for vat in ds_vat:
		vat.set_shader_parameter("amb", Vector3(amb[0], amb[1], amb[2]) / 255.0)
		vat.set_shader_parameter("nl", mini(ds.size(), 8))
		vat.set_shader_parameter("lp", lp)
		vat.set_shader_parameter("lc", lc)
		vat.set_shader_parameter("ld", ld)
		vat.set_shader_parameter("lin", li)
		vat.set_shader_parameter("mat", e)
		vat.set_shader_parameter("fogd", fog[0])
		vat.set_shader_parameter("fogc", Vector3(fog[1][0], fog[1][1], fog[1][2]))
		vat.set_shader_parameter("hat", float(int(total * 60) % 997))
		vat.set_shader_parameter("grain", grain)


func bam_phim(ten: String, gia = true) -> void:
	_phim[ten] = gia


func _chuot_zoom(p: Vector2) -> void:
	# toa do chuot theo don vi chieu cao man hinh, goc o (W/2, 0.47H) - nhu ban Python
	var s := get_viewport().get_visible_rect().size
	chuot_zoom = Vector2((p.x - s.x / 2) / s.y, (p.y - s.y * .47) / s.y)


func lam_lai() -> void:
	Luu.lam_lai()


# ------------------------------------------------------------------ vong lap
var _log_t := 0.0
var _phim := {}


func _process(dt: float) -> void:
	_log_t += dt
	if _log_t > 5.0:
		_log_t = 0.0
		print("[fps] ", Engine.get_frames_per_second(), "  ", phase)
	thu_tu_dong()
	mang_xet_chet()
	if xong != "":
		frame()
		mang_tick(dt)
		return
	# gom phim cho khung nay
	var mv: Vector2 = go["move"]
	var chay: bool = go["sprint"]
	var ngoi: bool = go["crouch"]
	if not dien_thoai:
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT): mv.x -= 1
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT): mv.x += 1
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): mv.y += 1
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): mv.y -= 1
		ngoi = Input.is_key_pressed(KEY_SHIFT)
		if not (Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)):
			_phim.erase("sprint")
		chay = _phim.has("sprint")
		giu_ban = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
		_phim["rmb"] = Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
	var vao := {"move": mv, "sprint": chay, "crouch": ngoi, "look": go["look"],
			"chuot": chuot_zoom, "hold_click": giu_ban}
	for k in ["interact", "jump", "shoot", "torch", "battery", "reload", "swap", "hand_l", "slot",
			"scroll", "rmb"]:
		if _phim.has(k) and _phim[k]:
			vao[k] = _phim[k]
	for k in inp:                          # chon_o() co the da dat san
		if k in ["torch", "battery", "reload", "slot"] and inp[k]:
			vao[k] = inp[k]
	if Luu._menu != null:                  # 2 nguoi: dang mo menu tam dung (game van chay) -> dung yen
		vao = {"move": Vector2.ZERO, "sprint": false, "crouch": false, "look": Vector2.ZERO,
				"chuot": chuot_zoom, "hold_click": false}
	inp = vao
	go["look"] = Vector2.ZERO
	for k in ["interact", "jump", "shoot", "torch", "battery", "reload", "swap", "hand_l", "slot", "scroll"]:
		_phim.erase(k)
	update(dt)
	vua_cham = false
	inp = {}
	for e in events:
		am.play(e[0], e[1])
	frame()
	mang_tick(dt)
	ap_mo()


# ------------------------------------------------------------------ 2 nguoi choi
func ten_canh() -> String:
	return scene_file_path.get_file().get_basename()


func toi_da_chet() -> bool:
	return dead_t > 0.0 or xong == "chet" or xong == "xem"


# den pin cua minh dang bat (canh co den pin viet lai) - de may kia ve luong sang cua minh
func den_bat() -> bool:
	return false


# luong sang den pin cua ban (theo mau den pin cua canh), null neu ban khong bat den / khong o cung cho
func den_ban(mau: Dictionary, it := 1.1):
	if not Mang.on or xong == "xem":
		return null
	var b: Dictionary = Mang.ban
	if not b.get("den", false) or b.get("khu", "") != area or b.get("canh", "") != ten_canh():
		return null
	var tl: Dictionary = mau.duplicate()
	var be := Vector3(b["x"], float(b["y"]) + (1.0 if b.get("ngoi", false) else 1.55), b["z"])
	var bf := Basis(Vector3.UP, b["yaw"]) * Basis(Vector3.RIGHT, b["pitch"]) * Vector3(0, 0, -1)
	tl["pos"] = be + bf * .25
	tl["dir"] = bf
	tl["it"] = it
	return tl


# canh viet lai: false o canh phim (mo dau, cua 5) de khong ve nguoi ban dung giua canh
func hien_ban() -> bool:
	return true


# canh viet lai: them thong tin rieng cua canh vao goi tu the gui cho ban
func mang_trang_thai() -> Dictionary:
	return {}


# canh viet lai: chay tiep nhung gi can khi minh da chet ma ban con choi (vd. chu phong van chay quai)
func mang_chet_tick(_dt: float) -> void:
	pass


var _xem_pos := Vector3.ZERO      # cho minh nam chet (khi dang xem ban choi)
var _cho_lam_lai := 0.0


# minh chet ma ban con song: khong hien man "BAN DA CHET" ma xem ban choi tiep (xong = "xem").
# Ca hai cung chet: chu phong cho ca hai choi lai cua nay.
func mang_xet_chet() -> void:
	if not Mang.on:
		if xong == "xem":
			xong = "chet"
		return
	var b: Dictionary = Mang.ban
	if xong == "chet" and not b.is_empty() and not b.get("chet", false):
		xong = "xem"
		print("[mang] toi chet -> xem ban")
		_xem_pos = pos
		Mang.bao("Bạn đã chết. Đang xem bạn kia chơi tiếp…", 5.0)
	elif xong == "xem":
		if b.is_empty() or b.get("chet", false):
			print("[mang] ca hai chet")
			xong = "chet"
		elif b.get("canh", "") == ten_canh() and b.get("khu", "") == area:
			pos = Vector3(b["x"], b["y"], b["z"])
			yaw = b["yaw"]
			pitch = b["pitch"]
			crouch = b.get("ngoi", false)


func mang_tick(dt: float) -> void:
	if not Mang.on or an_hud:
		return
	var p := _xem_pos if xong == "xem" else pos
	var tt := {"x": p.x, "y": p.y, "z": p.z, "yaw": yaw, "pitch": pitch,
			"ngoi": crouch, "khu": area, "canh": ten_canh(), "chet": toi_da_chet(), "den": den_bat()}
	tt.merge(mang_trang_thai())
	Mang.gui_tu_the(dt, tt)
	if toi_da_chet():
		mang_chet_tick(dt)
	if ban_hinh != null:
		ban_hinh.cap_nhat(dt, ten_canh(), area, xong == "xem" or not hien_ban())
	if xong == "chet" and Mang.chu and Mang.ban.get("chet", false):
		_cho_lam_lai += dt
		if _cho_lam_lai > 4.0:
			_cho_lam_lai = -99.0
			Luu.lam_lai()


func _unhandled_input(e: InputEvent) -> void:
	if dien_thoai:
		return
	if e is InputEventMouseMotion:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			go["look"] += e.relative * float(Luu.opt["nhay"])
		_chuot_zoom(e.position)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E, KEY_ENTER: bam_phim("interact")
			KEY_SPACE: bam_phim("jump")
			KEY_F: bam_phim("torch")
			KEY_R:
				bam_phim("reload")
				bam_phim("battery")
			KEY_G: bam_phim("battery")
			KEY_C: bam_phim("swap")
			KEY_Q: bam_phim("hand_l")
			KEY_W:
				var bay := Time.get_ticks_msec() / 1000.0
				if bay - _last_w < 0.33:
					bam_phim("sprint")
				_last_w = bay
			KEY_ESCAPE: tam_dung()
			_:
				if e.keycode >= KEY_1 and e.keycode <= KEY_8:
					bam_phim("slot", e.keycode - KEY_1 + 1)
	elif e is InputEventMouseButton and e.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and zoom == null:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			return
		if e.button_index == MOUSE_BUTTON_LEFT:
			_chuot_zoom(e.position)
			bam_phim("shoot")
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP:
			bam_phim("scroll", 1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			bam_phim("scroll", -1)


