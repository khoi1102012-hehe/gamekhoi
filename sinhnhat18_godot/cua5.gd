extends Cua3Goc
# Cua 5: hu khong, con mat Chua Quy, ba canh hoi tuong, chon "Duoc" / "Co con cak",
# bi bop co hoac bi giam o nguc, bay len cot troi toi cong xam. Giong Chapter5 ben Python.

var c5: Khu
var ct := 0.0
var seq_i := 0
var seq: Array = []
var giu := false
var toi := 0.0
var tim := 0.0
var nhac := 0.0
var mo := 0.0
var bop_t = null
var roi_v := 0.0
var eye_h_giat := 0.0
var chon_i := 0
var _mx_cu := 0.0
var _chuot_cu := Vector2(9, 9)
var cho_hu = null
var ngoi_tu = null
var cui_pt0 := 0.0
var torch_batt_mang := 120.0
# con mat
var mat: NutP
var mat_v0: PackedVector3Array
var mat_v1: PackedVector3Array
var mat_v2: PackedVector3Array   # hinh nham mat (thay cho bop dep ca mat khi chop)
var _nham_ve := -1.0
var mat_arr: Array
var cuoi := 0.0
var cuoi_t := 0.0
var _cuoi_ve := -1.0
var mat_a := 0.0
var mat_xa := 8.5
var mat_xa_muc := 8.5
var mat_p := Vector3.ZERO
var mat_mo := 0.0
var mo_mat := false
var chop_t := 3.0
var tay_goc := Vector3.ZERO
var tay_ra := false
var tay_k := 0.0
var tay_dau := Vector3.ZERO
var tay_u := Vector3.FORWARD
var bui: Array = []
var nam: Array = []
var ong: Array = []
var vung: Array = []
# hoi tuong
var me_nodes: Array = []
var h_giot: Array = []
var bua: Array = []
var bua_duong: Array = []
var bua_tam := Vector3.ZERO
var bua_dai := 0.0
var bua_c0 := Vector3.ONE
var bua_vat: ShaderMaterial
var bua_sang_t = null
var may_rong := false
var dao_roi = null
var ngon_ve = null
var bo_bay = null
var me2_co := Vector3.ZERO
var KM := {}                     # khung me: M, Fv, Rv, yaw, tam
# bay len cong
var bay_pt0 := 0.0
var bay_yw0 := 0.0
var bay_qua := 0
var bay_ha = null
var cong_mo_t := 0.0
var cong_ke := false
var vong_em := 1.0
var _het := false


func bat_dau() -> void:
	nut_hien = ["dung", "nhay", "ngoi", "dung2"]
	so_cua = 5
	area = "quy"
	K = JSON.parse_string(FileAccess.get_file_as_string("res://du_lieu/hang.json"))
	c5 = Khu.new()
	c5.dung_visible = true
	add_child(c5)
	c5.nap("c5", sh)
	khu = c5
	N = c5.N
	am.nap_bang("c5")
	for k in c5.D["lights"]:
		L[k] = den_tu(c5.D["lights"][k])
	W = giai(c5.D["W"])
	var lz: Array = c5.D["lamp_zone"]
	for i in W["lamps"].size():
		W["lamps"][i][0]["zone"] = lz[i]
	for k in ["mat_light", "bua_light", "xe_light", "cong_trang"]:
		L[k]["it"] = 0.0
	vong_em = float(c5.D["vong_em"])
	var km: Dictionary = c5.D["khung_me"]
	KM = {"M": a3(km["M"]), "Fv": a3(km["Fv"]), "Rv": a3(km["Rv"]), "yaw": float(km["yaw"]),
			"tam": a3(km["tam"])}
	for i in 9:
		bui.append(N["bui.%d" % i])
	mat = N["mat"]
	# hinh moi cua Chua Quy + canh tay (chua_quy_hinh.gd) thay luoi cu trong c5.bin
	var vat0: Material = c5.vats[0]
	_thay_hinh(mat, ChuaQuyHinh.cq_mat(vat0, 0.0, 0.0))
	_thay_hinh(N["tay"], ChuaQuyHinh.cq_tay(vat0))
	_thay_hinh(N["tay_bop"], ChuaQuyHinh.cq_ban_tay(vat0))
	mat_arr = mat.mi.mesh.surface_get_arrays(0)
	mat_v0 = mat_arr[Mesh.ARRAY_VERTEX]
	mat_v1 = ChuaQuyHinh.cq_mat(vat0, 1.0, 0.0).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	mat_v2 = ChuaQuyHinh.cq_mat(vat0, 0.0, 1.0).surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	N["mat_cuoi"].visible = false
	for i in 2:
		nam.append(N["nam.%d" % i])
		ong.append(N["ong.%d" % i])
	vung = [N["tay_bop"]] + nam + ong
	for k in ["h_me", "h_me_than", "h_me_dau", "h_me_tay", "h_me_tay_d", "h_me_tay2", "h_me_tay2_d"]:
		me_nodes.append(N[k])
	for i in 7:
		h_giot.append(N["h_giot.%d" % i])
	bua_vat = c5.vat_rieng()
	for ten in c5.D["bua"]:
		var nd: NutP = N[ten]
		nd._vat = bua_vat
		nd.mi.material_override = bua_vat
		bua.append(nd)
	for d in c5.D["bua_duong"]:
		bua_duong.append([Vector2(d[0][0], d[0][1]), Vector2(d[1][0], d[1][1]), float(d[2]), bool(d[3]),
				N[d[4]] if d[4] != null else null])
	bua_tam = a3(c5.D["bua_tam"])
	bua_dai = float(c5.D["bua_dai"])
	bua_c0 = a3(c5.D["bua_c0"])
	W["cong_san"].visible = false
	# do mang sang tu cua 4: trong hu khong khong dung toi, chi giu de mang tiep
	inv = {"torch": true, "batt": 1, "sung_phep": true, "khoa": true, "thanh": true, "sg": true}
	var s = Luu.snap
	if s is Dictionary:
		var vi = s.get("inv")
		if vi is Dictionary:
			for k in vi:
				if k != "torch_batt":
					inv[k] = vi[k]
			torch_batt_mang = float(vi.get("torch_batt", torch_batt_mang))
		torch_batt_mang = float(s.get("torch_batt", torch_batt_mang))
	var hu := k2("C5_HU")
	pos = Vector3(hu.x, 0, hu.y)
	yaw = 0.0
	pitch = 0.0
	eye_h = K["C5_EYE_STAND"]
	on_ground = true
	coyote = K["C5_COYOTE"]
	zone = "hu"
	phase = "VAO"
	white = 1.0
	fade = 0.0
	mat_xa = K["C5_MAT_XA"]
	mat_xa_muc = mat_xa
	var vao := OS.get_environment("SN18_C5_VAO")
	if vao != "":
		nhay_vao(vao)


func snapshot():
	var d := inv.duplicate()
	d["torch_batt"] = torch_batt_mang
	return {"stage": "quy", "inv": d}


# nhay thang vao giua cua de thu (chi dung luc lam game)
func nhay_vao(moc: String) -> void:
	white = 0.0
	if moc in ["noi", "chon", "duoc", "nguc", "cui", "bay"]:
		bat_dau_hien()
		mat_mo = 1.0
		mo_mat = true
		seq = []
	match moc:
		"noi": bat_dau_noi()
		"chon": bat_dau_chon()
		"duoc": chon_duoc()
		"nguc": bat_dau_dich()
		"cui": het_hoi()
		"bay": bat_dau_bay()
		"hoi": vao_hoi(1)


# ------------------------------------------------------------ thoai
func start_dialog(lines: Array, then = null) -> void:
	if lines.is_empty():
		if then != null:
			then.call()
		return
	dlg = {"lines": lines, "i": 0, "then": then, "id": randi()}
	sub = null


func nhip_nhai() -> void:
	var who = null
	var txt := ""
	var key = null
	if dlg != null:
		who = dlg["lines"][dlg["i"]][0]
		txt = dlg["lines"][dlg["i"]][1]
		key = "dlg%d_%d" % [dlg["id"], dlg["i"]]
	elif sub != null and total >= sub[3]:
		who = sub[0]
		txt = sub[1]
		key = "sub" + str(who) + txt
	if key != talk_key:
		talk_key = key
		talk = lau_nhai(txt) if (who != null and who != "") else 0.0
		if who == "Chúa Quỷ":                 # moi cau han noi la mot tieng u u
			play("quy_noi", .45)
			if txt in K["C5_CAU_CUOI"]:          # cau che gieu: vua noi vua cuoi
				cuoi_t = maxf(talk, txt.length() * .075) + 1.6


func look(rel: Vector2) -> void:
	yaw -= rel.x * K["C5_MOUSE_SENS"]
	pitch = clampf(pitch - rel.y * K["C5_MOUSE_SENS"], -1.45, 1.45)


func nhin_ve(muc: Vector3, dt: float, nhanh := 4.0) -> void:
	# xoay dau nguoi choi ve phia muc (bi khoa, khong tu xoay duoc)
	var e := eye_pos()
	var d := muc - e
	var yw := atan2(-d.x, -d.z)
	var pt := atan2(d.y, Vector2(d.x, d.z).length())
	var k := minf(1.0, dt * nhanh)
	yaw += quay(yw - yaw) * k
	pitch += (pt - pitch) * k


static func muot(u: float) -> float:
	u = clampf(u, 0, 1)
	return u * u * (3 - 2 * u)


static func lerp_m(a: Vector3, b: Vector3, u: float) -> Vector3:
	return a + (b - a) * muot(u)


static func ik5(S: Vector3, T: Vector3, L1: float, L2: float, pole: Vector3) -> Array:
	# tay hai khuc: tra ve [khuyu, dau ngon]. Xa qua tam thi duoi thang tay
	var d := T - S
	var D := d.length()
	if D == 0.0:
		D = 1e-4
	var u := d / D
	var D2 := maxf(absf(L1 - L2) + .01, minf(L1 + L2 - .004, D))
	T = S + u * D2
	var a := (L1 * L1 - L2 * L2 + D2 * D2) / (2 * D2)
	var h := sqrt(maxf(0.0, L1 * L1 - a * a))
	var v := pole - S
	v = v - u * v.dot(u)
	var n := v.length()
	v = v / n if n > 1e-5 else Vector3(0, -1, 0)
	return [S + u * a + v * h, T]


static func noi_khuc(nd: NutP, a: Vector3, b: Vector3) -> void:
	# dat mot khuc tay (mesh doc +Z) noi tu diem a toi diem b
	var d := b - a
	nd.pos = a
	nd.yaw = atan2(d.x, d.z)
	nd.pitch = -atan2(d.y, Vector2(d.x, d.z).length())
	nd.Rm = null


# ------------------------------------------------------------ con mat
func dat_mat_truoc_mat() -> void:
	mat_a = yaw
	mat_xa = mat_xa_muc
	mat_p = cho_mat()


func cho_mat() -> Vector3:
	return Vector3(pos.x - sin(mat_a) * mat_xa,
			pos.y + K["C5_MAT_CAO"] + nhac * .2 + sin(total * 1.1) * .18,
			pos.z - cos(mat_a) * mat_xa)


func _thay_hinh(nd: NutP, m: ArrayMesh) -> void:
	nd.mi.mesh = m
	var bb := m.get_aabb()
	nd.bc = bb.get_center()
	nd.br = bb.size.length() / 2 + .01


func dat_cuoi(k: float, nham := 0.0) -> void:
	# mat dang cuoi / nham: tron dinh cac hinh mat (binh thuong, cuoi, nham)
	var v := PackedVector3Array()
	v.resize(mat_v0.size())
	for i in mat_v0.size():
		v[i] = mat_v0[i] + (mat_v1[i] - mat_v0[i]) * k + (mat_v2[i] - mat_v0[i]) * nham
	mat_arr[Mesh.ARRAY_VERTEX] = v
	var m: ArrayMesh = mat.mi.mesh
	var vat = m.surface_get_material(0)
	m.clear_surfaces()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mat_arr)
	m.surface_set_material(0, vat)


func dien_mat(dt: float) -> void:
	# con mat lo lung theo nguoi choi, luc nao cung nhin vao nguoi choi
	if not mat.visible:
		return
	mat_a += quay(yaw - mat_a) * minf(1.0, dt * K["C5_MAT_XOAY"])
	mat_xa += (mat_xa_muc - mat_xa) * minf(1.0, dt * 2.0)
	mat_p += (cho_mat() - mat_p) * minf(1.0, dt * K["C5_MAT_THEO"])
	if mo_mat:
		mat_mo = minf(1.0, mat_mo + dt / K["C5_MAT_MO_LAU"])
	chop_t -= dt
	var chop := 1.0
	if chop_t < 0:
		chop = absf(chop_t / .09 - 1.0) if chop_t > -.18 else 1.0
		if chop_t <= -.18:
			chop_t = randf_range(3.5, 7.0)
	var e := eye_pos()
	var d := e - mat_p
	var yw := atan2(d.x, d.z)
	var pt := -atan2(d.y, Vector2(d.x, d.z).length())
	var s := 1.0 + (.035 * sin(total * 13.0) if talk > 0 else 0.0)
	cuoi_t = maxf(0.0, cuoi_t - dt)
	var muc := 1.0 if cuoi_t > 0 else 0.0
	cuoi += (muc - cuoi) * minf(1.0, dt * 7.0)
	var nham := 1.0 - clampf(mat_mo * chop, 0.0, 1.0)
	if absf(cuoi - _cuoi_ve) > .004 or absf(nham - _nham_ve) > .01:
		_cuoi_ve = cuoi
		_nham_ve = nham
		dat_cuoi(cuoi, nham)
	var rung := cuoi * absf(sin(total * 11.0)) * .10
	mat.Rm = rot_y(yw) * rot_x(pt) * rot_z(sin(total * 5.5) * .05 * cuoi) \
			* Basis.from_scale(Vector3(s, s, s))
	mat.pos = mat_p + Vector3(0, rung, 0)
	# cai tay nho thoi ra tu con mat, vuon NGANG toi co, tu tu
	var k_muc := 1.0 if tay_ra else 0.0
	var toc: float = dt / K["C5_TAY_RA"] if tay_ra else dt / .6
	tay_k += clampf(k_muc - tay_k, -toc, toc)
	var hien := tay_k > .01
	N["tay"].visible = hien
	N["ban_tay"].visible = false
	N["tay_bop"].visible = hien
	if hien:
		# tay thoi ra tu cai mieng cuoi cua Chua Quy
		var goc: Vector3 = mat_p + mat.Rm * ChuaQuyHinh.MIENG
		tay_goc = goc
		var co := e + rot_y(yaw) * Vector3(0, -.24, -.13)
		var u := tay_k
		var k := u * u * (3 - 2 * u)
		var dau := goc + (co - goc) * k
		dau.y += .03 * sin(total * 2.3) * (1 - k)          # lu du ru ru
		dat_canh_tay(goc, dau)


func dat_canh_tay(goc: Vector3, dau: Vector3) -> void:
	var v := dau - goc
	var Ld := maxf(.05, v.length())
	var ty := atan2(v.x, v.z)
	var tp := -atan2(v.y, Vector2(v.x, v.z).length())
	var tay: NutP = N["tay"]
	tay.pos = goc
	tay.Rm = rot_y(ty) * rot_x(tp) * Basis.from_scale(Vector3(1, 1, Ld))
	var tb: NutP = N["tay_bop"]
	tb.pos = dau
	tb.Rm = null
	tb.yaw = ty
	tb.pitch = tp
	tay_dau = dau
	tay_u = v / Ld


# ------------------------------------------------------------ cac canh
func bat_dau_hien() -> void:
	# con mat mo ra giua hu khong, ngay truoc mat
	phase = "HIEN"
	ct = 0.0
	mat_xa_muc = K["C5_MAT_XA"]
	dat_mat_truoc_mat()
	mat.visible = true
	mat_mo = 0.0
	mo_mat = false
	dat_seq([
		[0.0, func(): play("rumble", .9)],
		[0.5, func(): mo_mat = true],
		[0.9, func(): play("growl", .95)],
		[K["C5_MAT_MO_LAU"] + 1.0, bat_dau_noi],
	])


func bat_dau_noi() -> void:
	phase = "NOI"
	ct = 0.0
	start_dialog(K["C5_LOI_GAP"], vao_hoi_tuong)


func vao_hoi_tuong() -> void:
	# con mat sang rec len, keo nguoi choi vao ky uc
	phase = "SANG"
	ct = 0.0
	giu = true
	cho_hu = [pos, yaw, pitch]
	am.im_lang(90.0)                    # hoi tuong im lang hoan toan, khong nhac
	crouch = false
	eye_h = K["C5_EYE_STAND"]
	dat_seq([
		[0.0, func(): red = .45],
		[1.35, func(): vao_hoi(1)],
	])


func het_hoi() -> void:
	# xong hoi tuong: tro lai hu khong, con mat van o do
	phase = "NOI"
	ct = 0.0
	zone = "hu"
	giu = false
	toi = 1.0
	if cho_hu != null:
		pos = cho_hu[0]
		yaw = cho_hu[1]
		pitch = cho_hu[2]
	eye_h = K["C5_EYE_STAND"]
	dat_mat_truoc_mat()
	start_dialog(K["C5_LOI_THAY"], bat_dau_cui)


# -------------------------------------- cui dau xin loi, con mat doi
func bat_dau_cui() -> void:
	phase = "CUI"
	ct = 0.0
	giu = true
	cui_pt0 = pitch
	dat_seq([
		[1.3, func(): noi("", "Con xin lỗi…", 2.4)],
		[4.0, func(): noi("", "…xin lỗi.", 2.0)],
	])


func dien_cui(dt: float) -> void:
	chay_seq(dt)
	var c := ct
	var cui := -.85
	var lau: float = K["C5_CUI_LAU"]
	if c < lau - 1.0:                          # guc dau xuong roi cu the
		pitch = cui_pt0 + (cui - cui_pt0) * muot(c / 1.5)
	else:                                      # ngang dau len lai
		pitch = cui * (1.0 - muot((c - (lau - 1.0)) / 1.0))
	if c >= lau:
		phase = "NOI"
		ct = 0.0
		giu = false
		start_dialog(K["C5_LOI_BIET"], bat_dau_chon)


func bat_dau_chon() -> void:
	phase = "CHON"
	ct = 0.0
	chon_i = 0
	zoom = {"kind": "chon", "t": 0.0}
	_chuot_cu = chuot_zoom
	if not dien_thoai:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func o_chon() -> Array:
	# hai o tra loi, theo don vi chuot_zoom (chia chieu cao, goc o giua man hinh)
	var s := get_viewport().get_visible_rect().size
	var bw := s.x * .21
	var bh := s.y * .085
	var y := s.y * .56
	var out := []
	for i in 2:
		var cx := s.x * (.36 if i == 0 else .64)
		out.append(Rect2((cx - bw / 2 - s.x / 2) / s.y, (y - s.y * .47) / s.y, bw / s.y, bh / s.y))
	return out


func dien_chon() -> void:
	var mx: float = inp["move"].x
	if absf(mx) > .3 and signf(mx) != signf(_mx_cu):
		chon_i = 0 if mx < 0 else 1
		play("step", .3)
	_mx_cu = mx if absf(mx) > .3 else 0.0
	var sl = inp.get("slot", 0)
	if sl is int and sl in [1, 2]:
		chon_i = sl - 1
	if inp.get("scroll"):
		chon_i = 1 - chon_i
	var tren = null
	var oc := o_chon()
	for i in 2:
		if oc[i].has_point(chuot_zoom):
			tren = i
	if chuot_zoom != _chuot_cu and tren != null:
		chon_i = tren
	_chuot_cu = chuot_zoom
	if ct < .5:
		return
	if co_phim("interact") or (co_phim("shoot") and tren != null):
		zoom = null
		if not dien_thoai:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		if chon_i == 0:
			chon_duoc()
		else:
			bat_dau_dich()


# ---------------------------------------------- "Co con cak" -> nguc tu
func bat_dau_dich() -> void:
	# vong ma phap hien duoi chan, loe tim, nem thang vao nguc
	phase = "DICH"
	ct = 0.0
	giu = true
	N["vong"].pos = Vector3(pos.x, .02, pos.z)
	N["vong"].visible = true
	dat_seq([
		[0.0, func(): play("growl", .9)],
		[0.2, func(): play("nap_phep", .9)],
		[1.9, func(): play("holy", .8)],
		[2.05, vao_nguc],
	])


func vao_nguc() -> void:
	var ng := k2("C5_NGUC")
	N["vong"].visible = false
	mat.visible = false
	N["tay"].visible = false
	N["ban_tay"].visible = false
	for nd in vung:
		nd.visible = false
	zone = "nguc"
	phase = "NGUC"
	ct = 0.0
	giu = false
	pos = Vector3(ng.x, 0, ng.y + .9)
	yaw = 0.0
	pitch = -.05
	tim = 1.0
	white = .6
	shake = .02
	play("dam", .8)


func bat_dau_ngoi() -> void:
	# het 10 giay: tu ngoi xuong, cui gam mat
	phase = "NGOI"
	ct = 0.0
	giu = true
	crouch = false
	ngoi_tu = [eye_h, pitch]
	play("step", .7)


func dien_ngoi(dt: float) -> void:
	ct += dt
	var lau: float = K["C5_NGOI_LAU"]
	var k := minf(1.0, ct / lau)
	k = k * k * (3 - 2 * k)
	var e0: float = ngoi_tu[0]
	var p0: float = ngoi_tu[1]
	eye_h = e0 + (.74 - e0) * k
	pitch = p0 + (-1.02 - p0) * k + sin(total * .9) * .015
	if ct > lau * .55 and ct - dt <= lau * .55:
		play("dap", .45)                        # dit xuong nen da
	toi = minf(.62, ct * .16)
	if ct >= K["C5_NGUC_HET"] and not _het:
		# bi giam mai mai: choi lai cua nay luon, khong hien bang "BAN DA CHET"
		_het = true
		chet_han = true
		if Mang.on:                     # 2 nguoi: bi nhot = chet (xem ban choi; ca hai cung sai thi choi lai)
			xong = "chet"
		elif OS.get_environment("SN18_C5") == "":
			Luu.lam_lai()


# ---------------------------------------------- "Duoc" -> bi bop co
func chon_duoc() -> void:
	phase = "NOI"
	ct = 0.0
	start_dialog(K["C5_LOI_DUOC"], bat_dau_bop)


func bat_dau_bop() -> void:
	# cai tay nho thoi ra tu con mat, bop co nguoi choi nhac bong len
	phase = "BOP"
	ct = 0.0
	giu = true
	crouch = false
	bop_t = null
	var tr: float = .05 + K["C5_TAY_RA"]
	dat_seq([                                  # khong co tieng gi ngoai tieng kho tho
		[0.05, func(): tay_ra = true],
		[tr, bi_bop],
		[tr + K["C5_KHO_THO_TRE"], func(): play("kho_tho", .9)],
		[tr + 1.6, func(): noi("", "Được…", 1.6)],
		[tr + 3.6, func(): noi("", "Được… được…", 1.6)],
		[tr + 5.6, func(): noi("", "Được rồi!", 1.6)],
		[tr + 7.2, tha_ra],
		[tr + 9.0, sau_bop],
	])


func bi_bop() -> void:
	bop_t = 0.0
	shake = .035                   # tieng kho tho vang sau, luc bi nhac bong len


func tha_ra() -> void:
	tay_ra = false
	mat_xa_muc = K["C5_MAT_XA"]
	roi_v = 0.0                    # buong tay: roi tu do xuong dat
	am.tat("kho_tho", .5)


func sau_bop() -> void:
	phase = "NOI"
	ct = 0.0
	giu = false
	start_dialog(K["C5_LOI_CONG"], bat_dau_bay)


func dien_bop(dt: float) -> void:
	chay_seq(dt)
	if tay_ra:
		mat_xa_muc = K["C5_MAT_XA_BOP"]
		if bop_t == null:                          # tay dang vuon toi: nhin theo ban tay
			var w := minf(1.0, tay_k * 1.4)
			var muc := mat_p + (tay_dau + Vector3(0, -.05, 0) - mat_p) * w
			nhin_ve(muc, dt, 2.0 + 3.0 * tay_k)
		else:                                      # da siet: nhac bong len, ngua mat
			bop_t += dt
			var muc_n := 1.45 * minf(1.0, bop_t / 2.6)
			nhac += (muc_n - nhac) * minf(1.0, dt * 2.0)
			mo = minf(1.0, bop_t / 5.0)            # mat mo dan, sieu mo
			shake = maxf(shake, .008 + .008 * absf(sin(total * 3.1)))
			toi = minf(.35, toi + dt * .05)
			nhin_ve(tay_dau - tay_u * .75, dt, 3.0)  # nhin xuong canh tay no, tay minh dang go
	else:
		if nhac > 0:                               # roi xuong dat
			roi_v += dt * 12.0
			nhac -= roi_v * dt
			if nhac <= 0:
				nhac = 0.0
				shake = .05
				eye_h_giat = .35
		if eye_h_giat > 0:                         # khuyu goi xuong roi dung len
			eye_h_giat = maxf(0.0, eye_h_giat - dt * .5)
		mo = maxf(0.0, mo - dt * .45)
		toi = maxf(0.0, toi - dt * .45)


func het_chuong() -> void:
	phase = "END"
	dlg = null


# ------------------------------------- bay len troi toi canh cong xam
func bat_dau_bay() -> void:
	# ngua mat len troi, roi bay thang len qua tung tang mot
	phase = "NGUOC"
	ct = 0.0
	giu = true
	crouch = false
	nhac = 0.0
	bay_pt0 = pitch
	bay_yw0 = yaw
	bay_qua = 0
	bay_ha = null
	cong_mo_t = 0.0
	cong_ke = false
	play("rumble", .7)


func dien_bay(dt: float) -> void:
	var c := ct
	var tg := k2("C5_TANG")
	if phase == "NGUOC":
		var k := muot(c / (K["C5_NGUOC_LAU"] - .3))
		yaw = bay_yw0 + quay(0.0 - bay_yw0) * k
		pitch = bay_pt0 + (1.42 - bay_pt0) * k
		if c >= K["C5_NGUOC_LAU"]:
			# dang nhin thang len cai troi den nen doi cho khong ai thay
			phase = "BAY"
			ct = 0.0
			zone = "tang"
			yaw = 0.0
			pos = Vector3(tg.x, K["C5_BAY_DAY"], tg.y)
			on_ground = false
		return
	var top: float = K["C5_TANG_TOP"]
	if phase == "BAY":
		var u := minf(1.0, c / K["C5_BAY_LAU"])
		var k := u * u * u * (u * (6 * u - 15) + 10)     # tang toc, roi ham lai
		var day: float = K["C5_BAY_DAY"]
		pos.y = day + (top - day) * k
		var e := pos.y + eye_h
		while bay_qua < int(K["C5_TANG_SO"]) and e > K["C5_TANG_Y0"] + K["C5_TANG_CACH"] * bay_qua:
			bay_qua += 1
			play("vung", .55)
		shake = maxf(shake, .006 * sin(PI * u))
		# chui han len khoi san roi moi ha mat xuong nhin thang ve truoc
		if bay_ha == null and e > top + .25:
			bay_ha = c
		if bay_ha != null:
			pitch = 1.42 * (1.0 - muot((c - bay_ha) / 1.5))
		if bay_ha != null and c >= bay_ha + 1.7:
			pos.y = top
			on_ground = true
			phase = "CONG"
			ct = 0.0
			cong_ke = false
			var ml: float = K["C5_CONG_MO_LAU"]
			dat_seq([
				[.6, func(): play("rumble", 1.0)],
				[.7, func(): play("crack", .5)],
				[.7, func(): cong_ke = true],
				[.7 + ml + .7, func(): start_dialog(K["C5_LOI_MO"], het_chuong)],
			])
		return
	# 'CONG': hai canh cong tu tu mo vao trong, anh sang nhat lo ra
	chay_seq(dt)
	pitch *= maxf(0.0, 1.0 - dt * 3)
	var k := 0.0
	if cong_ke:
		cong_mo_t += dt
		var u := minf(1.0, cong_mo_t / K["C5_CONG_MO_LAU"])
		k = u * u * (3 - 2 * u)
		if u < 1.0:
			shake = maxf(shake, .006)
	var g: float = K["C5_CONG_MO_GOC"]
	W["cong_trai"].yaw = g * k
	W["cong_phai"].yaw = -g * k
	W["cong_sang"].dat_em(1.9 * k)                 # long cong trang loa
	W["cong_san"].dat_em(1.1 * k)
	W["cong_san"].visible = k > .01
	# vet sang tren san rong dan theo khe cong (khe hep thi vet hep)
	W["cong_san"].Rm = Basis.from_scale(Vector3(maxf(.06, k), 1, 1))
	L["cong_trang"]["it"] = 2.4 * k * (.94 + .06 * sin(total * 3.1))


# ------------------------------------------------------------ lich dien
func dat_seq(s: Array) -> void:
	s.sort_custom(func(a, b): return a[0] < b[0])
	seq = s
	seq_i = 0


func chay_seq(dt: float) -> void:
	# moc nao dat lich MOI thi khong tang con tro nua (giong ban Python)
	ct += dt
	while seq_i < seq.size() and ct >= seq[seq_i][0]:
		var cu := seq
		var i := seq_i
		cu[i][1].call()
		if not is_same(seq, cu) or seq_i != i:
			return
		seq_i = i + 1


func dat_may(p: Vector3, nhin: Vector3) -> void:
	# dat camera o p, ngo ve nhin. Dung cho cac canh hoi tuong
	pos = Vector3(p.x, p.y - K["C5_EYE_STAND"], p.z)
	var d := nhin - p
	yaw = atan2(-d.x, -d.z)
	pitch = atan2(d.y, Vector2(d.x, d.z).length())
	bob = 0.0
	vel_y = 0.0


# ------------------------------------------------------------ hoi tuong
func vao_hoi(n: int) -> void:
	phase = "HOI%d" % n
	ct = 0.0
	seq_i = 0
	zone = "h%d" % n
	toi = 1.0
	giu = true
	dlg = null
	sub = null
	if n == 1:
		var h1 := k2("C5_H1")
		for nd in me_nodes + [N["h_dao"]]:
			nd.visible = true
		dao_roi = null
		N["h_vung"].visible = false
		me_dien(0.0, -K["C5_CAT_LAU"])
		L["bua_light"]["it"] = 0.0
		# doan cua tay quay gan cho thay ro; luc cui xuong ve moi lui ra xa
		var mc := k2("C5_ME_CHO")
		var mx := h1.x + mc.x
		var mz := h1.y + mc.y
		dat_may(Vector3(mx + 1.05, 1.20, mz - 1.20), Vector3(mx + .05, .72, mz - .25))
		may_rong = false
		bua_sang_t = null
		bua_vat.set_shader_parameter("nhan_mau", Vector3.ONE)
		bua_vat.set_shader_parameter("em_dat", .55)
		bua_vat.set_shader_parameter("em_chi_sang", false)
		dat_seq([
			[1.42, func(): red = .30],
			[K["C5_CAT_LAU"] + K["C5_BUA_SANG"], bua_sang_len],
		])
	elif n == 2:
		var h2 := k2("C5_H2")
		for k in ["h_bo", "h_bo_dau", "h_bo_chanL", "h_bo_chanR", "h_xe"]:
			N[k].visible = true
		N["h_mau"].visible = false
		N["h_xe"].pos = Vector3(h2.x + 30.0, 0, h2.y + K["C5_XE_Z"])
		N["h_xe"].yaw = -PI / 2                    # chay ve huong -X
		L["xe_light"]["it"] = 0.0
		bo_bay = null
		dat_may(Vector3(h2.x - 9.6, 2.45, h2.y - 8.2), Vector3(h2.x + .40, 1.10, h2.y + 1.0))
		dat_seq([[K["C5_TONG_T"], tong_xe]])
	else:
		var h3 := k2("C5_H3")
		for k in ["h_me2", "h_me2_dau", "h_la", "h_la_dau"]:
			N[k].visible = true
		# ngoi sat vai nhau. Than me nghieng nhe sang nguoi kia, dau nga len vai han
		N["h_la"].pos = Vector3(h3.x + .36, .18, h3.y + .88)
		N["h_la"].yaw = 0.0
		N["h_la_dau"].pos = Vector3(h3.x + .36, .18 + 1.185, h3.y + .91)
		N["h_la_dau"].yaw = 0.0
		var goc := Vector3(h3.x - .06, .18, h3.y + .88)
		var Rz := rot_z(-.10)
		var hong := Vector3(0, .50, .03)
		N["h_me2"].pos = goc + hong - Rz * hong      # xoay quanh hong
		N["h_me2"].Rm = Rz
		me2_co = N["h_me2"].pos + Rz * Vector3(0, 1.185, .03)
		N["h_me2_dau"].pos = me2_co
		N["h_me2_tien"].visible = true              # nam tien tren tay trai
		N["h_me2_tien"].pos = N["h_me2"].pos + Rz * Vector3(-.22, .82, -.46)
		dat_may(Vector3(h3.x - .05, 1.52, h3.y - 2.55), Vector3(h3.x + .02, 1.06, h3.y + .90))
		dat_seq([])


func bua_sang_len() -> void:
	# ghi ten xong: vong bua bung sang
	bua_sang_t = ct
	flash = .35


func tong_xe() -> void:
	# mui xe huc trung bo
	shake = .030
	red = .55
	bo_bay = ct


func dien_hoi1(dt: float) -> void:
	# me cua tay lay mau, roi ve vong bua nho truoc goi bang ngon tay.
	# Ngon tay di toi dau thi vet mau hien toi do.
	chay_seq(dt)
	toi = maxf(.12, toi - dt * 1.1)
	var t5: float = ct - K["C5_CAT_LAU"]             # dong ho cua doan ve bua
	var tx := bua_tam.x
	var tz := bua_tam.z
	if not may_rong and ct > 2.6:
		may_rong = true
		dat_may(Vector3(tx + 1.45, 1.38, tz - 1.30), Vector3(tx - .05, .22, tz + .05))
	# ngon tay da di duoc bao xa tren duong ve
	var v0: float = K["C5_VE_T0"]
	var v1: float = K["C5_VE_T1"]
	var k := clampf((t5 - v0) / (v1 - v0), 0, 1)
	var s_ve := k * bua_dai
	var xong_k := k
	var da := 0.0
	var ngon = null
	var nhac_tay := false
	for d in bua_duong:
		var Ld: float = d[2]
		var nd = d[4]
		if s_ve >= da + Ld:
			if nd != null:
				nd.visible = true
		else:
			if nd != null:
				nd.visible = false
			if ngon == null:
				var f: float = (s_ve - da) / Ld if Ld > 0 else 0.0
				ngon = d[0] + (d[1] - d[0]) * f
				nhac_tay = not d[3]
		da += Ld
	for nd in bua:
		nd.pos = bua_tam
	if ngon == null:
		ngon = bua_duong[-1][1]
	ngon_ve = Vector3(tx + ngon.x, .07 if nhac_tay else .012, tz + ngon.y)
	L["bua_light"]["it"] = .25 * xong_k
	if bua_sang_t != null:
		# sang dan len trong nua giay, roi chap chon sang
		var kk := minf(1.0, (ct - bua_sang_t) / .5)
		var nhap := .85 + .15 * sin(ct * 9.0)
		var sang := Vector3(255, 30, 22)
		var m := Vector3.ONE + (sang / bua_c0 - Vector3.ONE) * kk
		bua_vat.set_shader_parameter("nhan_mau", m)
		bua_vat.set_shader_parameter("em_dat", .55 + .60 * kk * nhap)
		L["bua_light"]["it"] = .25 + 2.0 * kk * nhap
	me_dien(dt, t5, xong_k)
	if t5 > K["C5_BUA_HET"]:
		for nd in me_nodes + [N["h_dao"], N["h_vung"]] + h_giot + bua:
			nd.visible = false
		L["bua_light"]["it"] = 0.0
		vao_hoi(2)


func me_dien(dt: float, t5: float, _xong := 0.0) -> void:
	# me quy ngoi len got canh vong bua. Dau: cua dao vao long ban tay trai,
	# mau nho xuong san. Roi gap nguoi ve truoc, tay trai ve, tay phai chong san.
	var c := ct
	var M: Vector3 = KM["M"]
	var Fv: Vector3 = KM["Fv"]
	var Rv: Vector3 = KM["Rv"]
	var yw: float = KM["yaw"]
	var tam: Vector3 = KM["tam"]
	var up := Vector3.UP
	var kc := muot((c - 2.6) / .8)                 # gap nguoi xuong de ve
	var cui := .10 + 1.20 * kc
	# vuon xa thi nhom hong len, nghieng theo ngon tay cho voi toi
	var ngon = ngon_ve if t5 >= 0 else null
	var lech := Vector3.ZERO
	if ngon != null:
		var d: Vector3 = ngon - M
		var fw := d.dot(Fv)
		var lat := d.dot(Rv)
		lech = Fv * clampf((fw - .55) * .45, 0.0, .08) + Rv * clampf(lat * .28, -.07, .07)
	var hip := M + up * .40 + lech
	var R := rot_y(yw) * rot_x(-cui)
	var hm: NutP = N["h_me"]
	hm.pos = M
	hm.yaw = yw
	var th: NutP = N["h_me_than"]
	th.pos = hip
	th.yaw = yw
	th.pitch = -cui
	var dau: NutP = N["h_me_dau"]
	dau.pos = hip + R * Vector3(0, .50, 0)
	dau.yaw = yw
	dau.pitch = -(cui * .60 + .48)               # luc nao cung cui nhin xuong tay
	var vaiP := hip + R * Vector3(.20, .43, 0)
	var vaiT := hip + R * Vector3(-.20, .43, 0)
	# tay trai: gio long ban tay truoc nguc cho tay phai cua dao vao, roi ve vong bua
	var nguc := hip + Fv * .30 + up * .30
	var tay_cat := nguc - Rv * .03
	var dichT: Vector3
	if t5 < 0:
		if c < 2.55:
			dichT = tay_cat
		else:
			var ve0: Vector3 = tam - Fv * K["C5_BUA_R"] + up * .05   # dat ngon tay vao mep vong
			dichT = lerp_m(tay_cat, ve0, (c - 2.55) / .65)
	else:
		var ve: Vector3 = ngon if ngon != null else tam
		var xong_ve := M + Fv * .42 - Rv * .30 + up * .035
		dichT = lerp_m(ve, xong_ve, (t5 - K["C5_VE_T1"] - .1) / .6)
	# tay phai: cam dao, cua vao long tay trai, buong dao, chong san
	var nghi := hip + Fv * .18 + Rv * .20 + up * .02
	var tren := tay_cat + up * .15 + Rv * .12 + Fv * .03
	var qua := tay_cat + up * .035 - Rv * .13
	var sau := tay_cat + Rv * .15 + up * .06
	var san_p := M + Fv * .40 + Rv * .40 + up * .035   # chong san, ben ngoai vong
	var dichP: Vector3
	if c < 1.0:
		dichP = lerp_m(nghi, tren, c / 1.0)
	elif c < 1.30:
		dichP = tren
	elif c < 1.50:
		dichP = lerp_m(tren, qua, (c - 1.30) / .20)
	elif c < 2.05:
		dichP = lerp_m(qua, sau, (c - 1.5) / .45)
	else:
		dichP = lerp_m(sau, san_p, (c - 2.7) / .7)
	# khuyu: dang ngoi thang thi chia xuong duoi, gap nguoi thi chia ra sau
	var cucP := lerp_m(vaiP + Rv * .30 - up * .45, vaiP + Rv * .35 - Fv * .25 + up * .15, kc)
	var cucT := lerp_m(vaiT - Rv * .30 - up * .45, vaiT - Rv * .35 - Fv * .25 + up * .15, kc)
	var L1: float = K["C5_TAY_L1"]
	var L2: float = K["C5_TAY_L2"]
	var rP := ik5(vaiP, dichP, L1, L2, cucP)
	var rT := ik5(vaiT, dichT, L1, L2, cucT)
	var kP: Vector3 = rP[0]
	var ngonP: Vector3 = rP[1]
	var kT: Vector3 = rT[0]
	var ngonT: Vector3 = rT[1]
	noi_khuc(N["h_me_tay"], vaiP, kP)
	noi_khuc(N["h_me_tay_d"], kP, ngonP)
	noi_khuc(N["h_me_tay2"], vaiT, kT)
	noi_khuc(N["h_me_tay2_d"], kT, ngonT)
	var uP := (ngonP - kP) / L2
	var uT := (ngonT - kT) / L2
	var tayP := kP + uP * .30                     # giua ban tay
	var tayT := kT + uT * .30
	# dao
	var hd: NutP = N["h_dao"]
	if c < 2.05:
		var d := -Rv * 1.0 - up * .25 + Fv * .30
		hd.pos = tayP
		hd.yaw = atan2(d.x, d.z)
		hd.pitch = -atan2(d.y, Vector2(d.x, d.z).length())
		dao_roi = null
	elif dao_roi == null:
		dao_roi = [tayP.x, tayP.y, tayP.z, 0.0]
	if dao_roi != null:
		var dr: Array = dao_roi
		if dr[1] > .02:
			dr[3] -= 9.8 * dt
			dr[1] = maxf(.02, dr[1] + dr[3] * dt)
		hd.pos = Vector3(dr[0], dr[1], dr[2])
		hd.pitch = 0.0 if dr[1] <= .02 else hd.pitch - dt * 6
	# giot mau tu long ban tay trai
	for i in h_giot.size():
		var nd: NutP = h_giot[i]
		var con := 1.45 < c - i * .09 and c - i * .09 < 2.9
		nd.visible = false
		if con:
			var tt := fposmod(c - 1.45 - i * .09, .62)
			var y := tayT.y - .03 - 4.9 * tt * tt
			if y > .02:
				nd.visible = true
				nd.pos = Vector3(tayT.x, y, tayT.z)
	if c > 1.6:
		N["h_vung"].visible = true
		if c < 2.7:
			N["h_vung"].pos = Vector3(tayT.x, 0, tayT.z)


func dien_hoi2(dt: float) -> void:
	# bo bang qua duong. Mui xe huc trung, bo bi hat bay ve phia truoc xe, lat nghieng
	# roi nam xuong; xe phanh gap dung lai sau lung bo
	chay_seq(dt)
	toi = maxf(.12, toi - dt * 1.1)
	var h2 := k2("C5_H2")
	var cz := h2.y
	var bx: float = h2.x + K["C5_BO_X"]
	var x_tong: float = bx + K["C5_XE_DAU"] + .24     # tam xe dung luc mui xe cham nguoi
	var c := ct
	var TT: float = K["C5_TONG_T"]
	var XV: float = K["C5_XE_V"]
	var PH: float = K["C5_PHANH"]
	var xe_x: float
	if c < TT:
		xe_x = x_tong + (TT - c) * XV
	else:
		var tau := minf(c - TT, 2 * PH / XV)
		var a := XV * XV / (2 * PH)
		xe_x = x_tong - (XV * tau - .5 * a * tau * tau)
	var xe: NutP = N["h_xe"]
	xe.pos.x = xe_x
	L["xe_light"]["it"] = 2.1 if c > K["C5_XE_T0"] else 0.0
	L["xe_light"]["pos"] = xe.pos + Vector3(-2.4, 1.0, 0)
	var p: Vector3
	var nghieng := 0.0
	var vg := 0.0
	if bo_bay == null:
		var k := clampf(c / TT, 0, 1)
		var z: float = cz + K["C5_BO_Z0"] + (K["C5_BO_ZT"] - K["C5_BO_Z0"]) * k
		p = Vector3(bx, 0, z)
		vg = sin(c * 6.5) * .55
	else:
		var tau: float = c - bo_bay
		var T_bay: float = 2 * K["C5_BAY_LEN"] / 9.8
		var x: float
		var y: float
		if tau < T_bay:                             # dang bay
			x = bx - K["C5_BAY_V"] * tau
			y = K["C5_BAY_LEN"] * tau - 4.9 * tau * tau
		else:                                       # cham dat, truot them roi nam im
			var u := minf(tau - T_bay, .45)
			x = bx - K["C5_BAY_V"] * T_bay - (2.4 * u - 2.7 * u * u)
			y = 0.0
		var z: float = cz + K["C5_BO_ZT"] - .25 * minf(tau, 1.0)
		nghieng = minf(PI / 2, tau / T_bay * (PI / 2 + .25))
		if tau > T_bay:
			nghieng = PI / 2
		p = Vector3(x, maxf(y, .12 * sin(nghieng)), z)
		if tau > T_bay + .1:
			N["h_mau"].visible = true
			N["h_mau"].pos = Vector3(x - 1.0, 0, z)
		red = maxf(0.0, red - dt * .35)
	var Rz := rot_z(nghieng)
	N["h_bo"].pos = p
	N["h_bo"].Rm = Rz
	N["h_bo_dau"].pos = p + Rz * Vector3(0, 1.47, 0)
	N["h_bo_dau"].Rm = Rz
	for pr in [[N["h_bo_chanL"], 1], [N["h_bo_chanR"], -1]]:
		var nd: NutP = pr[0]
		nd.pos = p + Rz * Vector3(pr[1] * .12, .80, 0)
		nd.Rm = Rz * rot_x(vg * pr[1])
	if c > 6.6:
		for k in ["h_bo", "h_bo_dau", "h_bo_chanL", "h_bo_chanR", "h_xe", "h_mau"]:
			N[k].visible = false
		L["xe_light"]["it"] = 0.0
		vao_hoi(3)


func dien_hoi3(dt: float) -> void:
	# me deo vang, cam tien, nga dau len vai mot nguoi dan ong khac
	chay_seq(dt)
	toi = maxf(.12, toi - dt * 1.1)
	var n := sin(total * 2.2) * .03
	N["h_la_dau"].yaw = -.14 + n          # nguoi kia hoi quay ve phia ba
	N["h_me2_dau"].Rm = rot_y(.10 + n * .5) * rot_z(-.50)
	if ct > 5.0:
		for k in ["h_me2", "h_me2_dau", "h_la", "h_la_dau", "h_me2_tien"]:
			N[k].visible = false
		het_hoi()


# ------------------------------------------------------------ vong doi
func update(dt: float) -> void:
	dt = minf(dt, 0.05)
	events = []
	total += dt
	t += dt
	talk = maxf(0.0, talk - dt)
	locked = giu or dlg != null or not (phase in K["C5_PHASE_DI"])
	if phase == "END":
		toi = minf(1.0, toi + dt * .5)
		if toi >= 1.0 and (co_phim("interact") or co_phim("shoot") or (dien_thoai and vua_cham)) \
				and not _het:
			_het = true
			Luu.xoa_luu()                   # het game: bo ban luu, ve menu (nhu ban Python)
			if OS.get_environment("SN18_C5") == "":
				Luu.ve_menu()
		return
	white = maxf(0.0, white - dt * .55)
	red = maxf(0.0, red - dt * .5)
	tim = maxf(0.0, tim - dt * .7)
	flash = maxf(0.0, flash - dt * 1.5)
	shake = maxf(0.0, shake - dt * .02)
	if sub != null and total > sub[2]:
		sub = null
	if zoom != null:
		zoom["t"] += dt
	if not giu and phase != "CHON":
		look(inp["look"])
	nhip_nhai()
	if dlg != null and (co_phim("interact") or co_phim("shoot")):
		advance_dialog()
	# --- tung canh
	var ph := phase
	match ph:
		"VAO":
			ct += dt
			if ct > K["C5_HIEN_SAU"]:
				bat_dau_hien()
		"HIEN":
			chay_seq(dt)
		"NOI":
			ct += dt
		"SANG":
			chay_seq(dt)
			toi = minf(1.0, ct / 1.2)
			shake = maxf(shake, .012)
			if phase == "SANG":
				nhin_ve(mat_p, dt, 5.0)
		"HOI1":
			dien_hoi1(dt)
		"HOI2":
			dien_hoi2(dt)
		"HOI3":
			dien_hoi3(dt)
		"CHON":
			ct += dt
			dien_chon()
		"DICH":
			chay_seq(dt)
			var k := minf(1.0, ct / 1.9)
			N["vong"].dat_em(vong_em * (.3 + 1.4 * k))
			N["vong"].yaw = ct * (1.0 + 3.0 * k)
			tim = maxf(tim, k * .55)
			shake = maxf(shake, .006 + .012 * k)
			if phase == "DICH":                   # cui xuong nhin vong duoi chan
				nhin_ve(Vector3(pos.x - sin(yaw) * .9, 0, pos.z - cos(yaw) * .9), dt, 3.5)
		"NGUC":
			ct += dt
			if ct > K["C5_NGUC_LAU"]:
				bat_dau_ngoi()
		"NGOI":
			dien_ngoi(dt)
		"BOP":
			dien_bop(dt)
		"CUI":
			ct += dt
			dien_cui(dt)
		"NGUOC", "BAY", "CONG":
			ct += dt
			dien_bay(dt)
			toi = maxf(0.0, toi - dt * .8)
	if zone in ["hu", "nguc"] and ph in ["VAO", "HIEN", "NOI", "CHON", "NGUC", "CUI"]:
		toi = maxf(0.0, toi - dt * .8)
	# --- di chuyen: hu khong cu di mai, khong co tuong nao
	if phase in K["C5_PHASE_DI"] and not giu:
		di5(dt)
	else:
		bob *= .85
		if zone in ["hu", "nguc"]:
			pos.y = maxf(0.0, pos.y - dt * 4.0)
			vel_y = 0.0
	dien_mat(dt)
	# bui: lat 3x3 o quanh nguoi choi, di bao xa cung con bui
	var O: float = K["C5_BUI_O"]
	var bx := floorf(pos.x / O) * O
	var bz := floorf(pos.z / O) * O
	for i in bui.size():
		bui[i].pos = Vector3(bx + (i % 3 - 1) * O, 0, bz + (int(i / 3.0) - 1) * O)
	if zone == "nguc":                       # duoc chay leo let
		W["nguc_lua"]["it"] = 1.35 + .22 * sin(total * 9.1) + .12 * sin(total * 23.0)
	if note != "" and total > note_t:
		note = ""


func blocked5(x: float, z: float, y: float) -> bool:
	for b in W["boxes"]:
		if overlap(b, x, z, K["C4_BODY_R"]) and y < b[4] - K["C4_STEP"]:
			return true
	return false


func ground5(x: float, z: float, y: float) -> float:
	var gr := 0.0
	for b in W["boxes"]:
		if b[4] > gr and b[4] <= y + K["C4_STEP"] + .001 and overlap(b, x, z, K["C4_FOOT_R"]):
			gr = b[4]
	return gr


func di5(dt: float) -> void:
	var mv: Vector2 = inp["move"]
	crouch = co_phim("crouch")
	var run := co_phim("sprint") and not crouch and mv.y > 0
	var spd: float = K["C5_SPD_CROUCH"] if crouch else (K["C5_SPD_RUN"] if run else K["C5_SPD_WALK"])
	var moving := mv != Vector2.ZERO
	if moving:
		mv = mv.normalized()
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		var rx := cos(yaw)
		var rz := -sin(yaw)
		var vx := (fx * mv.y + rx * mv.x) * spd * dt
		var vz := (fz * mv.y + rz * mv.x) * spd * dt
		if not blocked5(pos.x + vx, pos.z, pos.y):
			pos.x += vx
		if not blocked5(pos.x, pos.z + vz, pos.y):
			pos.z += vz
		bob = minf(1.0, bob + dt * 5)
		step_t += dt * (1.9 if run else (.55 if crouch else 1.0))
	else:
		bob *= .90
	var tgt: float = K["C5_EYE_CROUCH"] if crouch else K["C5_EYE_STAND"]
	eye_h += (tgt - eye_h) * minf(1.0, dt * 12)
	if co_phim("jump"):
		jump_buf = K["C5_JUMP_BUF"]
	jump_buf = maxf(0.0, jump_buf - dt)
	coyote = maxf(0.0, coyote - dt)
	if jump_buf > 0 and coyote > 0:
		vel_y = K["C5_JUMP_V"]
		on_ground = false
		coyote = 0.0
		jump_buf = 0.0
		play("jump", .5)
	vel_y -= K["C5_GRAV"] * dt
	pos.y += vel_y * dt
	var gr := ground5(pos.x, pos.z, pos.y)
	if pos.y <= gr + .001 and vel_y <= 0:
		pos.y = gr
		vel_y = 0.0
		on_ground = true
		coyote = K["C5_COYOTE"]
	else:
		on_ground = false
	step_cd -= dt
	if moving and on_ground and step_cd <= 0 and not crouch:
		step_cd = .33 if run else .55
		play("step", .8 if run else .5)


# ------------------------------------------------------------ ve
func eye_pos() -> Vector3:
	var e := pos
	e.y += eye_h + nhac - eye_h_giat
	if on_ground and phase in K["C5_PHASE_DI"]:
		e.y += sin(step_t * 9.0) * .022 * bob
	return e


func lights_ds(e: Vector3) -> Array:
	var near := []
	for tl in W["lamps"]:
		if tl[0]["zone"] == zone:
			near.append(tl[0])
	near.sort_custom(func(a, b): return Vector2(a["pos"].x - pos.x, a["pos"].z - pos.z).length_squared() \
			< Vector2(b["pos"].x - pos.x, b["pos"].z - pos.z).length_squared())
	var out := []
	for l in near.slice(0, 4):
		if l["it"] > 0:
			out.append(l)
	if mat.visible and zone == "hu":
		var n := e - mat_p
		n /= maxf(1e-4, n.length())
		var ml: Dictionary = L["mat_light"]
		ml["pos"] = mat_p + n * (K["C5_MAT_R"] + 1.0)
		ml["it"] = (1.5 + .25 * sin(total * 2.3)) * mat_mo
		out.append(ml)
	for k in ["bua_light", "xe_light", "cong_trang"]:
		if L[k]["it"] > .01:
			out.append(L[k])
	return out.slice(0, 8)


func dat_bop(e: Vector3, y: float, p: float) -> void:
	# da siet co: hai tay minh tum lay co tay / canh tay no, giat ra
	var bop: bool = phase == "BOP" and N["tay"].visible and tay_k > .97
	for nd in nam + ong:
		nd.visible = bop
	if not bop:
		return
	var Rc := rot_y(y) * rot_x(p)
	var siet := .006 * sin(total * 23.0)
	for i in 2:
		var s_ := -1 if i == 0 else 1
		var giat := .025 * maxf(0.0, sin(total * 6.0 + i * 1.9))    # giat ra tung cu
		var P := tay_dau - tay_u * (.10 + .14 * i - giat) + Vector3(0, .03 + siet, 0)
		nam[i].pos = P
		nam[i].Rm = Rc
		var A := e + Rc * Vector3(s_ * .24, -.32, -.12)                # tu goc duoi man hinh
		var v := P - A
		var Ld := maxf(.05, v.length())
		var ty := atan2(v.x, v.z)
		var tp := -atan2(v.y, Vector2(v.x, v.z).length())
		ong[i].pos = A
		ong[i].Rm = rot_y(ty) * rot_x(tp) * Basis.from_scale(Vector3(1, 1, Ld * .92))


func frame() -> void:
	c5.zone_hien = zone
	var e := eye_pos()
	var y := yaw
	var p := pitch
	if shake > 0:
		y += sin(total * 51) * shake
		p += sin(total * 43) * shake
	dat_bop(e, y, p)
	var amb: Array = K["C5_AMB_KHU"].get(zone, K["C5_HOI_AMB"])
	var fog: Array = K["C5_FOG_KHU"].get(zone, K["C5_FOG_HOI"])
	var k := flash * 46
	if k > 0:
		amb = [amb[0] + k, amb[1] + k, amb[2] + k * 1.2]
	env.background_color = Color8(int(fog[1][0]), int(fog[1][1]), int(fog[1][2]))
	cam.position = e
	cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)
	_dat_den(lights_ds(e), e, amb, fog, 1.8)
	mo_kieu = "bop"
	mo_v = mo
	khu.ap_het()


# ------------------------------------------------------------ giao dien
func hud_items() -> Array:
	var out := []
	if toi > .005:
		out.append(["phu", [0, 0, 0, toi * (1.0 if toi >= 1.0 else .94)]])
	if red > .001:
		out.append(["phu", [120, 10, 10, red * .6]])
	if mo > .01:
		out.append(["vien_den", .15 + .45 * mo])
	if tim > .001:
		out.append(["phu", [110, 40, 170, tim * .75]])
	if white > .001:
		out.append(["phu", [255, 255, 255, white]])
	if phase != "CHON":
		var entry = null
		if dlg != null:
			entry = [dlg["lines"][dlg["i"]][0], dlg["lines"][dlg["i"]][1], true]
		elif sub != null and total >= sub[3]:
			entry = [sub[0], sub[1], false]
		if entry != null:
			out.append(["sub", entry])
	else:
		out.append(["sub", ["Chúa Quỷ", K["C5_CAU_HOI"], false]])
	if note != "":
		out.append(["note", note])
	return out


func ve_hud(h, Wd: float, Hd: float) -> void:
	var sc := Hd / 720.0
	var sz_nho := int(maxf(13, Hd / 42))
	var sz_sub := int(maxf(16, Hd / 30))
	if phase.begins_with("HOI"):                    # dong chu nho goc man hinh
		var a := minf(1.0, ct / 1.2) * maxf(0.0, 1.0 - toi)
		if a > .01:
			h._chu("Quá khứ", Vector2(Wd * .035, Hd * .045 + sz_nho), sz_nho,
					Color8(200, 190, 176, int(200 * a)), false)
	if phase == "CHON":
		var bw := Wd * .21
		var bh := Hd * .085
		var y := Hd * .56
		var chon_ds: Array = K["C5_CHON"]
		for i in 2:
			var cx := Wd * (.36 if i == 0 else .64)
			var x0 := cx - bw / 2
			var chon := i == chon_i
			h.draw_rect(Rect2(x0, y, bw, bh), Color8(60, 8, 10, 200) if chon else Color8(14, 10, 12, 170))
			h.draw_rect(Rect2(x0, y, bw, bh), Color8(236, 70, 48) if chon else Color8(96, 70, 70), false,
					maxf(1, (3 if chon else 1) * sc))
			h._chu(chon_ds[i], Vector2(cx, y + bh / 2 + sz_sub * .35), sz_sub,
					Color8(255, 236, 226) if chon else Color8(170, 150, 150))
		var goi := "Chạm vào một ô để trả lời" if dien_thoai else "A / D để chọn  ·  E hoặc bấm chuột để trả lời"
		h._chu(goi, Vector2(Wd / 2, y + bh + 16 * sc + sz_nho * .35), sz_nho, Color8(130, 124, 120))
	if phase == "NGOI" and ct > K["C5_NGUC_CHU_T"]:
		var a := minf(1.0, (ct - K["C5_NGUC_CHU_T"]) / 1.4)
		var sz_msg := int(maxf(26, Hd / 15))
		h._chu(K["C5_NGUC_CHU"], Vector2(Wd / 2, Hd * .44 + sz_msg * .35), sz_msg,
				Color8(226, 214, 206, int(255 * a)))
	if phase == "END" and toi > .55:
		var sz_big := int(maxf(30, Hd / 12))
		h._chu_mau(Wd, Hd, K["C5_CON_TIEP"], "", 0, .34, sz_big)
		var a := minf(1.0, (toi - .55) / .45)
		h._chu(K["C5_HET_CHU"], Vector2(Wd / 2, Hd * .54 + sz_sub * .35), sz_sub,
				Color8(214, 204, 196, int(255 * a)))
		h._chu(K["C5_THEO_DOI"], Vector2(Wd / 2, Hd * .63 + sz_nho * .35), sz_nho,
				Color8(150, 146, 140, int(255 * a)))
		if toi >= 1.0:
			h._chu("Chạm để ra menu" if dien_thoai else "[E] để ra menu",
					Vector2(Wd / 2, Hd * .78 + sz_nho * .35), sz_nho, Color8(110, 108, 104))


# ------------------------------------------------------------ thu tu dong
var _tt := 0.0
var _tb := 0
var _tb_cu := ""
var _chup := {}


func thu_tu_dong() -> void:
	var S := OS.get_environment("SN18_C5")
	if S == "":
		return
	var dt := get_process_delta_time()
	_tt += dt
	var chup := func(ten: String) -> void:
		if _chup.has(ten):
			return
		_chup[ten] = true
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[c5] chup ", ten, " mo=", snappedf(mo_v, .01), " phase=", phase, " ct=", snappedf(ct, .01), " fps=",
				Engine.get_frames_per_second(), " pos=", pos)
	if dlg != null and fmod(_tt, 0.7) < dt:
		bam_phim("interact")
	if phase != _tb_cu:
		_tb_cu = phase
		print("[c5] phase ", phase, " t=", snappedf(total, .01))
	var nguc := OS.get_environment("SN18_C5_NGUC") != ""
	match phase:
		"VAO":
			if total > 1.0:
				chup.call("01_vao")
		"HIEN":
			if ct > 2.2:
				chup.call("02_mat")
		"NOI":
			if zone == "hu" and cuoi > .8:
				chup.call("03_cuoi")
		"HOI1":
			if ct > 1.6:
				chup.call("04_cat_tay")
			if ct > 7.0:
				chup.call("05_ve_bua")
			if ct > 12.0:
				chup.call("06_bua_sang")
		"HOI2":
			if ct > 2.4:
				chup.call("07_xe_toi")
			if ct > 4.2:
				chup.call("08_tong")
		"HOI3":
			if ct > 2.5:
				chup.call("09_me_vai")
		"CUI":
			if ct > 3.0:
				chup.call("10_cui")
		"CHON":
			if ct > 1.0:
				chup.call("11_chon")
			if ct > 1.5 and ct < 1.6:
				if nguc:
					go["move"] = Vector2(1, 0)
			else:
				go["move"] = Vector2.ZERO
			if ct > 2.0 and fmod(_tt, .5) < dt:
				bam_phim("interact")
		"DICH":
			if ct > 1.5:
				chup.call("12_dich")
		"NGUC":
			if ct > 2.0:
				chup.call("13_nguc")
		"NGOI":
			if ct > 6.0:
				chup.call("14_ngoi")
			if chet_han:
				print("[c5] XONG nguc (choi lai)")
				get_tree().quit()
		"BOP":
			if tay_k > .5 and bop_t == null:
				chup.call("15_tay_toi")
			if bop_t != null and bop_t > 2.0:
				chup.call("16_bop")
			if bop_t != null and bop_t > 5.5:
				chup.call("17_mo")
		"BAY":
			if ct > 2.5:
				chup.call("18_bay")
		"CONG":
			if ct > 2.4:
				chup.call("19_cong_mo")
		"END":
			if toi > .9:
				chup.call("20_het")
				if dien_thoai:                  # cham man hinh that (nhanh: xuong + len cung khung)
					for nhan in [true, false]:
						var ev := InputEventScreenTouch.new()
						ev.position = Vector2(300, 300)
						ev.pressed = nhan
						Input.parse_input_event(ev)
				else:
					bam_phim("interact")
			if _het:
				print("[c5] XONG het game")
				get_tree().quit()


# che do 2 nguoi: canh phim, khong ve nhan vat ban
func hien_ban() -> bool:
	return false
