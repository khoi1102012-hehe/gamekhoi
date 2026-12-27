extends Node3D
# Sinh nhat thu 18 - ban Godot, lam thu cua 1 (can nha).
# Can nha, do dac, cua, tu... duoc xuat thang tu ban Python (cong_cu/xuat_nha.py)
# nen y het ban cu. Phan di lai / va cham / tuong tac chep dung logic ban Python.

const DT_TU_DONG := true          # tren dien thoai thi hien nut cam ung

var D: Dictionary                 # du lieu nha.json
var H: Dictionary                 # hang so
var vat := ShaderMaterial.new()
var nut := {}                     # ten node -> MeshInstance3D
var vm := {}                      # tay cam do (gan vao camera)
var cam: Camera3D

# nguoi choi
var pos := Vector3.ZERO
var yaw := PI / 2
var pitch := -0.08
var vel_y := 0.0
var on_ground := false
var coyote := 0.0
var jump_buf := 0.0
var crouch := false
var bob := 0.0
var step_t := 0.0
var t_tong := 0.0

# the gioi
var blockers: Array = []
var tuong: Array = []
var platforms: Array = []
var items: Array = []
var cont: Array = []
var cua: Array = []
var do_trong := {}

# kho do
var slots := [
	{"id": "tay", "label": "Trống", "have": true},
	{"id": "den", "label": "Đèn pin", "have": true},
	{"id": "sung", "label": "Súng", "have": false},
	{"id": "giay", "label": "Mảnh giấy", "have": false},
	{"id": "ma_cua", "label": "Mật mã cửa", "have": false},
	{"id": "ma_ket", "label": "Mật mã két", "have": false},
	{"id": "khoa_ket", "label": "Chìa khoá két", "have": false},
	{"id": "tim", "label": "Trái tim", "have": false},
]
var hand := {"L": 0, "R": 1}
var batt := 0
var torch_on := true
var torch_batt := 150.0

# chu tren man hinh
var prompt := ""
var toast_txt := ""
var toast_t := 0.0
var objective := "Đi một vòng quanh nhà (bản thử Godot)"

# dieu khien
var dien_thoai := false
var hud: Control
var go := {"move": Vector2.ZERO, "look": Vector2.ZERO, "dung": false, "nhay": false,
		"sprint": false}
var den_moon: Dictionary
var den_ngu: Array = []
var den_pin: Dictionary


func _ready() -> void:
	dien_thoai = OS.has_feature("mobile") or OS.get_environment("SN18_DT") != ""
	var f := FileAccess.open("res://du_lieu/nha.json", FileAccess.READ)
	D = JSON.parse_string(f.get_as_text())
	H = D["hang"]
	vat.shader = load("res://the_gioi.gdshader")
	_dung_nha()
	cam = Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.fov = H["FOV"]
	cam.near = 0.06
	cam.far = 120.0
	add_child(cam)
	for k in vm:
		var mi: Node3D = vm[k]
		remove_child(mi)
		cam.add_child(mi)
		mi.transform = Transform3D.IDENTITY
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	var fc: Array = D["fog"][1]
	e.background_color = Color(fc[0] / 255.0, fc[1] / 255.0, fc[2] / 255.0) * 0.55
	env.environment = e
	add_child(env)
	pos = _v3(D["spawn"])
	hud = preload("res://hud.gd").new()
	hud.game = self
	var lop := CanvasLayer.new()
	add_child(lop)
	lop.add_child(hud)
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	if not dien_thoai:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	toast("Bản thử: căn nhà cửa 1 làm bằng Godot", 4.0)


func _v3(a) -> Vector3:
	return Vector3(a[0], a[1], a[2])


# ------------------------------------------------------------------ dung nha
func _dung_nha() -> void:
	var bin := FileAccess.get_file_as_bytes("res://du_lieu/nha.bin")
	var fl := bin.to_float32_array()
	for nd in D["nodes"]:
		var off: int = nd["off"]
		var n: int = nd["n"]
		var vx := PackedVector3Array()
		var co := PackedColorArray()
		var uv := PackedVector2Array()
		vx.resize(n * 3)
		co.resize(n * 3)
		uv.resize(n * 3)
		for i in n:
			var b := (off + i) * 13
			var c := Color(fl[b + 9] / 255.0, fl[b + 10] / 255.0, fl[b + 11] / 255.0)
			var em := Vector2(fl[b + 12], 0.0)
			for k in 3:
				vx[i * 3 + k] = Vector3(fl[b + k * 3], fl[b + k * 3 + 1], fl[b + k * 3 + 2])
				co[i * 3 + k] = c
				uv[i * 3 + k] = em
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = vx
		arr[Mesh.ARRAY_COLOR] = co
		arr[Mesh.ARRAY_TEX_UV] = uv
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		m.surface_set_material(0, vat)
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.name = nd["ten"]
		mi.position = _v3(nd["pos"])
		if nd["Rm"] != null:
			var R: Array = nd["Rm"]
			mi.basis = Basis(Vector3(R[0][0], R[1][0], R[2][0]), Vector3(R[0][1], R[1][1], R[2][1]),
					Vector3(R[0][2], R[1][2], R[2][2]))
		else:
			_dat_goc(mi, nd["yaw"], nd["pitch"])
		mi.visible = nd["hien"]
		mi.set_meta("yaw", nd["yaw"])
		mi.set_meta("pitch", nd["pitch"])
		if nd["ten"].begins_with("vm_"):
			vm[nd["ten"].substr(3)] = mi
		add_child(mi)
		nut[nd["ten"]] = mi
	platforms = D["platforms"]
	blockers = D["blockers"].duplicate(true)
	items = D["items"].duplicate(true)
	cont = D["containers"].duplicate(true)
	cua = D["cua"].duplicate(true)
	for c in cua:
		c["k"] = 1.0
	for it in D["trong_tu"]:
		do_trong[it["id"]] = it
	_loc_tuong()
	den_moon = D["moon"]
	den_ngu = D["den_ngu"]
	den_pin = D["torch"]


func _dat_goc(mi: Node3D, y: float, p: float) -> void:
	mi.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)


func _loc_tuong() -> void:
	tuong = []
	for b in blockers:
		if b[5] - b[4] >= 1.2:
			tuong.append(b)


# ------------------------------------------------------------------ vat ly
func ground_at(x: float, z: float, y = null, r: float = -1.0):
	if r < 0:
		r = H["FOOT_R"]
	var best = null
	var rr := r * r
	for pl in platforms:
		var x0: float = pl[0]
		var x1: float = pl[1]
		var z0: float = pl[2]
		var z1: float = pl[3]
		var top: float = pl[4]
		var cx := clampf(x, x0, x1)
		var cz := clampf(z, z0, z1)
		var dx := x - cx
		var dz := z - cz
		if dx * dx + dz * dz > rr:
			continue
		if pl.size() > 5 and pl[5] != null:
			var dd: Array = pl[5]
			var a0 := x0 if int(dd[0]) == 0 else z0
			var a1 := x1 if int(dd[0]) == 0 else z1
			var c := cx if int(dd[0]) == 0 else cz
			var t := clampf((c - a0) / maxf(1e-6, a1 - a0), 0.0, 1.0)
			top = dd[1] + (dd[2] - dd[1]) * t
		if y != null and top > y:
			continue
		if best == null or top > best:
			best = top
	return best


func tran_at(x: float, z: float, y: float):
	var hs: Dictionary = D["house"]
	if not (hs["x0"] <= x and x <= hs["x1"] and hs["z0"] <= z and z <= hs["z1"]):
		return null
	var tran: float = D["roof_y"]
	for pl in platforms:
		if pl.size() > 5 and pl[5] != null:
			continue
		if pl[0] <= x and x <= pl[1] and pl[2] <= z and z <= pl[3] and pl[4] > y + .5:
			tran = minf(tran, pl[4] - (D["floor2_y"] - D["wall_h"]))
	return tran


func blocked(x: float, z: float, y: float) -> bool:
	var top := y + (1.15 if crouch else 1.70)
	var br: float = H["BODY_R"]
	for b in blockers:
		if x + br > b[0] and x - br < b[1] and z + br > b[2] and z - br < b[3] \
				and top > b[4] and y < b[5] - 0.02:
			return true
	return false


func eye_pos() -> Vector3:
	var h: float = H["EYE_CROUCH"] if crouch else H["EYE_STAND"]
	var e := pos
	e.y += h
	if on_ground:
		e.y += sin(step_t * 9.0) * .022 * bob
	return e


func forward() -> Vector3:
	var cp := cos(pitch)
	return Vector3(-sin(yaw) * cp, sin(pitch), -cos(yaw) * cp)


func di_chuyen(dt: float, mv: Vector2, chay: bool, nhay: bool) -> void:
	var mx := mv.x
	var mz := mv.y
	var run := chay and not crouch and mz > 0
	var spd: float = H["SPD_CROUCH"] if crouch else (H["SPD_RUN"] if run else H["SPD_WALK"])
	if mx != 0 or mz != 0:
		var n := sqrt(mx * mx + mz * mz)
		if n > 1.0:
			mx /= n
			mz /= n
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		var rx := cos(yaw)
		var rz := -sin(yaw)
		var vx := (fx * mz + rx * mx) * spd * dt
		var vz := (fz * mz + rz * mx) * spd * dt
		if not blocked(pos.x + vx, pos.z, pos.y):
			pos.x += vx
		if not blocked(pos.x, pos.z + vz, pos.y):
			pos.z += vz
		bob = minf(1.0, bob + dt * 5)
		step_t += dt * (1.9 if run else (1.0 if not crouch else .55))
	else:
		bob *= .90
	if nhay:
		jump_buf = H["JUMP_BUF"]
	jump_buf = maxf(0.0, jump_buf - dt)
	coyote = maxf(0.0, coyote - dt)
	if jump_buf > 0 and coyote > 0:
		vel_y = H["JUMP_V"]
		on_ground = false
		coyote = 0.0
		jump_buf = 0.0
	vel_y -= H["GRAV"] * dt
	pos.y += vel_y * dt
	if vel_y > 0:
		var tr = tran_at(pos.x, pos.z, pos.y)
		var cao := (1.15 if crouch else 1.70) + .10
		if tr != null and pos.y + cao > tr:
			pos.y = tr - cao
			vel_y = 0.0
	var g = ground_at(pos.x, pos.z, pos.y + 0.45)
	if g != null and pos.y <= g + .001 and vel_y <= 0:
		pos.y = g
		vel_y = 0.0
		on_ground = true
		coyote = H["COYOTE"]
	else:
		on_ground = false
	if pos.y < -9.0:
		pos = _v3(D["spawn"])
		vel_y = 0.0


# ------------------------------------------------------------------ tuong tac
func thay_duoc(x0: float, z0: float, x1: float, z1: float, y: float) -> bool:
	var tu := []
	for t in tuong:
		if t[0] < x1 and x1 < t[1] and t[2] < z1 and z1 < t[3]:
			continue
		if t[0] < x0 and x0 < t[1] and t[2] < z0 and z0 < t[3]:
			continue
		if t[4] < y + 1.3 and t[5] > y + 0.3:
			tu.append(t)
	if tu.is_empty():
		return true
	var n := maxi(2, int(Vector2(x1 - x0, z1 - z0).length() / 0.18))
	for i in range(1, n):
		var k := float(i) / n
		var x := x0 + (x1 - x0) * k
		var z := z0 + (z1 - z0) * k
		for t in tu:
			if t[0] < x and x < t[1] and t[2] < z and z < t[3]:
				return false
	return true


func _nhin(eye: Vector3, fw: Vector3, diem: Vector3, r: float, tam: float):
	var v := diem - eye
	var d := v.length()
	var doc := v.dot(fw)
	if d > tam or doc <= .05 or absf(v.y) > 2.2:
		return null
	var lech := sqrt(maxf(0.0, d * d - doc * doc))
	var cho := r + .06 * doc
	if lech > cho:
		return null
	if not thay_duoc(pos.x, pos.z, diem.x, diem.z, pos.y):
		return null
	return lech / cho + d * .05


func tuong_tac(bam: bool) -> void:
	prompt = ""
	var eye := eye_pos()
	var fw := forward()
	var best = null
	var bk := ""
	var bo = null
	for it in items:
		var p := _v3(it["pos"]) + Vector3(0, .05, 0)
		var sc = _nhin(eye, fw, p, .22, 2.3)
		if sc != null and (best == null or sc < best):
			best = sc; bk = "item"; bo = it
	for ct in cont:
		if not ct["open"]:
			var w: float = ct.get("w", .8)
			var h: float = ct.get("h", 1.0)
			var p := Vector3(ct["x"], ct.get("y", 0.0) + minf(h, 1.7) * .5, ct["z"])
			var sc = _nhin(eye, fw, p, minf(.55, maxf(w, h) * .5), 2.4)
			if sc != null and (best == null or sc < best):
				best = sc; bk = "cont"; bo = ct
	for cu in cua:
		var sc = _nhin(eye, fw, Vector3(cu["x"], cu["y"] + 1.0, cu["z"]), .50, 2.3)
		if sc != null and (best == null or sc < best):
			best = sc; bk = "cua"; bo = cu
	var sp: Array = D["safe_pt"]
	var sc2 = _nhin(eye, fw, Vector3(sp[0], .45, sp[2]), .45, 2.3)
	if sc2 != null and (best == null or sc2 < best):
		best = sc2; bk = "safe"; bo = null
	if best == null:
		return
	if bk == "item":
		prompt = "[Dùng]  Nhặt " + bo["label"]
		if bam:
			_nhat(bo)
	elif bk == "cont":
		prompt = "[Dùng]  Mở " + bo["label"]
		if bam:
			_mo_tu(bo)
	elif bk == "cua":
		if bo["khoa"]:
			prompt = "[Dùng]  Ổ khoá số"
			if bam:
				toast("Ổ khoá số — bản thử chưa làm phần này", 2.6)
		else:
			prompt = ("[Dùng]  Đóng " if bo["open"] else "[Dùng]  Mở ") + bo["nhan"]
			if bam:
				_mo_cua(bo, not bo["open"])
	elif bk == "safe":
		prompt = "[Dùng]  Két sắt"
		if bam:
			toast("Két sắt — bản thử chưa làm phần này", 2.6)


func _nhat(it: Dictionary) -> void:
	items.erase(it)
	var nd = nut.get("it_" + it["id"])
	if nd:
		nd.visible = false
	if it["kind"] == "battery":
		batt += 1
		toast("Viên pin  (đang có %d)" % batt)
	else:
		toast(it["label"])


func _mo_tu(ct: Dictionary) -> void:
	ct["open"] = true
	ct["k"] = 0.0
	for iid in ct.get("chua", []):
		if do_trong.has(iid):
			var it = do_trong[iid]
			do_trong.erase(iid)
			var nd = nut.get("it_" + iid)
			if nd:
				nd.visible = true
			items.append(it)
	if ct.get("content") != null:
		var nd = nut.get(ct["content"])
		if nd:
			nd.visible = true


func _mo_cua(cu: Dictionary, m: bool) -> void:
	if cu["open"] == m:
		return
	cu["open"] = m
	cu["k"] = 0.0
	var b = null
	for x in blockers:
		if x == cu["blk"]:
			b = x
	if m and b != null:
		blockers.erase(b)
	elif not m and b == null:
		blockers.append(cu["blk"])
	_loc_tuong()


func toast(s: String, dur: float = 2.6) -> void:
	toast_txt = s
	toast_t = dur


# ------------------------------------------------------------------ do dac
func holding(h: String) -> String:
	return slots[hand[h]]["id"]


func torch_hand():
	for h in ["L", "R"]:
		if holding(h) == "den":
			return h
	return null


func chon_o(i: int) -> void:
	# cham vao o: cam len tay phai; cham lai o dang cam: den -> bat/tat, het pin thi thay
	if i >= slots.size() or not slots[i]["have"]:
		return
	if hand["R"] == i:
		if slots[i]["id"] == "den":
			if torch_batt < 30 and batt > 0:
				batt -= 1
				torch_batt = 210.0
				torch_on = true
				toast("Đã thay pin mới.")
			elif torch_batt > 0:
				torch_on = not torch_on
			else:
				toast("Đèn hết pin.")
		return
	if hand["L"] == i and i != 0:
		hand["L"] = 0
	hand["R"] = i


func doi_tay() -> void:
	var a = hand["L"]
	hand["L"] = hand["R"]
	hand["R"] = a


# ------------------------------------------------------------------ vong lap
var _chup_i := 0
var _thu_i := 0


func _nhin_vao(p: Vector3) -> void:
	var v := p - eye_pos()
	yaw = atan2(-v.x, -v.z)
	pitch = atan2(v.y, Vector2(v.x, v.z).length())


func _thu() -> void:
	# thu tu dong: di bo, mo cua, mo tu, nhat pin; in ket qua va chup anh
	var S := OS.get_environment("SN18_THU")
	_thu_i += 1
	var f := _thu_i
	if f == 5:
		print("[thu] dung o ", pos)
	if f >= 10 and f < 70:
		go["move"] = Vector2(0, 1)             # di thang 1 giay
	if f == 70:
		go["move"] = Vector2.ZERO
		print("[thu] di toi ", pos)
		pos = Vector3(-5.4, 0, 0.0)
		_nhin_vao(Vector3(-5.4, 1.0, 1.2))
	if f == 75:
		print("[thu] nhac: ", prompt)
		go["dung"] = true
	if f == 120:
		get_viewport().get_texture().get_image().save_png(S + "_cua.png")
		print("[thu] cua khach mo: ", cua[1]["open"])
		pos = Vector3(-4.0, 0, 5.3)
		_nhin_vao(Vector3(-4.0, 0.8, 6.77))
	if f == 125:
		print("[thu] nhac: ", prompt)
		go["dung"] = true
	if f == 180:
		print("[thu] tu sach mo: ", cont[0]["open"], "  nhac: ", prompt)
		get_viewport().get_texture().get_image().save_png(S + "_tu.png")
		_nhin_vao(Vector3(-4.0, 0.6, 6.77))
	if f == 185:
		print("[thu] nhac: ", prompt)
		go["dung"] = true
	if f == 200:
		print("[thu] pin: ", batt)
		get_tree().quit()


func _chup() -> void:
	# thu tu dong: SN18_CHUP="duong_dan.png;x;y;z;yaw;pitch;den(0/1)"
	var a := OS.get_environment("SN18_CHUP").split(";")
	_chup_i += 1
	if _chup_i == 2 and a.size() >= 7:
		pos = Vector3(float(a[1]), float(a[2]), float(a[3]))
		yaw = float(a[4])
		pitch = float(a[5])
		torch_on = a[6] == "1"
	if _chup_i == 120:
		get_viewport().get_texture().get_image().save_png(a[0])
		print("[chup] ", a[0], " fps ", Engine.get_frames_per_second(), " hud ", hud.size, " ", hud.f_nho)
		get_tree().quit()


var _log_t := 0.0


func _process(dt: float) -> void:
	_log_t += dt
	if _log_t > 5.0:                       # ghi FPS vao log (dien thoai ao doc duoc)
		_log_t = 0.0
		print("[fps] ", Engine.get_frames_per_second())
	if OS.get_environment("SN18_CHUP") != "":
		_chup()
	if OS.get_environment("SN18_THU") != "":
		_thu()
	dt = minf(dt, 0.1)
	t_tong += dt
	toast_t -= dt
	var mv: Vector2 = go["move"]
	var chay: bool = go["sprint"]
	var dung: bool = go["dung"]
	var nhay: bool = go["nhay"]
	if not dien_thoai:
		mv = Vector2.ZERO
		if Input.is_key_pressed(KEY_A): mv.x -= 1
		if Input.is_key_pressed(KEY_D): mv.x += 1
		if Input.is_key_pressed(KEY_W): mv.y += 1
		if Input.is_key_pressed(KEY_S): mv.y -= 1
		chay = Input.is_key_pressed(KEY_SHIFT)
	yaw -= go["look"].x * H["MOUSE_SENS"]
	pitch = clampf(pitch - go["look"].y * H["MOUSE_SENS"], -1.35, 1.35)
	go["look"] = Vector2.ZERO
	di_chuyen(dt, mv, chay, nhay)
	tuong_tac(dung)
	go["dung"] = false
	go["nhay"] = false
	# den pin het dan
	if torch_hand() != null and torch_on:
		torch_batt -= dt
		if torch_batt <= 0:
			torch_batt = 0.0
			torch_on = false
			toast("Đèn pin tắt ngóm.")
	# cua + tu dang mo
	for cu in cua:
		if cu["k"] < 1.0:
			cu["k"] = minf(1.0, cu["k"] + dt / 0.55)
			var kk: float = cu["k"] * cu["k"] * (3 - 2 * cu["k"])
			var mi: Node3D = nut[cu["node"]]
			_dat_goc(mi, cu["yaw"] * (kk if cu["open"] else 1.0 - kk), mi.get_meta("pitch"))
	for ct in cont:
		if ct["open"] and ct["k"] < 1.0:
			ct["k"] = minf(1.0, ct["k"] + dt / 0.85)
			var kk: float = ct["k"] * ct["k"] * (3 - 2 * ct["k"])
			var mi: Node3D = nut[ct["door"]]
			if ct.get("truot") != null:
				var tr: Array = ct["truot"]
				mi.position.x = ct["x"] + tr[0] * kk
				mi.position.z = ct["z"] + tr[1] * kk
			elif absf(ct["yaw"]) > 0.01:
				_dat_goc(mi, ct.get("yaw0", 0.0) + ct["yaw"] * kk, mi.get_meta("pitch"))
			else:
				_dat_goc(mi, mi.get_meta("yaw"), 1.30 * kk)
	# camera
	var e := eye_pos()
	cam.position = e
	cam.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	_tay(dt)
	_dat_den(e)


func _tay(_dt: float) -> void:
	# tay cam do: theo camera, nhun nhe khi di (y nhu sync_viewmodel ban Python)
	var bx := sin(step_t * 9.0) * .013 * bob
	var by := -absf(cos(step_t * 9.0)) * .011 * bob + .042
	var lit := torch_on and torch_batt > 0
	for k in vm:
		vm[k].visible = false
		vm[k].position = Vector3(bx, by, 0)
	for h in ["L", "R"]:
		var it := holding(h)
		if it == "den":
			if vm.has("den_" + h): vm["den_" + h].visible = true
			if vm.has("lens_" + h): vm["lens_" + h].visible = lit
		elif it == "sung":
			if vm.has("sung_" + h): vm["sung_" + h].visible = true


func _dat_den(e: Vector3) -> void:
	var ds := [den_moon]
	var fw := forward()
	var pin = null
	if torch_on and torch_batt > 0 and torch_hand() != null:
		var w := clampf(torch_batt / 25.0, 0.25, 1.0)
		var flick := 1.0 + 0.05 * sin(t_tong * 31) * (1.2 - w)
		pin = {"pos": [e.x + fw.x * .15, e.y + fw.y * .15, e.z + fw.z * .15],
				"col": den_pin["col"], "it": 1.18 * w * flick, "r": den_pin["r"],
				"dir": fw, "cos_in": den_pin["cos_in"], "cos_out": den_pin["cos_out"]}
		ds.append(pin)
	for l in den_ngu:
		var p: Array = l["pos"]
		if (p[0] - e.x) * (p[0] - e.x) + (p[2] - e.z) * (p[2] - e.z) < 100:
			ds.append(l)
	var lp := []
	var lc := []
	var ld := []
	var li := []
	for i in 8:
		if i < ds.size():
			var l: Dictionary = ds[i]
			var p: Array = l["pos"]
			var c: Array = l["col"]
			lp.append(Vector4(p[0], p[1], p[2], l["r"]))
			lc.append(Vector4(c[0], c[1], c[2], l["it"]))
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
	var a: Array = D["amb"]
	var fg: Array = D["fog"]
	vat.set_shader_parameter("amb", Vector3(a[0], a[1], a[2]) / 255.0)
	vat.set_shader_parameter("nl", mini(ds.size(), 8))
	vat.set_shader_parameter("lp", lp)
	vat.set_shader_parameter("lc", lc)
	vat.set_shader_parameter("ld", ld)
	vat.set_shader_parameter("lin", li)
	vat.set_shader_parameter("mat", e)
	vat.set_shader_parameter("fogd", fg[0])
	vat.set_shader_parameter("fogc", Vector3(fg[1][0], fg[1][1], fg[1][2]))
	vat.set_shader_parameter("hat", float(int(t_tong * 60) % 997))


func _unhandled_input(ev: InputEvent) -> void:
	if dien_thoai:
		return
	if ev is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		go["look"] += ev.relative
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_E: go["dung"] = true
			KEY_SPACE: go["nhay"] = true
			KEY_CTRL: crouch = not crouch
			KEY_C: doi_tay()
			KEY_F:
				if torch_hand() != null and torch_batt > 0:
					torch_on = not torch_on
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			_:
				if ev.keycode >= KEY_1 and ev.keycode <= KEY_8:
					chon_o(ev.keycode - KEY_1)
	elif ev is InputEventMouseButton and ev.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif ev.button_index == MOUSE_BUTTON_LEFT:
			go["dung"] = true
