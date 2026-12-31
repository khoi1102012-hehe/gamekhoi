class_name Ghep4
extends RefCounted
# VAT TE (cua 4): xac nguoi khau voi dau de, ba giai doan. Chep tu class C4Ghep
# cua sinhnhat18.py. Quay MAT ve +z (yaw = atan2(dx, dz)).

const VAI := [Vector3(-.42, -.05, 1.15), Vector3(.42, -.05, 1.15), Vector3(-.44, -.05, .32),
		Vector3(.44, -.05, .32)]
const HONG := [Vector3(-.22, -.12, -.05), Vector3(.22, -.12, -.05)]


class Chuoi:
	var nodes: Array = []

	func an() -> void:
		for nd in nodes:
			nd.visible = false

	func dat(pts: Array, hien := true) -> void:
		for i in nodes.size():
			var a: Vector3 = pts[i]
			var b: Vector3 = pts[i + 1]
			var nd: NutP = nodes[i]
			nd.visible = hien
			nd.pos = a
			nd.Rm = Ghep4.rm(b - a)


var K: Dictionary
var than: NutP
var dau: NutP
var ham: NutP
var cut: NutP
var bong: NutP
var tay: Array = []
var chan: Array = []
var xuc: Array = []
var xchan: Array = []
var gan: Chuoi
var nodes: Array = []
var pos := Vector3.ZERO
var yaw := 0.0
var hp := 2000.0
var gd := 1
var state := "an"
var t := 0.0
var cd := 1.4
var walk := 0.0
var y := 0.0
var ngua := 0.0
var lun := 0.0
var mom := 0.0
var tay_cao := 0.0
var dich = null                 # Vector2
var huong_dam: Array = []
var xa_dam := 0.0
var quat_k := 0.0
var vang: Array = []            # [nd, p1]
var tan := 0.0
var bay: Array = []
var _j := Vector3.ZERO
var _t0 := 0.0
var rung := 0.0
var cao_ep = null
var keo := 0.0
var tay_dau := 0.0
var keo_chi = null              # [loai, i, k]
var moc := 1.0
var moc_xuc := 1.0
var so_giat := 0
var om = null                   # [diem, k_vuon, k_siet]
var _keo_pt = null
var _co = null
var _sinh := 0                  # dem so lan bay_ra (thay random.Random)
var _B := Basis.IDENTITY
var _G := Vector3.ZERO
var _kt := 1.0
# --- nang cap (Khoi: quai cung nhac, it chieu, xau) ---
const TO := 1.25                # to hon 25%
var mat_de: Array = []          # 2 mat do tren dau de
var mat_co: Array = []          # chum mat moc o vet cut co (giai doan 2, 3)
var gai: Array = []             # gai xuong tren lung
var cuc: Array = []             # cuc mau phun: {nd, vung, p0, p1, k, bay}
var song_nd: NutP = null        # song chan dong khi dam dat
var song_r := -1.0
var song_trung := false
var py_ng := 0.0                # do cao nguoi choi (de nhay qua song)
var lao_dir := Vector2.ZERO
var lao_trung := false
var _giat := 0.0
var _giat_t := 1.0
var _lac := 0.0
var _vong := 1.0
var _vong_t := 2.0
var _cu := ""
var _chop := 0.0
# --- kieu sat thu (Khoi: nhanh, co dong, tron khoi man hinh, kho chiu; dam be lai)
var mang_k := 1.0                # che do 2 nguoi: nhanh hon
var nhin_ng := Vector2(0, -1)   # huong nguoi choi dang nhin (cua4 dat moi khung)
var toi := 0.0                  # 0..1 bong toi phu kin san (cua4 doc de lam toi canh)
var toi_t := 0.0
var luot_dir := Vector2.ZERO
var _sau_luot := "ngam"
var _ne := false
var _ne_cd := 0.0
var _cao_n := 0
var _tron_n := 0
var _diem_tron := Vector2.ZERO
# (lam lai tran 12/2026, theo cac bai thiet ke boss): danh theo BAI co dinh, bao truoc du lau,
# nghi tho sau moi chieu, giai doan sau them co che moi chu khong chi tang chi so.
const BAI := [
	["vo_bao", "lao_bao", "gan", "lao_bao"],
	["dam_bao", "phun_bao", "vo_bao", "tron", "lao_bao", "gan"],
	["dap_bao", "lao_bao", "dam_bao", "phun_bao", "gao_toi", "vo_bao", "gan"],
]
const NGHI := [1.7, 1.5, 1.35]        # dung tho sau moi chieu (luc an toan de ban)
const NHANH_GD := [1.0, 1.08, 1.15]   # gan nhu khong tang toc theo giai doan
const BAO := {"vo": [.85, .78, .7], "lao": [.85, .78, .7], "phun": [.8, .72, .65], "dam": [.85, .78, .7],
		"cao": [.55, .5, .45], "tap": [.75, .7, .65]}
var _bai_i := 0
var ngua_lau := 1.2               # lat ngua bao lau (vo xong ngan, dam vao cot/rao dai)
var cot_ds: Array = []            # (cua4 dat moi khung) vi tri cac cot da con dung
var san_r := 38.0                 # (cua4 dat) ban kinh di duoc; giai doan 3 vong lua co lai
var dam_cot := false              # cua4 doc: vua lao dam vao cot
var choang_lau := 0.0           # (cot da) bi choang bao lau
var choang_yeu := false         # choang kieu phoi diem yeu (an dan x3)
var pha_dich = null             # (cot da thu 4) Vector2: cot no lao toi pha
var pha_xong := false           # cua4 doc: vua pha nat cot


func _init(N: Dictionary, k: Dictionary, at: Vector2, kh = null) -> void:
	K = k
	K["C4G_DON"].merge({"lao": 12, "phun": 8, "song": 10, "tap": 10})
	than = N["pet.than"]
	dau = N["pet.dau"]
	ham = N["pet.ham"]
	cut = N["pet.cut"]
	bong = N["pet.bong"]
	for i in 4:
		tay.append([N["pet.tay.%d.0" % i], N["pet.tay.%d.1" % i], N["pet.tay.%d.2" % i]])
	for i in 2:
		chan.append([N["pet.chan.%d.0" % i], N["pet.chan.%d.1" % i]])
	for i in 4:
		xuc.append(_chuoi(N, "pet.xuc.%d" % i, 7))
	for i in 6:
		xchan.append(_chuoi(N, "pet.xchan.%d" % i, 5))
	gan = _chuoi(N, "pet.gan", 4)
	nodes = [than, dau, ham, cut, bong] + gan.nodes
	for tt in tay:
		nodes += tt
	for c in chan:
		nodes += c
	for x in xuc + xchan:
		nodes += x.nodes
	if kh != null:
		var vat: Material = kh.vats[0]
		VatTeHinh.ap_dung(self, vat)            # hinh moi: xac khau va + dau de tro so (vat_te_hinh.gd)
		var mm := VatTeHinh.mat_mesh(vat)
		for i in 7:
			mat_co.append(Quai4Them.them(kh, "pet4.mat_co.%d" % i, mm))
		var mc := Quai4Them.mesh_cuc(vat)
		var mv := Quai4Them.mesh_vong(vat, .16, .02, Color(1.0, .16, .06), 2.2)
		for i in 3:
			cuc.append({"nd": Quai4Them.them(kh, "pet4.cuc.%d" % i, mc),
					"vung": Quai4Them.them(kh, "pet4.vung.%d" % i, mv), "k": -1.0})
		song_nd = Quai4Them.them(kh, "pet4.song", Quai4Them.mesh_vong(vat, .10, .45, Color(1.0, .35, .10), 2.8))
		nodes += mat_de + mat_co + gai
	pos = Vector3(at.x, 0, at.y)
	hp = K["C4G_HP"]
	hide()


func _chuoi(N: Dictionary, ten: String, n: int) -> Chuoi:
	var c := Chuoi.new()
	for i in n:
		c.nodes.append(N["%s.nodes.%d" % [ten, i]])
	return c


# -------------------------------------------------------------- tien ich
static func rm(f: Vector3) -> Basis:
	# ma tran dat khuc dai 1 (truc +z) thanh vec to f
	var Ld := maxf(1e-4, f.length())
	var z := f / Ld
	var up := Vector3.UP if absf(z.y) < .95 else Vector3.RIGHT
	var x := up.cross(z)
	x = x / maxf(1e-6, x.length())
	var yv := z.cross(x)
	return Basis(x, yv, z * Ld)


static func ik(S: Vector3, H: Vector3, a: float, b: float, pole: Vector3) -> Array:
	var d := H - S
	var Ld := d.length()
	var L2 := minf(maxf(Ld, 1e-3), a + b - 1e-3)
	var u := d / maxf(Ld, 1e-4)
	var tt := (a * a - b * b + L2 * L2) / (2 * L2)
	var h := sqrt(maxf(0.0, a * a - tt * tt))
	var p := pole - u * pole.dot(u)
	p = p / maxf(1e-5, p.length())
	return [S + u * tt + p * h, S + u * L2]


static func cong(S: Vector3, T: Vector3, n: int, tt: float, cuon := .5, song := .35, pha := 0.0) -> Array:
	var D := T - S
	var Ld := maxf(1e-3, D.length())
	var d := D / Ld
	var up := Vector3.UP
	var u := d.cross(up)
	var nu := u.length()
	u = u / nu if nu > 1e-3 else Vector3.RIGHT
	var v := u.cross(d)
	var out := []
	for i in n + 1:
		var s := float(i) / n
		var env := sin(PI * s)
		var w := sin(s * 7.0 - tt * 6.0 + pha) * song * env
		var w2 := cos(s * 5.0 - tt * 4.3 + pha) * song * .7 * env
		out.append(S + D * s + u * w + v * w2 + up * (env * cuon))
	return out


static func ry(a: float) -> Basis:
	return Basis(Vector3.UP, a)


static func rx(a: float) -> Basis:
	return Basis(Vector3.RIGHT, a)


func dang_yeu() -> bool:  # (ngua = lat ngua phoi bung, ket = xuc tu ket, ca khi lao dam vao rao)
	return state in ["ngua", "ket"] or (state == "choang" and choang_yeu)


# cot da: bi choang dung im (yeu = phoi diem yeu, an dan x3)
func choang(lau: float, yeu := false) -> void:
	choang_lau = lau
	choang_yeu = yeu
	huong_dam = []
	_lac = 0.0
	y = 0.0
	doi("choang")


# cot da thu 4: lao toi pha nat cot
func lao_pha(p: Vector2) -> void:
	pha_dich = p
	pha_xong = false
	huong_dam = []
	y = 0.0
	doi("pha_cot")


func dist(p: Vector2) -> float:
	return Vector2(p.x - pos.x, p.y - pos.z).length()


func truoc_mat() -> Vector2:
	return Vector2(sin(yaw), cos(yaw))


func quay_ve(p: Vector2, dt: float, toc := 3.0) -> void:
	var want := atan2(p.x - pos.x, p.y - pos.z)
	var d := fposmod(want - yaw + PI, TAU) - PI
	yaw += d * minf(1.0, dt * toc)


func cao_than() -> float:
	return [.85, .95, 1.55][gd - 1] * TO


func B() -> Basis:
	return ry(yaw + _giat) * rx(-ngua) * Basis(Vector3.BACK, _lac)


func goc() -> Vector3:
	var h: float = cao_ep if cao_ep != null else cao_than()
	var tho := .045 * sin(t * 2.3 + walk * .2) if state in ["ngam", "cho"] else 0.0
	return Vector3(pos.x, h + y - lun * .35 + tho, pos.z) + _j


func diem(o: Vector3) -> Vector3:
	return goc() + B() * (o * TO)


func tam() -> Vector3:
	return diem(Vector3(0, 0, .75))


func mieng() -> Vector3:
	return diem(Vector3(0, .30, 1.95)) if gd == 1 else diem(Vector3(0, .2, 1.55))


func banh(sat: float) -> bool:
	if state in ["chet", "bien", "an", "cho"]:
		return false
	hp -= sat * (K["C4G_YEU"] if dang_yeu() else 1.0)
	if state in ["ngam", "rinh"] and _ne_cd <= 0 and randf() < [.10, .14, .18][gd - 1]:
		_ne = true      # trung dan -> luot ne sang ngang
	if hp <= 0:
		hp = 0.0
		doi("chet")
		return true
	var HP: float = K["C4G_HP"]
	var k := hp / HP
	if (gd == 1 and k <= K["C4G_P2"]) or (gd == 2 and k <= K["C4G_P3"]):
		hp = HP * (K["C4G_P2"] if gd == 1 else K["C4G_P3"])
		doi("bien")
		y = 0.0
		lun = 0.0
		tay_cao = 0.0
		quat_k = 0.0
		xa_dam = 0.0
		huong_dam = []
		if gd == 1:
			moc_xuc = 0.0
		else:
			moc = 0.0
	return false


func doi(st: String) -> void:
	state = st
	t = 0.0


func hide() -> void:
	for nd in nodes:
		nd.visible = false
	for v in vang:
		v[0].visible = false
	an_dan()


func an_dan() -> void:
	for c in cuc:
		c["k"] = -1.0
		c["nd"].visible = false
		c["vung"].visible = false
	song_r = -1.0
	if song_nd != null:
		song_nd.visible = false


# -------------------------------------------------------------- nao
# ---- 2 nguoi: may chu gui trang thai, may khach chep lai roi ve (khong tu tinh)
const _KHONG_CHEP := ["K", "nodes", "mang_k"]


func chup_mang() -> Dictionary:
	var d := {}
	for pr in get_property_list():
		if pr["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE == 0 or pr["name"] in _KHONG_CHEP:
			continue
		var v = get(pr["name"])
		match typeof(v):
			TYPE_NIL, TYPE_FLOAT, TYPE_INT, TYPE_BOOL, TYPE_STRING, TYPE_VECTOR2, TYPE_VECTOR3, TYPE_BASIS:
				d[pr["name"]] = v
	d["huong_dam"] = huong_dam
	var cs := []
	for c in cuc:
		cs.append([c.get("p0", Vector3.ZERO), c.get("p1", Vector3.ZERO), c.get("k", -1.0), c.get("bay", 1.0)])
	d["_cuc"] = cs
	return d


func dat_mang(d: Dictionary) -> void:
	for k in d:
		if k == "_cuc":
			for i in mini(cuc.size(), d[k].size()):
				var c: Dictionary = cuc[i]
				var a: Array = d[k][i]
				c["p0"] = a[0]
				c["p1"] = a[1]
				c["k"] = a[2]
				c["bay"] = a[3]
		else:
			set(k, d[k])
	sync()


func update(dt: float, px: float, pz: float, ev: Array):
	_t0 = t
	t += dt
	_j = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * rung
	bay_tick(dt)
	var p := Vector2(px, pz)
	var d := dist(p)
	var s := state
	var trung = null
	var g := gd - 1
	var nhanh: float = NHANH_GD[g] * mang_k
	var CD: Array = K["C4G_CD"]
	_ne_cd = maxf(0.0, _ne_cd - dt)
	toi_t = maxf(0.0, toi_t - dt) if s in ["tho", "choang", "pha_cot", "ngam", "luot", "tron", "rinh", "tap_bao", "tap", "lui", "cao_bao", "cao", "vo_bao", "vo", "ngua"] else 0.0
	toi = minf(1.0, toi + dt * 1.6) if toi_t > 0 else maxf(0.0, toi - dt * (.8 if s != "cho" else 3.0))
	if s in ["an", "chet", "bien"]:
		an_dan()
	else:
		var tr2 = dan_tick(dt, p)
		if tr2 != null:
			trung = tr2
	# giat cuc kieu xac song (khong cung nhac)
	_giat_t -= dt
	if _giat_t <= 0 and s in ["ngam", "cho"]:
		_giat_t = randf_range(.45, 1.6)
		_giat = randf_range(-.38, .38)
		if randf() < .3:
			ev.append(["ru", .35])
	_giat += (0.0 - _giat) * minf(1.0, dt * 5.0)
	_chop = maxf(0.0, _chop - dt)
	if randf() < dt * .5:
		_chop = .12
	if s in ["an", "chet", "cho"]:
		if s == "chet":
			ngua = maxf(0.0, ngua - dt * 2)
			lun = minf(1.0, lun + dt * 2)
		sync()
		return null
	if s == "bien":
		quay_ve(p, dt, 1.2)
		var xong := bien_dau(ev) if gd == 1 else bien_chan(ev)
		if xong:
			gd += 1
			_bai_i = 0
			ngua = 0.0
			rung = 0.0
			keo = 0.0
			tay_dau = 0.0
			cao_ep = null
			keo_chi = null
			moc = 1.0
			moc_xuc = 1.0
			cd = .8
			doi("ngam")
		sync()
		return null
	if s == "choang":
		lun = minf(.75, lun + dt * 3.0)
		ngua = minf(.25, ngua + dt)
		mom = .45 + .35 * absf(sin(t * 5.0))
		_lac = .05 * sin(t * 3.0)
		if t >= choang_lau:
			lun = 0.0
			ngua = 0.0
			_lac = 0.0
			cd = .7
			doi("ngam")
		sync()
		return trung
	if s == "pha_cot":
		var den: Vector2 = pha_dich - Vector2(pos.x, pos.z)
		quay_ve(pha_dich, dt, 9.0)
		lun = minf(.6, lun + dt * 3)
		mom = 1.0
		walk += dt * 16.0
		if qua(.02):
			ev.append(["roar", 1.0])
		if den.length() > 1.5 and t < 4.0:
			var v := 15.0 + 2.0 * g
			pos.x += den.normalized().x * v * dt
			pos.z += den.normalized().y * v * dt
			if Vector2(px - pos.x, pz - pos.z).length() < 1.6 * TO and not lao_trung:
				lao_trung = true
				trung = "lao"
		else:
			pha_xong = true
			lao_trung = false
			lun = 0.0
			choang(4.0, true)               # dam nat cot -> choang, phoi diem yeu
		sync()
		return trung
	if s == "vo_bao":
		quay_ve(p, dt, 4.0)
		lun = minf(1.0, lun + dt * 2.5)
		mom = minf(1.0, mom + dt * 2)
		if t >= BAO["vo"][g]:
			ev.append(["ru", .9])
			lun = 0.0
			doi("vo")
	elif s == "vo":
		var k := minf(1.0, t / .45)
		var kk := minf(1.0, dt / maxf(.04, .45 - t + 1e-3))
		pos.x += (dich.x - pos.x) * kk
		pos.z += (dich.y - pos.z) * kk
		y = sin(k * PI) * 2.6
		if k >= 1.0:
			y = 0.0
			if Vector2(px - dich.x, pz - dich.y).length() < K["C4G_VO_R"]:
				trung = "vo"
			ev.append(["dam", 1.0])
			ngua_lau = 1.2
			doi("ngua")
	elif s == "ngua":
		var het: float = ngua_lau
		ngua = minf(1.0, ngua + dt * 4) if t < het - .3 else maxf(0.0, ngua - dt * 4)
		mom = .6 + .4 * absf(sin(t * 9))
		if t >= het:
			ngua = 0.0
			doi("tho")
	elif s == "cao_bao":
		quay_ve(p, dt, 5.0)
		tay_cao = minf(1.0, tay_cao + dt * 3)
		var bao: float = BAO["cao"][g] if _cao_n == 0 else .3
		if _cao_n > 0:
			# lan toi sat nguoi giua cac don cao
			var f_ := Vector2(px - pos.x, pz - pos.z)
			if f_.length() > 2.0:
				f_ = f_.normalized()
				pos.x += f_.x * 9.0 * dt
				pos.z += f_.y * 9.0 * dt
				walk += dt * 14.0
		if t >= bao:
			if d < 3.4:
				trung = "cao"
			ev.append(["cao", 1.0])
			_cao_n += 1
			doi("cao")
	elif s == "cao":
		tay_cao = maxf(0.0, tay_cao - dt * 6)
		if t >= .2:
			if _cao_n < [2, 3, 3][g] and d < 5.0:
				tay_cao = 0.0
				doi("cao_bao")          # don lien hoan
			else:
				_cao_n = 0
				doi("lui")              # danh xong la rut, kieu sat thu
	elif s == "quat_bao":
		quay_ve(p, dt, 2.0)
		quat_k = minf(1.0, t / [.75, .62, .5][g])
		if quat_k >= 1.0:
			if d < K["C4G_QUAT_R"]:
				trung = "quat"
			ev.append(["cao", 1.0])
			ev.append(["ru", .6])
			doi("quat")
	elif s == "quat":
		if t >= .45:
			quat_k = 0.0
			doi("tho")
	elif s == "dam_bao":
		if t < .25:
			quay_ve(p, dt, 6.0)
			dat_dam(p)
		if t >= BAO["dam"][g]:
			ev.append(["trung", .7])
			doi("dam")
	elif s == "dam":
		xa_dam = minf(1.0, t / .18)
		if t >= .18:
			for hd in huong_dam:
				var vx: float = px - hd[0]
				var vz: float = pz - hd[1]
				var t_: float = vx * hd[2] + vz * hd[3]
				if 0 < t_ and t_ < K["C4G_DAM_DAI"] and absf(vx * hd[3] - vz * hd[2]) < K["C4G_DAM_RONG"] * .5 + .35:
					trung = "dam"
			ev.append(["dam", .8])
			doi("ket")
	elif s == "ket":
		if t >= [1.1, .9, .75][g]:
			doi("rut")
	elif s == "rut":
		xa_dam = maxf(0.0, 1.0 - t / .35)
		if t >= .35:
			xa_dam = 0.0
			huong_dam = []
			doi("tho")
	elif s == "lao_bao":
		# chum nguoi, cao dat, gao -> lao thang mot mach. 0.3 giay cuoi khoa huong (vet do khong doi nua)
		if t < BAO["lao"][g] - .3:
			quay_ve(p, dt, 7.0)
		lun = minf(1.0, lun + dt * 3)
		mom = minf(1.0, mom + dt * 3)
		_lac = .06 * sin(t * 40)
		walk += dt * 3.0
		var f := truoc_mat()
		huong_dam = [[pos.x, pos.z, f.x, f.y]]
		if qua(.05):
			ev.append(["roar", .8])
		if t >= BAO["lao"][g]:
			lao_dir = f
			lao_trung = false
			lun = 0.0
			ev.append(["ru", 1.0])
			doi("lao")
	elif s == "lao":
		var v := 19.0 + 2.0 * g
		pos.x += lao_dir.x * v * dt
		pos.z += lao_dir.y * v * dt
		walk += dt * 16.0
		_lac = .10 * sin(t * 30)
		var gan_ := Vector2(px - pos.x, pz - pos.z)
		if not lao_trung and gan_.length() < 1.6 * TO:
			lao_trung = true
			trung = "lao"
		var CX0: float = K["C4_SAN_CX"]
		var CZ0: float = K["C4_SAN_CZ"]
		var R0: float = san_r
		var ra := Vector2(pos.x - CX0, pos.z - CZ0)
		var trung_cot := false
		for c in cot_ds:
			if Vector2(pos.x, pos.z).distance_to(c) < 2.0 and lao_dir.dot((c - Vector2(pos.x, pos.z)).normalized()) > .2:
				trung_cot = true
		if trung_cot:
			dam_cot = true
		if t > .12 and (trung_cot or (ra.length() > R0 - .1 and lao_dir.dot(ra.normalized()) > .3)):
			# dam sam vao rao: choang, lat ngua -> co hoi ban vao bung
			ev.append(["dam", 1.0])
			ev.append(["crack", .9])
			ev.append(["trung", .8])
			huong_dam = []
			_lac = 0.0
			ngua_lau = 2.6                  # dam sam vao cot / rao: nam ngua lau, lo bung
			doi("ngua")
		elif t >= .7:
			huong_dam = []
			_lac = 0.0
			doi("tho")
	elif s == "phun_bao":
		quay_ve(p, dt, 5.0)
		ngua = minf(.45, ngua + dt * 2.0)
		mom = minf(1.0, mom + dt * 3)
		if qua(.05):
			ev.append(["growl", .9])
		if t >= BAO["phun"][g]:
			ban_cuc(p, 1 if gd < 3 else 3)
			ev.append(["toe", .8])
			ev.append(["ru", .7])
			doi("phun")
	elif s == "phun":
		ngua = maxf(0.0, ngua - dt * 2.5)
		mom = maxf(0.0, mom - dt * 2)
		if t >= .3:
			doi("tho")
	elif s == "dap_bao":
		# nhay vot len cao roi dam xuong -> song chan dong lan ra, phai nhay qua
		var k := minf(1.0, t / .75)
		y = sin(k * PI * .5) * 3.2
		var f := Vector2(px - pos.x, pz - pos.z)
		if f.length() > 3.0:
			f = f.normalized()
			pos.x += f.x * 2.5 * dt
			pos.z += f.y * 2.5 * dt
		mom = 1.0
		if qua(.05):
			ev.append(["jump", 1.0])
			ev.append(["roar", .7])
		if t >= .95:
			y = 0.0
			lun = 1.0
			song_r = .6
			song_trung = false
			ev.append(["dam", 1.0])
			ev.append(["rumble", 1.0])
			ev.append(["no", .55])
			doi("dap")
	elif s == "dap":
		lun = maxf(0.0, 1.0 - t / .5)
		if t >= .7:
			doi("tho")
	elif s == "luot":
		# luot ngang cuc nhanh (ne dan, doi cho)
		var v := 17.0 + 2.0 * g
		pos.x += luot_dir.x * v * dt
		pos.z += luot_dir.y * v * dt
		walk += dt * 22.0
		lun = .55
		if t >= .26:
			_lac = 0.0
			lun = 0.0
			doi(_sau_luot)
			_sau_luot = "ngam"
	elif s == "tron":
		# chay vong ra sau lung nguoi choi, ra khoi tam mat
		var sau := p - nhin_ng * 6.0
		var den := sau - Vector2(pos.x, pos.z)
		var v := 13.0 + 2.0 * g
		var tu_ng := Vector2(pos.x - px, pos.z - pz)
		var mv := den.normalized()
		if tu_ng.length() < 6.0:
			var day := (6.0 - tu_ng.length()) / 6.0
			mv = (mv + tu_ng.normalized() * (.6 + 2.0 * day)).normalized()   # vong rong, khong cat qua mat nguoi choi
		if den.length() > .6:
			pos.x += mv.x * v * dt
			pos.z += mv.y * v * dt
			yaw = lerp_angle(yaw, atan2(mv.x, mv.y), minf(1.0, dt * 12.0))
		walk += dt * 20.0
		_lac = .18 * sin(t * 18)
		var ngoai := nhin_ng.dot(tu_ng.normalized()) < -.15
		if (ngoai and den.length() < 1.8) or t >= 1.5:
			_lac = 0.0
			doi("rinh")
	elif s == "rinh":
		# rinh sau lung: bo cham, ram gu; nguoi choi quay lai thay -> luot di hoac vo luon
		quay_ve(p, dt, 8.0)
		lun = minf(.8, lun + dt * 3)
		var tu_ng := Vector2(pos.x - px, pos.z - pz)
		if d > 3.2:
			var f_ := -tu_ng.normalized()
			pos.x += f_.x * 2.2 * dt
			pos.z += f_.y * 2.2 * dt
			walk += dt * 4.0
		if qua(.05):
			ev.append(["growl", .55])
		var bi_thay := nhin_ng.dot(tu_ng.normalized()) > .55
		if bi_thay and t > .12:
			lun = 0.0
			if _tron_n < 2 and randf() < .55:
				_tron_n += 1
				doi("tron")             # bi phat hien -> bien mat lan nua
			else:
				doi("tap_bao")
		elif t >= 1.0:
			doi("tap_bao")
	elif s == "tap_bao":
		if t < BAO["tap"][g] - .25:
			quay_ve(p, dt, 12.0)
		lun = minf(1.0, lun + dt * 5)
		mom = minf(1.0, mom + dt * 5)
		if qua(.02):
			ev.append(["roar", .75])
		if t >= BAO["tap"][g]:
			lao_dir = Vector2(px - pos.x, pz - pos.z).normalized()
			lao_trung = false
			lun = 0.0
			doi("tap")
	elif s == "tap":
		var v := 20.0 + 2.0 * g
		pos.x += lao_dir.x * v * dt
		pos.z += lao_dir.y * v * dt
		y = sin(minf(1.0, t / .35) * PI) * .9
		walk += dt * 18.0
		if not lao_trung and Vector2(px - pos.x, pz - pos.z).length() < 1.5 * TO:
			lao_trung = true
			trung = "tap"
		if t >= .35:
			y = 0.0
			_tron_n = 0
			doi("lui")
	elif s == "lui":
		# danh xong rut ra xa that nhanh (hit and run)
		var f_ := Vector2(pos.x - px, pos.z - pz).normalized()
		var ngang := Vector2(f_.y, -f_.x) * _vong
		var mv := (f_ + ngang * .6).normalized()
		pos.x += mv.x * 14.0 * dt
		pos.z += mv.y * 14.0 * dt
		walk += dt * 20.0
		mom = maxf(0.0, mom - dt * 3)
		quay_ve(p, dt, 6.0)
		if t >= .45:
			doi("tho")
	elif s == "tho":
		# dung tho hong hoc sau moi chieu: luc an toan de ban
		quay_ve(p, dt, 2.0)
		lun = .35 + .25 * absf(sin(t * 4.0))
		mom = .5 + .5 * absf(sin(t * 4.0))
		if qua(.05):
			ev.append(["ru", .5])
		if t >= NGHI[g]:
			lun = 0.0
			cd = .55
			doi("ngam")
	elif s == "gao_toi":
		# gao goi bong toi phu kin san
		quay_ve(p, dt, 4.0)
		ngua = minf(.35, ngua + dt * 1.5)
		mom = 1.0
		rung = .03
		if qua(.02):
			ev.append(["roar", 1.0])
			ev.append(["rumble", .7])
		if t >= .9:
			ngua = 0.0
			rung = 0.0
			toi_t = [0.0, 6.0, 7.5][g]
			ev.append(["heart", .9])
			_tron_n = 0
			doi("tron")
	else:
		quay_ve(p, dt, 5.0)
		mom = maxf(0.0, mom - dt)
		cd -= dt
		if _ne:
			_ne = false
			_ne_cd = 1.4
			_bat_luot(p, 1.0 if randf() < .5 else -1.0)
			sync()
			return trung
		# di vong quanh nguoi choi, doi huong bat chot, buoc giat giat (khong lui thang mot duong)
		_vong_t -= dt
		if _vong_t <= 0:
			_vong_t = randf_range(1.0, 2.6)
			if randf() < .6:
				_vong = -_vong
		var f := truoc_mat()
		# luon di ve phia lam lech khoi tam mat nguoi choi
		var tu_ng := Vector2(pos.x - px, pos.z - pz)
		var cheo := nhin_ng.x * tu_ng.y - nhin_ng.y * tu_ng.x
		if _vong_t > 0 and randf() < dt * 1.5:
			_vong = -1.0 if cheo > 0 else 1.0
		var ngang := Vector2(f.y, -f.x) * _vong
		var muon := 4.0 if gd == 1 else 5.5
		var tien := 1.0 if d > muon + 1.0 else (-.6 if d < 2.4 else .15)
		var mv := f * tien + ngang * .8
		var v: float = 3.0 * NHANH_GD[g] * mang_k * (.65 + .35 * absf(sin(t * 3.1)))
		mv = mv.normalized()
		pos.x += mv.x * v * dt
		pos.z += mv.y * v * dt
		walk += dt * 5.5 * nhanh
		_lac += (_vong * .14 - _lac) * minf(1.0, dt * 3)
		if cd > .15 and randf() < dt * .9:
			_bat_luot(p, _vong)          # giat luot ngang bat chot
		elif cd <= 0:
			chon_don(d, p)
	var CX: float = K["C4_SAN_CX"]
	var CZ: float = K["C4_SAN_CZ"]
	var R: float = san_r
	var r := Vector2(pos.x - CX, pos.z - CZ).length()
	if r > R:
		pos.x = CX + (pos.x - CX) * R / r
		pos.z = CZ + (pos.z - CZ) * R / r
	sync()
	return trung


func dat_dam(p: Vector2) -> void:
	var ox := pos.x
	var oz := pos.z
	var a0 := atan2(p.x - ox, p.y - oz)
	var goc_: Array = [0.0] if gd == 2 else [-.38, 0.0, .38]
	huong_dam = []
	for gg in goc_:
		huong_dam.append([ox, oz, sin(a0 + gg), cos(a0 + gg)])


func chon_don(d: float, p: Vector2) -> void:
	dich = p
	_lac = 0.0
	var bai: Array = BAI[gd - 1]
	var chon: String = bai[_bai_i % bai.size()]
	_bai_i += 1
	if chon == "gan":
		chon = "cao_bao" if d < 4.5 else "vo_bao"
	if chon == "gao_toi" and (toi_t > 0 or toi > .05):
		chon = "tron"
	_cu = chon
	if chon == "cao_bao":
		tay_cao = 0.0
		_cao_n = 0
	if chon == "tron":
		_tron_n = 0
	doi(chon)


func _bat_luot(p: Vector2, ben: float, sau := "ngam") -> void:
	var f := Vector2(p.x - pos.x, p.y - pos.z).normalized()
	luot_dir = (Vector2(f.y, -f.x) * ben + f * randf_range(-.25, .35)).normalized()
	_lac = .25 * ben
	_sau_luot = sau
	doi("luot")


func ban_cuc(p: Vector2, n: int) -> void:
	var f := Vector2(p.x - pos.x, p.y - pos.z).normalized()
	var ngang := Vector2(f.y, -f.x)
	var m := mieng()
	for i in n:
		var c: Dictionary = cuc[i] if i < cuc.size() else {}
		if c.is_empty():
			continue
		var lech := 0.0 if n == 1 else (i - 1) * 2.4
		var dx := p + ngang * lech + Vector2(randf_range(-.4, .4), randf_range(-.4, .4))
		c["p0"] = m
		c["p1"] = Vector3(dx.x, 0.05, dx.y)
		c["k"] = 0.0
		c["bay"] = .95 + .12 * i


func dan_tick(dt: float, p: Vector2):
	var trung = null
	for c in cuc:
		var nd: NutP = c["nd"]
		var vg: NutP = c["vung"]
		var k: float = c["k"]
		if k < 0:
			nd.visible = false
			vg.visible = false
			continue
		k += dt / c["bay"]
		c["k"] = k
		var p1: Vector3 = c["p1"]
		if k < 1.0:
			var p0: Vector3 = c["p0"]
			nd.visible = true
			nd.pos = p0 + (p1 - p0) * k + Vector3(0, sin(k * PI) * 3.4, 0)
			nd.Rm = ry(k * 9.0) * rx(k * 7.0) * (1.0 + .25 * sin(k * 30))
			vg.visible = true
			vg.pos = p1
			vg.Rm = Basis.from_scale(Vector3.ONE * (1.4 * (.6 + .4 * k)))
			vg.dat_em(1.2 + 2.0 * absf(sin(k * 14)))
		else:
			nd.visible = false
			if k - dt / c["bay"] < 1.0:
				if Vector2(p.x - p1.x, p.y - p1.z).length() < 1.45:
					trung = "phun"
			# vet mau toe ra roi tat
			var kk := (k - 1.0) * 2.5
			vg.pos = p1
			vg.Rm = Basis.from_scale(Vector3(1.4 + kk * .8, 1.0, 1.4 + kk * .8))
			vg.dat_em(2.4 * (1.0 - kk))
			if kk >= 1.0:
				c["k"] = -1.0
				vg.visible = false
	if song_nd != null:
		if song_r >= 0:
			song_r += dt * 8.5
			song_nd.visible = true
			song_nd.pos = Vector3(pos.x, 0.0, pos.z)
			var a := 1.0 - song_r / 12.0
			song_nd.Rm = Basis.from_scale(Vector3(song_r, .3 + .7 * a, song_r))
			song_nd.dat_em(3.0 * a)
			var dd := Vector2(p.x - pos.x, p.y - pos.z).length()
			if not song_trung and absf(dd - song_r) < .5 and py_ng < .35:
				song_trung = true
				trung = "song"
			if song_r > 12.0:
				song_r = -1.0
				song_nd.visible = false
		else:
			song_nd.visible = false
	return trung


# -------------------------------------------------------------- xac roi ra
func qua(x: float) -> bool:
	return _t0 < x and x <= t


func bien_dau(ev: Array) -> bool:
	var dt := t - _t0
	var GD: float = K["C4G_GIAT_DAU"]
	if qua(.02):
		ev.append(["growl", 1.0])
	var muc := .85 if t < 4.4 else 0.0
	ngua += (muc - ngua) * minf(1.0, dt * 3.0)
	if t < .8:
		rung = .03 * absf(sin(t * 31))
	elif t < GD:
		tay_dau = minf(1.0, (t - .8) / .6)
		keo = clampf((t - 1.4) / (GD - 1.4), 0.0, 1.0)
		rung = .02 + .05 * keo
		mom = .7 + .3 * absf(sin(t * 13))
		for xk in [[1.45, "cao", .6], [2.0, "nhai", .7], [2.6, "nhai", .9], [3.1, "crack", 1.0]]:
			if qua(xk[0]):
				ev.append([xk[1], xk[2]])
	if qua(GD):
		ev.append(["trung", 1.0])
		ev.append(["toe", 1.0])
		ev.append(["ru", 1.0])
		bay_ra([dau, ham], 2.2)
		keo = 0.0
		tay_dau = 0.0
		so_giat += 1
	if t > GD:
		moc_xuc = minf(1.0, (t - GD) / 1.0)
		rung = .035 * maxf(0.0, 1.0 - (t - GD))
	if qua(GD + 1.0):
		ev.append(["roar", 1.0])
	return t >= K["C4G_BIEN1"]


func bien_chan(ev: Array) -> bool:
	var dt := t - _t0
	if qua(.02):
		ev.append(["growl", 1.0])
	ngua += ((.3 if t < 4.6 else 0.0) - ngua) * minf(1.0, dt * 3.0)
	keo_chi = null
	rung = .02 * absf(sin(t * 27)) if t < .8 else 0.0
	var mat := 0
	var TT: Array = K["C4G_THU_TU"]
	for j in TT.size():
		var loai: String = TT[j][0]
		var i: int = TT[j][1]
		var st := .8 + j * .62
		if st <= t and t < st + .5:
			keo_chi = [loai, i, (t - st) / .5]
			rung = .045
		if qua(st + .04):
			ev.append(["cao", .7])
		if qua(st + .5):
			ev.append(["trung", 1.0])
			ev.append(["toe", .9])
			ev.append(["crack", .8])
			bay_ra(tay[i] if loai == "tay" else chan[i], 1.6)
			so_giat += 1
		if t >= st + .5:
			mat += 1
	var tmoc := .8 + TT.size() * .62 + .1
	moc = clampf((t - tmoc) / 1.1, 0.0, 1.0)
	var cao_mat := .95 - .5 * mat / TT.size()
	var m := moc * moc * (3 - 2 * moc)
	var muc := cao_mat + (1.55 - cao_mat) * m
	cao_ep = muc if cao_ep == null else cao_ep + (muc - cao_ep) * minf(1.0, dt * 6)
	if qua(tmoc):
		ev.append(["ru", 1.0])
		ev.append(["rumble", .8])
	if qua(tmoc + 1.1):
		ev.append(["roar", 1.0])
	return t >= K["C4G_BIEN2"]


func bay_ra(ds: Array, cao := 1.6) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = vang.size() * 7 + 3 + _sinh
	_sinh += 1
	for nd in ds:
		var p0: Vector3 = nd.pos
		var dx := p0.x - pos.x
		var dz := p0.z - pos.z
		var a := atan2(dz, dx) + rng.randf_range(-.5, .5)
		var r := rng.randf_range(2.4, 4.2)
		var p1 := Vector3(pos.x + cos(a) * r, .1, pos.z + sin(a) * r)
		var Rm0: Basis = nd.Rm if nd.Rm != null else Basis.IDENTITY
		var Ld := Rm0.z.length()
		var Rm1: Basis
		if is_same(nd, dau) or is_same(nd, ham):
			Rm1 = ry(a) * Basis(Vector3.BACK, 1.4)
		else:
			Rm1 = rm(Vector3(cos(a + 1.3), 0, sin(a + 1.3)) * Ld)
		bay.append([nd, p0, p1, Rm0, Rm1, 0.0, rng.randf_range(5, 9), rng.randf_range(3, 6), cao])
		vang.append([nd, p1])
		nd.visible = true


func bay_tick(dt: float) -> void:
	for b in bay:
		var k: float = b[5]
		if k >= 1.0:
			continue
		k = minf(1.0, k + dt / .75)
		b[5] = k
		var nd: NutP = b[0]
		nd.pos = b[1] + (b[2] - b[1]) * k
		nd.pos.y += sin(k * PI) * b[8]
		if k < 1.0:
			nd.Rm = ry(b[6] * k) * rx(b[7] * k) * b[3]
		else:
			nd.Rm = b[4]


func con_dinh(nd) -> bool:
	for v in vang:
		if is_same(v[0], nd):
			return true
	return false


# -------------------------------------------------------------- dat hinh
func w(o: Vector3) -> Vector3:
	return _G + _B * (o * _kt)


func sync() -> void:
	if state == "an":
		hide()
		return
	_B = B()
	_G = goc()
	_kt = (1.0 - tan) * TO
	var k_tan := _kt
	if k_tan <= .02:
		for nd in nodes:
			if not con_dinh(nd):
				nd.visible = false
		return
	var T := ry(yaw)
	var fwd := T * Vector3(0, 0, 1)
	var side := T * Vector3(1, 0, 0)
	than.visible = true
	than.pos = _G
	than.Rm = _B * k_tan
	bong.visible = y > -1.0
	bong.pos = Vector3(pos.x, .015, pos.z)
	gan.an()
	var up := Vector3.UP
	# --- dau de (giai doan 1)
	if gd == 1 and not con_dinh(dau):
		var co0 := w(Vector3(0, .20, 1.45))
		var k := keo
		var co := w(Vector3(0, .20 + .05 * k, 1.50 + .55 * k))
		var gat := .25 * sin(walk * .5) - (.5 if state == "ngua" else 0.0)
		if k > 0:
			gat += .25 * sin(t * 37) * k - .3 * k
		# dau nghieng ngoeo kieu xac song + giat bat chot
		var nghieng := .32 * sin(total_t() * 1.1) + _giat * 1.4
		var Rh := _B * rx(gat) * Basis(Vector3.BACK, .35 * sin(t * 23) * k + nghieng)
		_co = co
		if k > .02:
			gan.dat(cong(co0, co, gan.nodes.size(), t, 0.0, .04 + .05 * k, 0.0))
		dau.visible = true
		dau.pos = co
		dau.Rm = Rh * k_tan
		ham.visible = true
		ham.pos = co + Rh * Vector3(0, -.02, .18) * k_tan
		ham.Rm = Rh * rx(.9 * mom) * k_tan
		cut.visible = false
		var chop := .15 if _chop > 0 else 1.0
		for i in mat_de.size():
			var e: NutP = mat_de[i]
			e.visible = true
			e.pos = co + Rh * Vector3((-.17 if i == 0 else .17), .21, .34) * k_tan
			e.Rm = Rh * Basis.from_scale(Vector3(1.0, chop, 1.0)) * k_tan
		for e in mat_co:
			e.visible = false
	else:
		for e in mat_de:
			e.visible = false
		# chum mat moc ra tu vet cut co, dao lien hoi
		var OM := [Vector2(-.12, .07), Vector2(.12, .09), Vector2(0, -.05), Vector2(-.05, .19),
				Vector2(.09, -.14), Vector2(-.15, -.10), Vector2(.17, -.02)]
		for i in mat_co.size():
			var e: NutP = mat_co[i]
			var o: Vector2 = OM[i]
			e.visible = true
			var nhay := 1.0 + .25 * sin(t * (7.0 + i) + i)
			var chop := .15 if (_chop > 0 and i % 2 == 0) else 1.0
			e.pos = w(Vector3(o.x, .20 + o.y, 1.60))
			e.Rm = _B * ry(.4 * sin(t * 3.0 + i * 1.7)) * Basis.from_scale(Vector3(nhay, nhay * chop, 1.0) * (.8 + .1 * (i % 3))) * k_tan
		if not con_dinh(dau):
			dau.visible = false
			ham.visible = false
		cut.visible = true
		cut.pos = w(Vector3(0, .20, 1.48))
		cut.Rm = _B * k_tan
	# --- gai xuong dam xuyen lung
	for i in gai.size():
		var gn: NutP = gai[i]
		gn.visible = true
		var sxg := -1.0 if i % 2 else 1.0
		var zg := .10 + i * .21
		var goc_g := w(Vector3(sxg * .14, .40, zg))
		var dai_g := (.42 + .18 * ((i * 7) % 3)) * k_tan
		var huong_g := _B * Vector3(sxg * .35, 1.0, -.45 - .1 * i).normalized()
		var Rg := rm(huong_g * dai_g)
		var day_g := .14 * k_tan
		gn.pos = goc_g
		gn.Rm = Basis(Rg.x * day_g, Rg.y * day_g, Rg.z)
	# --- bon tay nguoi bo nhu nhen (giai doan 1, 2)
	if gd <= 2:
		for i in tay.size():
			var n1: NutP = tay[i][0]
			var n2: NutP = tay[i][1]
			var nb: NutP = tay[i][2]
			if con_dinh(n1):
				continue
			var S := w(VAI[i])
			var sx := -1.0 if i % 2 == 0 else 1.0
			var ph := walk + (0.0 if i in [0, 3] else PI)
			var truoc := i < 2
			var kc = keo_chi
			var H: Vector3
			if om != null:
				var pt: Vector3 = om[0]
				var kv: float = om[1]
				var ks: float = om[2]
				var cao_om := 1.30 if truoc else .85
				var mo := S + side * sx * 1.0 + up * .35 + fwd * .3
				var omv := Vector3(pt.x, cao_om, pt.z) + fwd * .20 + side * sx * (.17 - .09 * ks)
				H = mo + (omv - mo) * kv
			elif kc != null and kc[0] == "tay" and kc[1] == i:
				var o := S - _G
				o.y = 0
				o = o / maxf(1e-3, o.length())
				var S0 := S
				S = S + o * .38 * kc[2] + up * .1 * kc[2]
				H = S + o * 1.05 + up * (.2 + .5 * kc[2])
				gan.dat(cong(S0, S, gan.nodes.size(), t, 0.0, .05))
			elif truoc and tay_dau > 0 and _co != null:
				var Hn := S + fwd * .6 + side * sx * .45 + up * .5
				var Hd: Vector3 = _co + side * sx * .22 + up * .04
				H = Hn + (Hd - Hn) * tay_dau
			elif truoc and (state in ["cao_bao", "cao"] or ngua > .3):
				var k := tay_cao if state in ["cao_bao", "cao"] else ngua
				H = S + fwd * (.7 + .5 * k) + side * sx * .35 + Vector3(0, .3 + .6 * k, 0)
				if state == "cao":
					H = S + fwd * 1.1 - side * sx * .3 + Vector3(0, -.2, 0)
			else:
				H = Vector3(S.x, 0.04, S.z) + side * sx * .75 + fwd * (.35 * sin(ph) + (.35 if truoc else -.1))
				H.y = .04 + .18 * maxf(0.0, cos(ph))
				if y > .2:
					H = S + side * sx * .5 - Vector3(0, .6, 0)
			var r := ik(S, H, .58 * k_tan, .56 * k_tan, side * sx + Vector3(0, 1.4, 0))
			var E: Vector3 = r[0]
			var H2: Vector3 = r[1]
			if kc != null and kc[0] == "tay" and kc[1] == i:
				_keo_pt = E
			n1.visible = true
			n1.pos = S
			n1.Rm = rm(E - S)
			n2.visible = true
			n2.pos = E
			n2.Rm = rm(H2 - E)
			nb.visible = true
			nb.pos = H2
			nb.Rm = T * ry(sx * .4) * k_tan
		# hai chan nguoi le lech dang sau
		for i in chan.size():
			var n1: NutP = chan[i][0]
			var n2: NutP = chan[i][1]
			if con_dinh(n1):
				continue
			var S := w(HONG[i])
			var sx := -1.0 if i == 0 else 1.0
			var H := Vector3(S.x, .06, S.z) - fwd * 1.05 + side * sx * (.25 + .08 * sin(walk + i))
			var kc = keo_chi
			if kc != null and kc[0] == "chan" and kc[1] == i:
				var S0 := S
				S = S - fwd * .38 * kc[2] + side * sx * .15 * kc[2]
				H = S - fwd * 1.0 + side * sx * .5 + up * (.3 + .5 * kc[2])
				gan.dat(cong(S0, S, gan.nodes.size(), t, 0.0, .05))
			var r := ik(S, H, .62 * k_tan, .60 * k_tan, -fwd * .3 + Vector3(0, -1, 0))
			var E: Vector3 = r[0]
			var H2: Vector3 = r[1]
			if kc != null and kc[0] == "chan" and kc[1] == i:
				_keo_pt = E
			n1.visible = true
			n1.pos = S
			n1.Rm = rm(E - S)
			n2.visible = true
			n2.pos = E
			n2.Rm = rm(H2 - E)
	for x in xchan:
		x.an()
	if (gd >= 3 or (state == "bien" and gd == 2)) and moc > .01:
		var mc := moc
		for i in xchan.size():
			var x: Chuoi = xchan[i]
			var a := TAU * (i + .5) / 6
			var S := w(Vector3(cos(a) * .35, -.25, .6 + sin(a) * .5))
			var ph := walk * 1.3 + i * 1.05
			var H := Vector3(S.x + cos(a + yaw) * 1.4 * k_tan, .02, S.z + sin(a + yaw) * 1.4 * k_tan) \
					+ fwd * .4 * sin(ph)
			H = S + (H - S) * mc
			x.dat(cong(S, H, x.nodes.size(), walk * .4 + t * .8 * (1 - mc), .45 * k_tan * mc,
					.12 + .2 * (1 - mc), i))
	# --- xuc tu o cuong co (giai doan 2, 3)
	if gd >= 2 or (state == "bien" and moc_xuc > .01):
		var goc_co := w(Vector3(0, .20, 1.55))
		var n := xuc.size()
		var mx := moc_xuc
		for i in n:
			var x: Chuoi = xuc[i]
			if keo_chi != null and _keo_pt != null:
				var T_: Vector3 = _keo_pt + Vector3((i - 1.5) * .06, (i % 2) * .08, 0)
				x.dat(cong(goc_co, T_, x.nodes.size(), t, .35, .08, i))
			elif state in ["dam", "ket", "rut"] and not huong_dam.is_empty():
				var hd: Array = huong_dam[i % huong_dam.size()]
				var Ld: float = K["C4G_DAM_DAI"] * xa_dam + .5
				var T_ := Vector3(goc_co.x + hd[2] * Ld + (i - 1.5) * .15, .1, goc_co.z + hd[3] * Ld + (i - 1.5) * .15)
				x.dat(cong(goc_co, T_, x.nodes.size(), t, .6, .10, i))
			elif state in ["quat_bao", "quat"]:
				var a := yaw + (i - (n - 1) / 2.0) * .9
				if state == "quat":
					a += (t / .45) * 6.28 * (1 if i % 2 else -1)
				else:
					a -= quat_k * 1.2 * (1 if i % 2 else -1)
				var QR: float = K["C4G_QUAT_R"]
				var R_ := QR * (.55 + .45 * quat_k) if state == "quat_bao" else QR
				var T_ := Vector3(pos.x + sin(a) * R_, .5 + (1 - quat_k) * .8, pos.z + cos(a) * R_)
				x.dat(cong(goc_co, T_, x.nodes.size(), total_t(), .9, .25, i))
			else:
				var a := yaw + (i - (n - 1) / 2.0) * .55
				var dai := 1.55 * k_tan
				var T_ := goc_co + Vector3(sin(a) * dai * .8, .55 * k_tan + .25 * sin(walk + i), cos(a) * dai * .8)
				T_ = goc_co + (T_ - goc_co) * maxf(.06, mx)
				x.dat(cong(goc_co, T_, x.nodes.size(), total_t(), .35, .32, i * 1.7))
	else:
		for x in xuc:
			x.an()


func total_t() -> float:
	return walk * .5 + t
