extends Cua3Goc
# CUA 3 (den): duong do -> tien phong -> bi keo vao den, nem vao cot -> chay vao gian
# phong, keo can dong cua -> cai xac, shotgun -> nhat ki -> go chu -> ban vao dau ->
# chia khoa, dom lua -> ki uc -> tinh day -> bo xuong da cong -> buoc qua cong.

var hp := 100.0
var hp_ve := 100.0
var hp_hien := false
var hp_lac := 0.0
var p_xac = null
var xac_o := Vector2.ZERO
var xac_noi := false
var nhin_xac := false      # dang noi chuyen voi cai xac: tu quay mat vao xac
var xac_lat_t := -1.0
var sg_san := false
var sg_nap_t := 0.0
var sg_nap_i := 0
var chop_ai := "sung"
var km_t := 0.0
var km_xong := {}
var mu_cho := 0.0
var dam_cd := 0.0
var xt_dam := -1.0
var dap_cd := 0.0
var cot_t := -1.0
var manh: Array = []
var bui: Array = []
var giot: Array = []
var mau_2d: Array = []
var nk_i := 0
var nk_hien := 0
var nk_lat := 0.0
var nk_mo := 0.0
var nk_gan := false
var gap_t := 0.0
var go_chu := false
var go_txt := ""
var go_focus := false
var go_sai := 0.0
var go_nhay := 0.0
var ban_t := -1.0
var diem_luu = null
var xt: Array = []
var tia_t := 0.0
var lua_o := Vector3(0, 1, 0)
var lua_k := 1.0
var chia_goc := Vector3.ZERO
var chia_t := 0.0
var chia_roi = null
var chia_v := 0.0
var khoa_dat := false
var loi_cong := false
var loi_t := 0.0
var da_xem := false
var ku = null
var ngoi_t = null
var tinh_t := 0.0
var da_t := 0.0
var cham_t := 0.0
var skel_dich: Array = []
var skel_cam_chia := false
var skel_cui := 0.0
var skel_nghieng := 0.0
var skel_goc := Vector3.ZERO
var skel_lui := Vector3.ZERO
var cua_rung := 0.0
var red_v := 0.0


func bat_dau() -> void:
	nut_hien = []
	super.bat_dau()
	for i in 22:
		xt.append(N["xt.%d" % i])
	if not (Luu.snap is Dictionary and Luu.snap.get("moc")):
		objective = obj_text()


# ------------------------------------------------------------ tien ich
func mot_lan(k: String) -> bool:
	if km_xong.has(k):
		return false
	km_xong[k] = true
	return true


func vai_quai() -> Vector3:
	return lord.pos + rot_y(lord.yaw) * Vector3(1.05, 2.2, .3)


func dau_quai() -> Vector3:
	return Vector3(lord.pos.x, 2.95, lord.pos.z)


func dau_nguoi() -> Vector3:
	return eye_pos() + Vector3(0, .26, 0) + forward() * .06


func phong_cua(x: float, z: float) -> int:
	if absf(x) < K["DN_GIUA"] + .05:
		return -1
	var sx := 1 if x > 0 else -1
	for i in phong.size():
		var ph: Dictionary = phong[i]
		if ph["sx"] == sx and ph["z0"] < z and z < ph["z1"]:
			return i
	return -1


func luu_moc(moc: String) -> void:
	var d := inv.duplicate()
	d["torch_batt"] = torch_batt
	diem_luu = {"stage": "temple", "inv": d, "moc": moc, "deaths": deaths, "p_xac": p_xac}
	Luu.snap = diem_luu.duplicate(true)
	Luu.luu(Luu.snap)


func snapshot():
	if diem_luu != null:
		var d: Dictionary = diem_luu.duplicate(true)
		d["deaths"] = deaths
		return d
	var v := inv.duplicate()
	v["torch_batt"] = torch_batt
	return {"stage": "temple", "inv": v, "deaths": deaths}


# ------------------------------------------------------------ 2 nguoi choi
const MANG_NHANH := 1.3          # quai di nhanh hon
const MANG_DAM := 1.5            # quai danh dau hon
var dam_ban_cd := 0.0
var _lq = null                    # trang thai quai moi nhat tu chu phong
var _lq_t := -99.0
var _lq_gui := 0.0


# may khach dang dung quai cua chu phong (chu dang choi doan san trong den)
func lord_rieng() -> bool:
	return Mang.on and not Mang.chu and phase == "PLAY" and total - _lq_t < 1.0


func lord_tick(dt: float, px: float, pz: float) -> void:
	if lord_rieng():
		_lord_theo(dt)
		return
	if not (Mang.on and Mang.chu):
		mu_tick(dt, px, pz)
		return
	dam_ban_cd = maxf(0.0, dam_ban_cd - dt)
	var b: Dictionary = Mang.ban
	var ban_ok := _ban_trong_den()
	if ban_ok and (chet_han or Lord_xa(px, pz) > Lord_xa(b["x"], b["z"])):
		mu_tick(dt, b["x"], b["z"], true)
	elif not chet_han:
		mu_tick(dt, px, pz)
	_lq_gui -= dt
	if _lq_gui <= 0:
		_lq_gui = 1.0 / 20.0
		var L := lord
		Mang.gui_quai({"x": L.pos.x, "y": L.pos.y, "z": L.pos.z, "yaw": L.yaw, "st": L.state,
				"ln": L.lean, "di": L.dang_di})


func Lord_xa(x: float, z: float) -> float:
	return lord.dist_to(Vector2(x, z))


func _ban_trong_den() -> bool:
	var b: Dictionary = Mang.ban
	return Mang.on and not b.is_empty() and b.get("canh", "") == ten_canh() and not b.get("chet", false) \
			and b.get("ph", "") == "PLAY"


func _lord_theo(dt: float) -> void:
	var d: Dictionary = _lq
	var L := lord
	L.sway += dt
	var p := Vector3(d["x"], d["y"], d["z"])
	L.pos = p if L.pos.distance_to(p) > 3.0 else L.pos.lerp(p, minf(1.0, dt * 12.0))
	L.yaw += (fposmod(float(d["yaw"]) - L.yaw + PI, TAU) - PI) * minf(1.0, dt * 12.0)
	L.state = d["st"]
	L.lean = d["ln"]
	L.dang_di = d["di"]
	var dm := L.dist_to(Vector2(pos.x, pos.z))
	L.buoc_cd -= dt
	if L.dang_di and L.buoc_cd <= 0 and dm < 14:
		L.buoc_cd = .5
		play("step", maxf(.12, .7 - dm / 20))
	L.sync()


func mang_quai(d: Dictionary) -> void:
	_lq = d
	_lq_t = total


func mang_trang_thai() -> Dictionary:
	return {"ph": phase}


func den_bat() -> bool:
	return co("den") and torch_on and torch_batt > 0


func mang_chet_tick(dt: float) -> void:
	# minh chet roi nhung ban con trong den: chu phong van cho quai san ban
	if xong == "xem" and Mang.chu and phase == "PLAY" and not lord_chet:
		lord_tick(minf(dt, .05), pos.x, pos.z)
	elif xong == "xem" and not Mang.chu and lord_rieng():
		_lord_theo(minf(dt, .05))


func mang_su_kien(ten: String, d: Dictionary) -> void:
	match ten:
		"dam":
			if not chet_han and phase == "PLAY":
				bi_dam()
		"an_dan":
			if Mang.chu and not lord_chet:
				var e2 := []
				lord.shot(e2, d.get("manh", false))
				for e in e2:
					if e[0] != "cong":
						play(e[0], e[1])


func die(ly_do: String) -> void:
	if chet_han:
		return
	deaths += 1
	chet_han = true
	chet_t = 2.2
	red = 1.0
	play("die", 1.0)
	play("hu", .9)
	toast(ly_do, 3.0)


# ------------------------------------------------------------ xuc tu dai
func xt_dat(S: Vector3, T: Vector3) -> void:
	var D := T - S
	var Ld := D.length()
	if Ld < .08:
		xt_an()
		return
	var d := D / Ld
	var up := Vector3.UP
	var u := d.cross(up)
	var nu := u.length()
	u = u / nu if nu > 1e-3 else Vector3.RIGHT
	var v := u.cross(d)
	var n := xt.size()
	var k := minf(1.0, Ld / 6.0)
	var pts := []
	for i in n + 1:
		var s := float(i) / n
		var env := sin(PI * s)
		var w := sin(s * 9.0 - total * 7.0) * .28 * env * k
		var w2 := cos(s * 6.0 - total * 5.0) * .20 * env * k
		var sag := -env * minf(1.4, Ld * .05)
		pts.append(S + D * s + u * w + v * w2 + up * sag)
	for i in n:
		var nd: NutP = xt[i]
		var a: Vector3 = pts[i]
		var f: Vector3 = pts[i + 1] - a
		var l := maxf(1e-3, f.length())
		nd.visible = true
		nd.pos = a
		nd.Rm = huong_toi(f) * Basis.from_scale(Vector3(1, 1, l))


func xt_an() -> void:
	for nd in xt:
		nd.visible = false


# ------------------------------------------------------------ manh vo, bui, mau
func them_manh(p: Vector3, v: Vector3, mau: String, w = null) -> void:
	var nd := c3.nhan_ban(mau)
	nd.visible = true
	nd.zone = "den"
	nd.pos = p
	nd.Rm = rot_y(randf_range(0, 6.3))
	manh.append({"nd": nd, "v": v, "w": w if w != null else randf_range(-7, 7),
			"a": randf_range(0, 6.3), "b": randf_range(0, 6.3), "nam": false})


func them_bui(p: Vector3, n := 10, tocd := 1.6, to := 1.0) -> void:
	for nd in khoi:
		if n <= 0:
			break
		if nd.visible:
			continue
		nd.visible = true
		nd.pos = p + Vector3(randf_range(-.8, .8), randf_range(0, 1.2), randf_range(-.8, .8))
		var a := randf_range(0, 6.3)
		bui.append({"nd": nd, "v": Vector3(cos(a) * tocd * randf_range(.3, 1), randf_range(.2, .9),
				sin(a) * tocd * randf_range(.3, 1)), "t": 0.0, "song": randf_range(2.2, 3.6), "to": to})
		n -= 1


func vat_ly(dt: float) -> void:
	var G := 14.0
	for m in manh:
		if m["nam"]:
			continue
		var nd: NutP = m["nd"]
		var v: Vector3 = m["v"]
		v.y -= G * dt
		var np_ := nd.pos + v * dt
		for b in W["boxes"]:
			if b[4] > 2.0 and b[0] < np_.x and np_.x < b[1] and b[2] < np_.z and np_.z < b[3] and np_.y < b[4]:
				v.x *= -.35
				v.z *= -.35
				np_ = nd.pos
				break
		nd.pos = np_
		m["a"] += m["w"] * dt
		m["b"] += m["w"] * .6 * dt
		if nd.pos.y < .22:
			nd.pos.y = .22
			v.y = -v.y * .22
			v.x *= .55
			v.z *= .55
			m["w"] *= .5
			if absf(v.y) < .6 and Vector2(v.x, v.z).length() < .35:
				m["nam"] = true
		m["v"] = v
		nd.Rm = rot_y(m["b"]) * rot_x(m["a"])
	for b in bui.duplicate():
		b["t"] += dt
		var nd: NutP = b["nd"]
		nd.pos = nd.pos + b["v"] * dt
		b["v"] *= (1 - dt * 1.2)
		var k: float = b["t"] / b["song"]
		var s: float = b["to"] * (1.2 + 2.2 * k) * (1.0 - k * .85)
		nd.Rm = rot_y(yaw) * s
		if k >= 1.0:
			nd.visible = false
			bui.erase(b)
	for gt in giot:
		if gt["nam"]:
			continue
		var nd: NutP = gt["nd"]
		gt["v"].y -= 11.0 * dt
		nd.pos = nd.pos + gt["v"] * dt
		if nd.pos.y < .015:
			nd.pos.y = .015
			gt["nam"] = true
			var s := randf_range(1.6, 4.2)
			nd.Rm = Basis.from_scale(Vector3(s, .15, s * randf_range(.6, 1.4)))


# ------------------------------------------------------------ cot do
func cot_vo(ngay := false) -> void:
	var cd := k2("DN_COT_DO")
	var x := cd.x
	var z := cd.y
	W["cot_do"].visible = false
	W["cot_do"].Rm = null
	W["goc_cot"].visible = true
	var hx := .62
	var hz := .78
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for i in 18:
		var h := 1.6 + i * .42
		var p := Vector3(x + hx * h * .55, h * .78, z + hz * h * .55)
		if ngay:
			p = Vector3(x + hx * r.randf_range(1.2, 5.5) + r.randf_range(-.8, .8), .22,
					z + hz * r.randf_range(1.2, 5.5) + r.randf_range(-.8, .8))
			them_manh(p, Vector3.ZERO, "mau_manh.%d" % (i % 6))
			manh[-1]["nam"] = true
			continue
		var v := Vector3(hx * r.randf_range(1.5, 4.0) + r.randf_range(-1.4, 1.4), r.randf_range(-.5, 2.5),
				hz * r.randf_range(1.5, 4.0) + r.randf_range(-1.4, 1.4))
		them_manh(p, v, "mau_manh.%d" % (i % 6))
	if not ngay:
		them_bui(Vector3(x + 1.5, .3, z + 2.0), 22, 2.4, 1.4)
		play("go", 1.0)
		shake = maxf(shake, .05)


func cot_bat_do() -> void:
	bo_hop(W["cot_do_box"])
	var cd := k2("DN_COT_DO")
	W["goc_cot"].visible = false
	solid(cd.x - 1.0, cd.x + 1.0, cd.y - 1.0, cd.y + 1.0, 1.7)
	lam_nav()
	cot_t = 0.0


func cot_tick(dt: float) -> void:
	if cot_t < 0:
		return
	cot_t += dt
	var a := atan2(.62, .78)
	var k := minf(1.0, cot_t / .85)
	W["cot_do"].Rm = rot_y(a) * rot_x(.95 * k * k) * rot_y(-a)
	if cot_t >= .85:
		cot_t = -1.0
		cot_vo()


# ------------------------------------------------------------ canh bi keo
func vao_den() -> void:
	phase = "KEO"
	zone = "den"
	white = 1.0
	var sp := k2("DN_SPAWN")
	pos = Vector3(sp.x, 0, sp.y)
	yaw = 0.0
	pitch = -0.04
	bob = 0.0
	N["cua_vao"].pos.y = 0.0
	play("holy", .8)
	play("rumble", .7)
	km_t = 0.0
	km_xong = {}
	objective = ""
	var mh := k2("DN_MU_HOME")
	lord.pos = Vector3(mh.x, 0, mh.y)
	lord.yaw = 0.0
	lord.state = "dung"
	lord.sync()


func keo_tick(dt: float) -> void:
	km_t += dt
	var tt := km_t
	var Lr := lord
	var px := pos.x
	var pz := pos.z
	Lr.sway += dt
	Lr.dang_di = false
	if tt < 11.6:
		Lr.quay_ve(Vector2(px, pz), dt, 3.0)
	var S := vai_quai()
	var Hd: Vector3 = Lr.head.pos + Vector3(0, .15, 0)
	var sp := k2("DN_SPAWN")
	var kt := k2("DN_KEO_TOI")
	var cc := k3("DN_CHAM_COT")
	var ng := k2("DN_NGA_O")
	var es: float = K["DN_EYE_STAND"]
	if tt > .9 and mot_lan("gam"):
		play("growl", 1.0)
	if tt < 1.6:
		pass
	elif tt < 2.3:
		if mot_lan("vut"):
			play("vut", 1.0)
		ngoanh(Hd, dt, 5.0)
		var k := sm((tt - 1.6) / .7)
		xt_dat(S, S + (dau_nguoi() - S) * k)
	elif tt < 4.75:
		if mot_lan("tum"):
			play("dam", .9)
			shake = .05
			red = maxf(red, .35)
		var k := 0.0 if tt < 2.55 else sm((tt - 2.55) / 2.2)
		if tt >= 2.55 and mot_lan("keo"):
			play("vut", .9)
			play("rumble", .6)
		pos.x = sp.x + (kt.x - sp.x) * k
		pos.z = sp.y + (kt.y - sp.y) * k
		pos.y = 1.15 * sm(minf(1.0, (tt - 2.3) / 1.4))
		shake = maxf(shake, .014 * (1.0 - k))
		ngoanh(Hd, dt, 6.0)
		xt_dat(S, dau_nguoi())
	elif tt < 11.6:
		pos = Vector3(kt.x, 1.15 + .04 * sin(total * 2.0), kt.y)
		ngoanh(Hd, dt, 2.5)
		xt_dat(S, dau_nguoi())
		if tt > 5.2 and mot_lan("n1"):
			noi("Con quái", "Là anh sao… Anh đến đón em sao…", 3.6)
		if tt > 9.0 and mot_lan("n2"):
			noi("Con quái", "Không. Không phải anh…", 2.6)
			play("growl", .7)
	elif tt < 12.0:
		if mot_lan("nem"):
			play("vut", 1.0)
			play("roar", .8)
		var k := (tt - 11.6) / .4
		var p0 := Vector3(kt.x, 1.15, kt.y)
		var p := p0 + (cc - p0) * k
		p.y += .6 * sin(PI * k)
		pos = p
		ngoanh(Hd, dt, 8.0)
		if k < .35:
			xt_dat(S, dau_nguoi())
		else:
			var kk := 1.0 - (k - .35) / .65
			xt_dat(S, S + (dau_nguoi() - S) * kk)
	elif tt < 12.55:
		if mot_lan("cham"):
			xt_an()
			var cd := k2("DN_COT_DO")
			bo_hop(W["cot_do_box"])
			solid(cd.x - 1.0, cd.x + 1.0, cd.y - 1.0, cd.y + 1.0, 1.7)
			lam_nav()
			cot_vo()
			them_bui(Vector3(cd.x, 1.2, cd.y), 26, 3.0, 1.6)
			play("crack", 1.0)
			play("dam", 1.0)
			play("hit", .9)
			play("u_tai", .8)
			shake = .10
			red = maxf(red, .40)
			flash = .22
			choang = 1.0
		var k := (tt - 12.0) / .55
		pos.x = cc.x + (ng.x - cc.x) * k
		pos.z = cc.z + (ng.y - cc.z) * k
		pos.y = cc.y * (1.0 - k * k) + .35 * sin(PI * k)
		eye_h = es + (.30 - es) * sm(k)
		pitch = -.3 + 2.4 * k
		yaw += dt * 5.0 * (1.0 - k)
	elif tt < 13.0:
		if mot_lan("dat"):
			play("dam", .9)
			play("step", 1.0)
			shake = .06
			red = maxf(red, .5)
		var k := sm((tt - 12.55) / .45)
		pos = Vector3(ng.x + .35 * k * .78, 0.0, ng.y + .35 * k * .63)
		eye_h = .30
		pitch += (1.05 - pitch) * minf(1.0, dt * 9)
	elif tt < 16.2:
		eye_h = .30
		choang = maxf(choang, .95 - .1 * (tt - 13.0) / 3.2)
		var u := tt - 13.0
		pitch = 1.05 - .35 * sm(minf(1.0, u / 2.4)) + .05 * sin(total * 1.1)
		yaw += dt * (.10 * sin(total * .7))
		if tt > 13.4 and mot_lan("tim"):
			play("heart", .7)
		if tt > 15.2 and mot_lan("tim2"):
			play("heart", .5)
	elif tt < 17.6:
		var k := sm((tt - 16.2) / 1.4)
		eye_h = .30 + (.92 - .30) * k
		choang = maxf(0.0, .85 - .25 * k)
		ngoanh(Hd, dt, 1.4 + 1.6 * k)
		if mot_lan("tho"):
			play("breath", .7)
	elif tt < 18.9:
		var k := sm((tt - 17.6) / 1.3)
		eye_h = .92 + (es - .92) * k
		choang = .60 * (1.0 - k) + .15
		ngoanh(Hd, dt, 3.0)
		pos.y = 0.0
	# (Khoi) bo doan tu chay mot mach sau khi choang: dung day xong la nguoi choi tu xoay so
	else:
		eye_h = es
		choang = 0.0
		phase = "PLAY"
		pos.y = 0.0
		on_ground = true
		vel_y = 0.0
		hp_hien = true
		Lr.state = "dung"
		mu_cho = 1.2                           # cho nguoi choi mot nhip de chay
		luu_moc("A")
		objective = obj_text()
	Lr.sync()


func tay_san() -> void:
	if phase == "CHAM":
		return
	var tt := km_t
	var hien := phase == "KEO" and 16.1 < tt and tt < 18.3
	N["tayL"].visible = hien
	N["tayR"].visible = hien
	if not hien:
		return
	var k := sm((tt - 16.1) / .4) if tt < 17.6 else 1.0 - sm((tt - 17.6) / .7)
	var R := rot_y(yaw)
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	var rx := cos(yaw)
	var rz := -sin(yaw)
	for pr in [[N["tayL"], -1.0], [N["tayR"], 1.0]]:
		var nd: NutP = pr[0]
		var s: float = pr[1]
		var P := Vector3(pos.x + fx * .46 + rx * s * .24, .06 + (1 - k) * .25, pos.z + fz * .46 + rz * s * .24)
		var Rm := R * rot_x(-.45)
		nd.Rm = Rm
		nd.pos = P - Rm * Vector3(K["DN_VM_X"] * s, -.205, -.487)


# ------------------------------------------------------------ gian phong, cai xac
func dat_xac(i: int) -> void:
	p_xac = i
	var ph: Dictionary = phong[i]
	var sx: float = ph["sx"]
	var zc: float = ph["zc"]
	var cx := sx * 19.6
	var cz := zc - .6
	xac_o = Vector2(cx, cz)
	W["xac"].pos = Vector3(cx, .13, cz)
	W["xac"].Rm = rot_z(PI)
	W["xac"].visible = true
	W["vung_xac"].pos = Vector3(cx + sx * .30, 0, cz)
	W["vung_xac"].visible = true
	W["sg_dat"].pos = Vector3(cx - sx * .05, 0, cz + .05)
	W["sg_dat"].visible = false
	W["dan_dat"].pos = Vector3(cx + sx * .55, 0, cz - .25)
	W["dan_dat"].visible = false
	W["den_xac"]["pos"] = Vector3(cx, 2.6, cz + .4)
	set_lamp(W["den_xac"], .95)
	for j in phong.size():
		if j != i:
			phong[j]["ban"].visible = true
			set_lamp(phong[j]["den"], .85)


func gat_can(ph: Dictionary) -> void:
	var sx: float = ph["sx"]
	var zc: float = ph["zc"]
	var G: float = K["DN_GIUA"]
	ph["dong"] = not ph["dong"]
	play("gat", 1.0)
	play("cua", .8)
	if ph["dong"]:
		ph["box"] = solid(sx * (G - .23), sx * (G + .23), zc - 1.5, zc + 1.5, K["DN_CUA_H"])
		if absf(lord.pos.x - sx * G) < 1.1 and absf(lord.pos.z - zc) < 1.9:
			lord.pos.x = sx * (G - 1.5)
		if absf(pos.x - sx * G) < .5 and absf(pos.z - zc) < 1.8:
			pos.x = sx * (G + .55)
	else:
		if ph["box"] != null:
			bo_hop(ph["box"])
			ph["box"] = null
		ph["dap"] = 0.0
	lam_nav()
	objective = obj_text()


func cua_vo(ph: Dictionary, no := true, ngay := false) -> void:
	var sx: float = ph["sx"]
	var zc: float = ph["zc"]
	var G: float = K["DN_GIUA"]
	ph["vo"] = true
	ph["dong"] = false
	ph["dap"] = 0.0
	if ph["box"] != null:
		bo_hop(ph["box"])
		ph["box"] = null
	lam_nav()
	ph["cua"].visible = false
	ph["can"].Rm = rot_z(sx * -.2)
	var r := RandomNumberGenerator.new()
	r.seed = int(zc * 7)
	for i in (16 if no else 10):
		var p := Vector3(sx * (G + .2), r.randf_range(.4, 4.0), zc + r.randf_range(-1.3, 1.3))
		if ngay:
			p = Vector3(sx * (G + r.randf_range(1.0, 5.0)), .22, zc + r.randf_range(-2.5, 2.5))
			them_manh(p, Vector3.ZERO, "mau_cua.%d" % (i % 4))
			manh[-1]["nam"] = true
			continue
		var tc := r.randf_range(6.0, 11.0) if no else r.randf_range(2.5, 5.0)
		them_manh(p, Vector3(sx * tc, r.randf_range(.5, 3.5), r.randf_range(-2.5, 2.5)), "mau_cua.%d" % (i % 4))
	if ngay:
		return
	them_bui(Vector3(sx * (G + 1.0), .5, zc), 16, 3.0, 1.2)
	if no:
		play("no", 1.0)
		flash = maxf(flash, .65)
		shake = maxf(shake, .06)
	else:
		play("go", .9)
		shake = maxf(shake, .035)
	objective = obj_text()


func phong_tick(dt: float, px: float, pz: float) -> void:
	var G: float = K["DN_GIUA"]
	for ph in phong:
		if ph["vo"]:
			continue
		var muc: float = 0.0 if ph["dong"] else K["DN_CUA_MO_Y"]
		ph["cua_y"] += clampf(muc - ph["cua_y"], -dt * 7.5, dt * 7.5)
		ph["rung"] = maxf(0.0, ph.get("rung", 0.0) - dt)
		ph["cua"].pos.x = ph["sx"] * G + sin(total * 70) * .035 * ph["rung"] * 4
		ph["cua"].pos.y = ph["cua_y"]
		var gg: float = ph.get("gat_g", .75)
		gg += clampf((-.75 if ph["dong"] else .75) - gg, -dt * 6, dt * 6)
		ph["gat_g"] = gg
		ph["can"].Rm = rot_z(ph["sx"] * gg)
	if p_xac == null:
		for i in phong.size():
			var ph: Dictionary = phong[i]
			if Vector2(px - ph["sx"] * G, pz - ph["zc"]).length() < 5.5:
				dat_xac(i)
				break
	if p_xac != null and not xac_noi and dlg == null:
		var ph: Dictionary = phong[p_xac]
		if ph["dong"] and ph["cua_y"] > -.3 and phong_cua(px, pz) == p_xac \
				and Vector2(px - xac_o.x, pz - xac_o.y).length() < 2.6:
			xac_noi = true
			nhin_xac = true
			start_dialog([["Cái xác", "Cậu trai trẻ. May ta đã đặt niềm tin vào người đến sau."]], xac_lat)
	if xac_lat_t >= 0:
		xac_lat_t += dt
		var k := sm(xac_lat_t / 2.4)
		W["xac"].Rm = rot_z(PI * (1.0 - k))
		W["xac"].pos.y = .13 + .10 * sin(PI * k)
		var sx: float = phong[p_xac]["sx"]
		W["xac"].pos.x = xac_o.x + sx * .62 * k
		if k > .3:
			W["sg_dat"].visible = true
			W["dan_dat"].visible = true
		if xac_lat_t >= 2.6:
			xac_lat_t = -1.0
			start_dialog([
				["Cái xác", "Ta không biết, nhưng ta đã thử đi xung quanh nơi này, và cái chỗ con mụ nó bảo vệ nhất là ở đường sau cái ghế của nó."],
				["Cái xác", "Thêm được cái gì càng nhiều càng tốt, càng được tích thêm cho người đến sau."],
				["Cái xác", "Trong đây đã chết rồi, không chết được nữa đâu, yên tâm. Chỉ phế thôi."],
			], xac_xong)


func xac_lat() -> void:
	xac_lat_t = 0.0
	play("lau", .7)


func xac_xong() -> void:
	nhin_xac = false
	sg_san = true
	objective = obj_text()


func hien_nhat_ki() -> void:
	W["nhat_ki"].visible = true
	set_lamp(W["den_nk"], .9)


func nhat_sg() -> void:
	sg_san = false
	inv["sg"] = true
	inv["sg_nap"] = K["DN_SG_BANG"]
	inv["sg_du"] = int(K["DN_SG_DAN"]) - int(K["DN_SG_BANG"])
	W["sg_dat"].visible = false
	W["dan_dat"].visible = false
	hien_nhat_ki()
	if hR != null and hR != "shotgun" and hL == null:
		hL = hR
	hR = "shotgun"
	play("nap_len", 1.0)
	toast("Shotgun hai nòng. %d viên." % int(K["DN_SG_DAN"]))
	luu_moc("B")
	objective = obj_text()


# ------------------------------------------------------------ con quai duoi theo
func mu_tick(dt: float, px: float, pz: float, la_ban := false) -> void:
	var Lr := lord
	var nk: float = MANG_NHANH if Mang.on else 1.0
	Lr.sway += dt
	Lr.dang_di = false
	dam_cd = maxf(0.0, dam_cd - dt)
	if Lr.state == "dung":
		mu_cho -= dt
		Lr.quay_ve(Vector2(px, pz), dt)
		if mu_cho <= 0:
			Lr.state = "san"
			play("roar", .9)
		Lr.sync()
		return
	if Lr.state == "choang":
		Lr.choang -= dt
		Lr.lean += (.42 - Lr.lean) * minf(1.0, dt * 5)
		if Lr.choang <= 0:
			Lr.state = "san"
			Lr.path = null
		Lr.sync()
		return
	var G: float = K["DN_GIUA"]
	var d_pl := Lr.dist_to(Vector2(px, pz))
	var p := phong_cua(px, pz)
	var pm := phong_cua(Lr.pos.x, Lr.pos.z)
	var ph = phong[p] if p >= 0 else null
	if ph != null and ph["dong"] and pm != p:
		var ngoai := Vector2(ph["sx"] * (G - 1.6), ph["zc"])
		if Lr.state == "dap" or Lr.di_toi(ngoai, dt, K["DN_MU_SPD"] * nk):
			Lr.state = "dap"
			Lr.quay_ve(Vector2(ph["sx"] * G, ph["zc"]), dt)
			dap_tick(ph, dt, px, pz)
		else:
			Lr.state = "san"
	else:
		if Lr.state == "dap":
			Lr.state = "san"
			Lr.path = null
		for q in phong:
			if not q["dong"]:
				q["dap"] = 0.0
		if d_pl > 1.45:
			Lr.di_toi(Vector2(px, pz), dt, (K["DN_MU_SPD_XA"] if d_pl > 14 else K["DN_MU_SPD"]) * nk)
		else:
			Lr.quay_ve(Vector2(px, pz), dt)
	Lr.lean += ((-.13 if Lr.dang_di else 0.0) - Lr.lean) * minf(1.0, dt * 4)
	Lr.buoc_cd -= dt
	var d_minh := Lr.dist_to(Vector2(pos.x, pos.z))
	if Lr.dang_di and Lr.buoc_cd <= 0 and d_minh < 14:
		Lr.buoc_cd = .5
		play("step", maxf(.12, .7 - d_minh / 20))
	if la_ban:
		if d_pl < K["DN_MU_DAM_R"] and dam_ban_cd <= 0 and Lr.state == "san":
			dam_ban_cd = K["DN_MU_DAM_CD"]
			Mang.gui("dam")                # quai danh trung nguoi kia
	elif d_pl < K["DN_MU_DAM_R"] and dam_cd <= 0 and Lr.state == "san" \
			and thay_xuyen(Vector3(Lr.pos.x, 2.5, Lr.pos.z), Vector2(px, pz)):
		bi_dam()
	Lr.sync()


func dap_tick(ph: Dictionary, dt: float, px: float, pz: float) -> void:
	ph["dap"] += dt
	dap_cd -= dt
	if dap_cd <= 0:
		dap_cd = .8
		var gan := Vector2(px - ph["sx"] * K["DN_GIUA"], pz - ph["zc"]).length()
		play("dap", maxf(.35, 1.0 - gan / 16))
		shake = maxf(shake, .016 if gan < 6 else .006)
		ph["rung"] = .25
	var la_xac: bool = p_xac != null and phong.find(ph) == int(p_xac)
	if la_xac:
		if inv["sg"] and ph["dap"] > .9:
			cua_vo(ph, true)
	elif ph["dap"] > K["DN_CUA_VO_LAU"]:
		cua_vo(ph, false)


func bi_dam(ly_do := "Xúc tu của nó xuyên qua người. Không đứng dậy nổi nữa.") -> void:
	dam_cd = K["DN_MU_DAM_CD"]
	hp = maxf(0.0, hp - K["DN_MU_DAM"] * (MANG_DAM if Mang.on else 1.0))
	red = maxf(red, .55)
	shake = maxf(shake, .03)
	hp_lac = .45
	xt_dam = 0.0
	play("dam", 1.0)
	if hp <= 0:
		die(ly_do)


func xt_dam_tick(dt: float) -> void:
	if xt_dam < 0:
		return
	xt_dam += dt
	var tt := xt_dam
	var S := vai_quai()
	var T := eye_pos() - Vector3(0, .55, 0)
	T = T + (S - T) / maxf(.1, (S - T).length()) * .35
	var k := minf(1.0, tt / .12) if tt < .12 else maxf(0.0, 1.0 - (tt - .12) / .28)
	if tt >= .4:
		xt_dam = -1.0
		xt_an()
		return
	xt_dat(S, S + (T - S) * k)


# ------------------------------------------------------------ sung, shotgun
func nap_dan() -> bool:
	if nap > 0 or not inv["gun"]:
		return false
	if inv["ammo"] >= K["DN_BANG"]:
		toast("Băng đạn đã đầy.")
		return false
	if du_tru() <= 0:
		toast("Không còn viên nào để nạp.")
		return false
	nap = K["DN_NAP_LAU"]
	nap_i = 0
	return true


func nap_xong() -> void:
	nap = 0.0
	var can: int = int(K["DN_BANG"]) - int(inv["ammo"])
	while inv["le"] < can and inv["box"] > 0:
		inv["box"] -= 1
		inv["le"] += int(K["DN_BANG"])
	var lay: int = mini(can, inv["le"])
	inv["le"] -= lay
	inv["ammo"] += lay
	toast("Nạp xong. %d viên trong băng." % inv["ammo"])


func shoot() -> void:
	if nap > 0:
		return
	if inv["ammo"] <= 0:
		if du_tru() > 0:
			toast("Hết băng. Đang nạp…")
			nap_dan()
		else:
			toast("Hết đạn.")
		return
	inv["ammo"] -= 1
	recoil = 1.0
	muzzle = .075
	flash = maxf(flash, .18)
	play("hit", .45)
	chop_ai = "sung"
	if not lord_chet and phase == "PLAY":
		var p = ban_trung()
		if p != null:
			tia_ban(p)
			an_dan(false)


func nap_sg() -> bool:
	if sg_nap_t > 0 or not inv["sg"]:
		return false
	if inv["sg_nap"] >= K["DN_SG_BANG"]:
		toast("Hai nòng đã đầy.")
		return false
	if inv["sg_du"] <= 0:
		toast("Hết đạn shotgun.")
		return false
	sg_nap_t = K["DN_SG_NAP"]
	sg_nap_i = 0
	return true


func nap_sg_xong() -> void:
	sg_nap_t = 0.0
	var lay: int = mini(int(K["DN_SG_BANG"]) - int(inv["sg_nap"]), int(inv["sg_du"]))
	inv["sg_du"] -= lay
	inv["sg_nap"] += lay


func ban_trung(them_r := 0.0, tam := 22.0):
	if lord.state == "chet" or not lord.body.visible:
		return null
	var e := eye_pos()
	var f := forward()
	for hr in [[2.9, .55], [2.1, .80], [1.2, .70]]:
		var v := Vector3(lord.pos.x, hr[0], lord.pos.z) - e
		var d := v.length()
		if d < .3 or d > tam:
			continue
		var goc := acos(clampf(v.dot(f) / d, -1.0, 1.0))
		if goc < atan((hr[1] + them_r) / d) and thay_xuyen(e, Vector2(lord.pos.x, lord.pos.z)):
			return e + f * maxf(.4, d - .7)
	return null


func tia_ban(p: Vector3) -> void:
	N["tia_nd"].pos = p
	N["tia_nd"].Rm = rot_y(yaw) * randf_range(.8, 1.3)
	N["tia_nd"].visible = true
	tia_t = .09


func an_dan(manh_: bool) -> void:
	if lord_rieng():                      # quai that o may chu phong: bao trung dan
		Mang.gui("an_dan", {"manh": manh_})
		play("cong", 1.0 if manh_ else .75)
		return
	var e2 := []
	lord.shot(e2, manh_)
	for e in e2:
		play(e[0], e[1])


func ban_sg() -> void:
	if sg_nap_t > 0:
		return
	if inv["sg_nap"] <= 0:
		if inv["sg_du"] > 0:
			nap_sg()
		else:
			toast("Hết đạn shotgun.")
		return
	inv["sg_nap"] -= 1
	chop_ai = "sg"
	recoil = 1.7
	muzzle = .09
	flash = maxf(flash, .32)
	shake = maxf(shake, .028)
	play("shotgun", 1.0)
	var p = ban_trung(.45, 16.0)
	if p != null:
		tia_ban(p)
		an_dan(true)


# ------------------------------------------------------------ nhat ki, go chu, ban
func mo_nhat_ki() -> void:
	phase = "NHATKI"
	nk_i = 0
	nk_hien = 0
	nk_lat = 0.0
	nk_mo = 0.0
	nk_gan = false
	prompt = ""
	objective = ""
	W["nhat_ki"].visible = false
	set_lamp(W["den_nk"], 0.0)
	xt_an()
	xt_dam = -1.0
	play("lat", 1.0)


func nhat_ki_tick(dt: float) -> void:
	nk_mo = minf(1.0, nk_mo + dt * 3.0)
	ngoanh(Vector3(pos.x + 6.0, .2, pos.z), dt, 5.0)
	pitch += (-.85 - pitch) * minf(1.0, dt * 6)
	if nk_lat > 0:
		nk_lat = maxf(0.0, nk_lat - dt / .32)
		if nk_lat < .5:
			nk_hien = nk_i
		return
	if (co_phim("shoot") or co_phim("interact")) and nk_mo >= 1.0:
		if nk_i + 1 >= K["DN_NK_TRANG"].size():
			gap_nhat_ki()
		else:
			nk_i += 1
			nk_lat = 1.0
			play("lat", 1.0)


func gap_nhat_ki() -> void:
	phase = "GAP"
	gap_t = 0.0
	play("lat", 1.0)
	yaw = -PI / 2
	lord.pos = Vector3(pos.x + K["DN_GO_XA"], 0.0, pos.z)
	lord.yaw = atan2(pos.x - lord.pos.x, pos.z - lord.pos.z)
	lord.state = "im"
	lord.kinh_di = true
	lord.path = null
	lord.lean = 0.0
	lord.sync()


func gap_tick(dt: float) -> void:
	gap_t += dt
	var tt := gap_t
	nk_mo = maxf(0.0, nk_mo - dt * 2.5)
	lord.sway += dt
	if tt > .5:
		ngoanh(dau_quai(), dt, 1.6)
	if tt > .9 and mot_lan("thay"):
		play("roar", .9)
		shake = maxf(shake, .02)
	if tt > 2.4:
		phase = "GO"
		go_chu = true
		go_txt = ""
		go_focus = true
		lord.state = "san"
		mo_o_go()
	lord.sync()


var _go_vao := ""
var _go_xoa := 0
var _go_enter := false
var _o_go: LineEdit = null


func mo_o_go() -> void:
	# o nhap chu (an): ban phim may tinh va ban phim dien thoai deu go vao day
	_o_go = LineEdit.new()
	_o_go.max_length = 28
	_o_go.modulate = Color(1, 1, 1, 0)
	_o_go.position = Vector2(get_viewport().get_visible_rect().size.x * .3, get_viewport().get_visible_rect().size.y * .6)
	_o_go.size = Vector2(300, 40)
	hud.get_parent().add_child(_o_go)
	_o_go.text_changed.connect(func(tx: String) -> void: go_txt = tx)
	_o_go.text_submitted.connect(func(_tx: String) -> void: _go_enter = true)
	if "keep_editing_on_text_submit" in _o_go:
		_o_go.set("keep_editing_on_text_submit", true)
	_o_go.grab_focus()
	if _o_go.has_method("edit"):
		_o_go.call("edit")


func dong_o_go() -> void:
	if _o_go != null:
		_o_go.queue_free()
		_o_go = null


static func chu_chuan(s: String) -> String:
	# bo dau, bo khoang trang, chu thuong: 'Yêu em' -> 'yeuem' (dn_chu_chuan ben Python)
	var tu := "àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ"
	var ra := "aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd"
	s = s.to_lower()
	var o := ""
	for c in s:
		var i := tu.find(c)
		if i >= 0:
			c = ra[i]
		if (c >= "a" and c <= "z") or (c >= "0" and c <= "9"):
			o += c
	return o


func dung_chu(s: String) -> bool:
	var n := chu_chuan(s)
	if n == "yeuem":
		return true
	var hc := HashingContext.new()
	hc.start(HashingContext.HASH_SHA256)
	hc.update(n.to_utf8_buffer())
	return hc.finish().hex_encode() == K["DN_GO_MA"]


func go_tick(dt: float) -> void:
	var Lr := lord
	Lr.sway += dt
	Lr.dang_di = false
	var px := pos.x
	var pz := pos.z
	dam_cd = maxf(0.0, dam_cd - dt)
	var d := Lr.dist_to(Vector2(px, pz))
	if d > 1.5:
		var dx := px - Lr.pos.x
		var dz := pz - Lr.pos.z
		Lr.pos.x += dx / d * K["DN_GO_SPD"] * dt
		Lr.pos.z += dz / d * K["DN_GO_SPD"] * dt
		Lr.dang_di = true
	Lr.quay_ve(Vector2(px, pz), dt)
	if d < K["DN_MU_DAM_R"] and not chet_han:     # dang 2: lai gan la chet luon
		red = 1.0
		shake = maxf(shake, .05)
		xt_dam = 0.0
		play("dam", 1.0)
		hp = 0.0
		dong_o_go()
		die("Nó ôm chặt lấy mình. Xúc tu xuyên qua ngực.")
		Lr.sync()
		return
	ngoanh(dau_quai(), dt, 2.0)
	go_sai = maxf(0.0, go_sai - dt)
	go_nhay = maxf(0.0, go_nhay - dt)
	go_focus = true
	if _o_go != null and not _o_go.has_focus():
		_o_go.grab_focus()
	if _o_go != null and dien_thoai and _o_go.has_method("is_editing") and not _o_go.call("is_editing") \
			and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_o_go.call("edit")                      # cham man hinh: mo lai ban phim
	if _go_vao != "":
		go_txt = (go_txt + _go_vao).left(28)
		if _o_go != null:
			_o_go.text = go_txt
	if _go_enter:
		if go_txt.strip_edges() != "":
			if dung_chu(go_txt):
				bat_dau_ban()
			else:
				go_sai = .55
				go_txt = ""
				# dien thoai: Enter lam o go thoi soan thao, ban phim dong lai va khong tu mo nua
				# -> tao lai o moi (giong lan dau) de ban phim hien len lai
				dong_o_go()
				mo_o_go.call_deferred()
	_go_vao = ""
	_go_xoa = 0
	_go_enter = false
	Lr.sync()


func bat_dau_ban() -> void:
	phase = "BAN"
	ban_t = 0.0
	go_chu = false
	go_focus = false
	dong_o_go()
	lord.state = "im"
	lord.dang_di = false
	if hR != "shotgun":
		if hR != null and hL == null:
			hL = hR
		hR = "shotgun"
	inv["sg"] = true
	inv["sg_nap"] = 0
	sg_nap_t = K["DN_SG_NAP"]
	sg_nap_i = 0


func ban_tick(dt: float) -> void:
	ban_t += dt
	var tt := ban_t
	var Lr := lord
	var Hd := dau_quai()
	var SNT: Array = K["DN_SG_NAP_TIENG"]
	if tt < 3.1:
		ngoanh(Hd, dt, 2.5 if tt < 2.0 else 6.0)
	if sg_nap_t > 0:
		sg_nap_t = maxf(0.0, sg_nap_t - dt)
		while sg_nap_i < SNT.size() and 1.0 - sg_nap_t / K["DN_SG_NAP"] >= SNT[sg_nap_i][0]:
			play(SNT[sg_nap_i][1], .9)
			sg_nap_i += 1
		if sg_nap_t <= 0:
			inv["sg_nap"] = K["DN_SG_BANG"]
	if tt >= 3.1 and mot_lan("no_dau"):
		inv["sg_nap"] -= 1
		chop_ai = "sg"
		recoil = 1.8
		muzzle = .10
		flash = 1.0
		shake = .06
		play("shotgun", 1.0)
		play("toe", 1.0)
		play("dam", 1.0)
		Lr.mat_dau = true
		var hp_: Vector3 = Lr.head.pos + Vector3(0, .15, 0)
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		for i in 70:
			var a := randf_range(0, 6.3)
			var tc := randf_range(1.5, 6.5)
			var v := Vector3(cos(a) * tc * .6 + fx * randf_range(1, 4), randf_range(.5, 5.5),
					sin(a) * tc * .6 + fz * randf_range(1, 4))
			var nd := c3.nhan_ban("mau_giot")
			nd.visible = true
			nd.zone = "den"
			nd.pos = hp_ + Vector3(randf_range(-.2, .2), randf_range(-.2, .2), randf_range(-.2, .2))
			giot.append({"nd": nd, "v": v, "nam": false})
		var r := RandomNumberGenerator.new()
		r.seed = 3
		for i in 9:
			mau_2d.append([r.randf_range(.15, .85), r.randf_range(.1, .7), r.randf_range(.012, .05), total])
	if 3.1 < tt and tt < 4.4:
		Lr.sway += dt * 6 * (1 if int(tt * 9) % 2 else -1)
	if tt >= 4.4:
		Lr.nga = minf(1.0, (tt - 4.4) / 1.3)
		if Lr.nga >= 1.0 and mot_lan("nga_xuong"):
			play("go", .7)
			shake = maxf(shake, .025)
	Lr.sync()
	if tt >= 6.2:
		bat_dau_chia()


# ------------------------------------------------------------ chia khoa, dom lua
func bat_dau_chia() -> void:
	phase = "CHIA"
	chia_t = 0.0
	lord_chet = true
	objective = ""
	var fx := sin(lord.yaw)
	var fz := cos(lord.yaw)
	lua_o = Vector3(lord.pos.x - fx * 1.6, K["DN_LUA_CAO"], lord.pos.z - fz * 1.6)
	chia_goc = Vector3(lord.pos.x - fx * 1.5, .55, lord.pos.z - fz * 1.5)
	chia_roi = null
	chia_v = 0.0


func chia_dich() -> Vector3:
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	return Vector3(pos.x + fx * 1.15, 1.10, pos.z + fz * 1.15)


func chia_tick(dt: float) -> void:
	chia_t += dt
	var tt := chia_t
	var S := chia_goc
	var T := chia_dich()
	var kn: NutP = N["khoa_nd"]
	if tt < 1.5:
		ngoanh(S, dt, 2.0)
	if 1.5 <= tt and tt < 5.0:
		var k := sm((tt - 1.5) / 1.5)
		var tip := S + (T - S) * k
		if k >= 1:
			tip += Vector3(0, .04 * sin(total * 3), 0)
		xt_dat(S, tip)
		kn.visible = k > .05
		kn.pos = tip + Vector3(0, -.05, 0)
		kn.Rm = rot_y(yaw + PI / 2) * rot_x(.3)
		ngoanh(tip * .6 + S * .4 if tt < 3.0 else tip, dt, 2.5)
		if mot_lan("xt_chia"):
			play("growl", .5)
	if tt >= 5.0:
		if chia_roi == null:
			chia_roi = kn.pos
			chia_v = 0.0
		if kn.pos.y > .03:
			chia_v -= 9.8 * dt
			kn.pos.y = maxf(.03, kn.pos.y + chia_v * dt)
			if kn.pos.y <= .03:
				play("gat", .8)
				kn.Rm = rot_y(yaw + 1.1)
		var k := 1.0 - sm((tt - 5.0) / 1.0)
		if k > .02:
			xt_dat(S, S + (chia_roi - S) * k)
		else:
			xt_an()
	if tt >= 6.0:
		if mot_lan("tan_quai"):
			play("rumble", .7)
		if int(tt * 5) != int((tt - dt) * 5) and tt < 8.0:
			them_bui(S + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), 2, .8, .7)
		var k := (tt - 6.0) / 1.6
		for nd in lord.nodes:
			if nd == lord.shadow:
				continue
			nd.visible = randf() > k
		if tt >= 7.6 and mot_lan("ra_lua"):
			lord.hide()
			lord.state = "chet"
			flash = .8
			play("holy", .9)
			them_bui(S, 6, 1.2, .8)
			N["lua_nd"].visible = true
			lua_k = 0.0
	if N["lua_nd"].visible:
		ngoanh(lua_o, dt, 2.0)
	elif tt >= 5.6:
		ngoanh(S + Vector3(0, .5, 0), dt, 2.0)
	if tt >= 9.0:
		phase = "LUA"
		khoa_dat = true
		luu_moc("C")
		objective = obj_text()


func lua_tick(dt: float) -> void:
	if not N["lua_nd"].visible:
		L["lua_light"]["it"] = 0.0
		return
	lua_k = minf(1.0, lua_k + dt * .8)
	var k := lua_k * (1 + .12 * sin(total * 11) + .07 * sin(total * 23))
	var p := lua_o + Vector3(0, .06 * sin(total * 1.7), 0)
	N["lua_nd"].pos = p
	N["lua_nd"].Rm = rot_y(total * 1.3) * k
	L["lua_light"]["pos"] = p
	L["lua_light"]["it"] = 1.5 * lua_k * (1 + .15 * sin(total * 13))


func nhat_chia() -> void:
	khoa_dat = false
	N["khoa_nd"].visible = false
	inv["khoa_den"] = true
	play("chime", .7)
	toast("Chìa khoá cổng.")
	objective = obj_text()


func cong_loi() -> void:
	loi_cong = true
	loi_t = 0.0
	play("gat", 1.0)
	# (Khoi) chi bao loi, khong rung man hinh / khong nhay den do
	toast("LỖI. Cánh cổng không nhận chìa.", 3.2)
	objective = obj_text()


func cham_lua() -> void:
	phase = "CHAM"
	cham_t = 0.0
	objective = ""
	prompt = ""


func cham_tick(dt: float) -> void:
	cham_t += dt
	var tt := cham_t
	ngoanh(lua_o, dt, 3.0)
	var nd: NutP = N["tayR"]
	nd.visible = true
	var k := sm(tt / 1.1)
	var R := Rcam()
	nd.Rm = R
	nd.pos = eye_pos() + R * Vector3(0, -.10 + .08 * k, .12 - .26 * k)
	if tt >= 1.0 and mot_lan("cham"):
		play("holy", 1.0)
		play("rumble", .5)
	if tt >= 1.0:
		white = minf(1.0, (tt - 1.0) / .6)
	if tt >= 1.7:
		nd.visible = false
		N["lua_nd"].visible = false
		L["lua_light"]["it"] = 0.0
		white = 0.0
		phase = "KIUC"
		ku = KiUc.new(self)


# ------------------------------------------------------------ tinh day, bo xuong, da cong
func tinh_day() -> void:
	if ku != null:
		ku.bo()
	ku = null
	khu = c3
	c3.visible = true
	am.vong("kiuc", 0.0)
	da_xem = true
	phase = "TINH"
	tinh_t = 0.0
	fade = 1.0
	eyelid = 1.0
	var x := lua_o.x
	var z := lua_o.z
	pos = Vector3(x, 0, z)
	eye_h = .22
	yaw = atan2(-(0.0 - x), -(K["DN_EXIT_Z"] - z))
	var rx := cos(yaw)
	var rz := -sin(yaw)
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	skel_root = Vector3(x + rx * 1.15 + fx * .40, 0.0, z + rz * 1.15 + fz * .40)
	skel_goc = skel_root
	skel_lui = Vector3(rx * .45, 0.0, rz * .45)
	note = ""
	skel_yaw = atan2(x - skel_root.x, z - skel_root.z)
	skel_gone = false
	for nd in skel_nodes():
		nd.visible = true
		nd.zone = "den"
	L["holy_light"]["it"] = .55
	if inv["sg"]:
		hR = "shotgun"
	skel_nghieng = .50
	skel_tu_the(skel_nghieng)
	ngoanh(sk_skull.pos, 1.0, 1.0)
	objective = ""


func skel_tu_the(nghieng := 0.0, tay_r = null, chan_r = null, buoc := 0.0) -> void:
	var Rr := rot_y(skel_yaw) * rot_x(nghieng)
	var root := skel_root
	var sw := sin(skel_step) * .42 * buoc
	for bid in skel:
		var nd: NutP = skel[bid]
		var sk: Array = K["NG_SKEL"][bid]
		var Rd := rot_y(sk[1]) * rot_x(sk[2])
		var o := a3(sk[0])
		var Rj = null
		var pv = null
		if bid == "armR" and tay_r != null:
			Rj = tay_r
			pv = k3("DN_SK_VAI_R")
		elif bid == "legR" and chan_r != null:
			Rj = chan_r
			pv = k3("DN_SK_HONG_R")
		elif buoc != 0.0 and bid in ["legL", "legR", "armL", "armR"]:
			var s := 1.0 if bid in ["legL", "armR"] else -1.0
			Rj = rot_x(s * sw)
			pv = k3({"legL": "DN_SK_HONG_L", "legR": "DN_SK_HONG_R", "armL": "DN_SK_VAI_L",
					"armR": "DN_SK_VAI_R"}[bid])
		if Rj == null:
			nd.Rm = Rr * Rd
			nd.pos = root + Rr * o
		else:
			nd.Rm = Rr * Rj * Rd
			nd.pos = root + Rr * (pv + Rj * (o - pv))
		if buoc != 0.0:
			nd.pos.y += absf(sin(skel_step)) * .03
	var p := root + Rr * a3(K["NG_SKULL_ON"])
	sk_skull.pos = p
	sk_skull.Rm = Rr
	var kt := minf(1.0, talk / 0.30) if talk > 0 else 0.0
	sk_jaw.pos = p + Rr * Vector3(0, -.064, 0)
	sk_jaw.Rm = Rr * rot_x(.26 * kt * absf(sin(total * 12.0)))
	sk_neck.pos = root + Rr * a3(K["NG_NECK_AT"])
	sk_neck.Rm = Rr
	L["holy_light"]["pos"] = Vector3(root.x, 1.30, root.z)


func skel_tay(dich: Vector3) -> Basis:
	var Rr := rot_y(skel_yaw) * rot_x(skel_nghieng)
	var vai := skel_root + Rr * k3("DN_SK_VAI_R")
	var d := Rr.transposed() * (dich - vai)
	d = d / maxf(1e-4, d.length())
	return huong_toi(d) * rot_x(PI / 2)


func skel_ban_tay(Rj: Basis) -> Vector3:
	var Rr := rot_y(skel_yaw) * rot_x(skel_nghieng)
	var pv := k3("DN_SK_VAI_R")
	return skel_root + Rr * (pv + Rj * Vector3(0, -.62, 0))


func tinh_tick(dt: float) -> void:
	tinh_t += dt
	var tt := tinh_t
	fade = maxf(0.0, 1.0 - tt / 1.2)
	eyelid = maxf(0.0, 1.0 - tt / 1.0) if tt < 1.3 else .8 * maxf(0.0, 1.0 - absf(tt - 1.42) / .12)
	var tay = null
	if dlg == null and ngoi_t == null:
		if 1.3 <= tt and tt < 3.0:
			var gio: float
			var quet: float
			if tt < 2.1:
				var u := (tt - 1.3) / .8
				gio = sm(u / .45)
				quet = .85 - 1.5 * sm((u - .45) / .25)
			else:
				var u := (tt - 2.1) / .9
				gio = 1.0 - sm((u - .7) / .3)
				quet = -.65 + 1.5 * sm((u - .25) / .25)
			tay = rot_y(quet) * rot_x(-1.25 * gio)
			if tt >= 1.62 and mot_lan("tat1"):
				tat_mat(.32)
			if tt >= 2.42 and mot_lan("tat2"):
				tat_mat(-.36)
		if tt >= 3.1 and mot_lan("hoi_ngu"):
			start_dialog([["Bộ Xương", "Mày mệt quá ngủ quên à, hay say mê nhan sắc con mụ đó?"]], tinh_ngoi)
	if dlg != null and (co_phim("interact") or co_phim("shoot")):
		advance_dialog()
	if ngoi_t != null:
		ngoi_t += dt
		var k := sm(ngoi_t / 2.4)
		skel_nghieng = .50 * (1 - k)
		skel_root = skel_goc + skel_lui * k
		eye_h = .22 + (K["DN_EYE_STAND"] - .22) * sm((ngoi_t - .3) / 2.2)
		if ngoi_t >= 2.6 and mot_lan("doc_thoai"):
			start_dialog([["", "Thì ra chúng có liên quan tới nhau."]], bat_dau_di)
	skel_tu_the(skel_nghieng, tay)
	if phase == "TINH":
		ngoanh(sk_skull.pos, dt, 4.0 if tt < 3.0 else 2.0)


func tat_mat(huong: float) -> void:
	yaw += huong
	shake = maxf(shake, .03)
	red = maxf(red, .18)
	play("tat", 1.0)


func tinh_ngoi() -> void:
	ngoi_t = 0.0


func bat_dau_di() -> void:
	ngoi_t = null
	phase = "DI"
	eye_h = K["DN_EYE_STAND"]
	skel_nghieng = 0.0
	skel_dich = []
	if khoa_dat:
		skel_dich.append(["chia", N["khoa_nd"].pos.x, N["khoa_nd"].pos.z])
	var sc := k2("DN_SK_CONG")
	skel_dich.append(["cong", sc.x, sc.y])
	skel_cam_chia = false
	skel_cui = 0.0
	objective = obj_text()


func skel_di_tick(dt: float, px: float, pz: float, da := true) -> void:
	var buoc := 0.0
	if not skel_dich.is_empty() and skel_dich[0][0] == "chia" and not khoa_dat:
		skel_dich.pop_front()
	if skel_cui > 0:
		skel_cui -= dt
		var k := sin(PI * clampf(1 - skel_cui / 1.2, 0.0, 1.0))
		skel_nghieng = .75 * k
		if skel_cui < .6 and khoa_dat:
			khoa_dat = false
			skel_cam_chia = true
			play("gat", .6)
	elif not skel_dich.is_empty():
		var ten: String = skel_dich[0][0]
		var dx: float = skel_dich[0][1] - skel_root.x
		var dz: float = skel_dich[0][2] - skel_root.z
		var d := Vector2(dx, dz).length()
		if d > .3:
			skel_root.x += dx / d * 1.7 * dt
			skel_root.z += dz / d * 1.7 * dt
			skel_step += dt * 3.8
			skel_yaw += quay(atan2(dx, dz) - skel_yaw) * minf(1.0, dt * 4.0)
			buoc = 1.0
		else:
			skel_dich.pop_front()
			if ten == "chia":
				skel_cui = 1.2
	else:
		skel_yaw += quay(atan2(px - skel_root.x, pz - skel_root.z) - skel_yaw) * minf(1.0, dt * 2.0)
	skel_tu_the(skel_nghieng, null, null, buoc)
	if skel_cam_chia and phase == "DI":
		N["khoa_nd"].visible = true
		N["khoa_nd"].pos = skel_ban_tay(Basis.IDENTITY)
	if da and skel_dich.is_empty() and skel_cui <= 0 and pz < K["DN_EXIT_Z"] + 4.4 and absf(px) < 4.0:
		bat_dau_da()


func bat_dau_da() -> void:
	phase = "DACONG"
	da_t = 0.0
	objective = ""
	prompt = ""


func mo_cua() -> void:
	if N.has("sang_ra"):
		N["sang_ra"].visible = true
	bo_hop(W["door_box"])
	play("rumble", .8)


func da_tick(dt: float) -> void:
	da_t += dt
	var tt := da_t
	var tay = null
	var chan = null
	var buoc := 0.0
	var nghieng := 0.0
	var sc := k2("DN_SK_CONG")
	var sz := sc.y
	var EZ: float = K["DN_EXIT_Z"]
	if tt < .8:
		skel_yaw += quay(PI - skel_yaw) * minf(1.0, dt * 5)
	if tt >= .4 and mot_lan("loi_a"):
		noi("Bộ Xương", "Lỗi à?", 1.6)
		talk = 1.0
	if 1.6 <= tt and tt < 2.3:
		skel_root.z = sz + .55 * sm((tt - 1.6) / .7)
		skel_step += dt * 4.0
		buoc = 1.0
	if 2.3 <= tt and tt < 3.2:
		var u := (tt - 2.3) / .9
		var ve := sm(u / .4) * (1 - sm((u - .6) / .4))
		chan = rot_x(-1.45 * ve)
		nghieng = -.18 * ve
		skel_root.z = sz + .55 - .55 * sm(u / .5)
		if u >= .42 and mot_lan("da_cong"):
			play("cong", 1.0)
			play("dap", .9)
			shake = maxf(shake, .05)
			them_bui(Vector3(0, .6, EZ + .7), 4, .8, .45)
			cua_rung = .5
	if tt >= 3.5 and mot_lan("loi_nay"):
		noi("Bộ Xương", "Lỗi này.", 1.8)
		talk = 1.0
	var kn: NutP = N["khoa_nd"]
	if 4.6 <= tt and tt < 6.4 and not skel_cam_chia:
		if mot_lan("xin_chia"):
			inv["khoa_den"] = false
			if hL == "khoa_den":
				hL = null
			if hR == "khoa_den":
				hR = null
		skel_yaw += quay(atan2(pos.x - skel_root.x, pos.z - skel_root.z) - skel_yaw) * minf(1.0, dt * 6)
		var ng := eye_pos() + forward() * .5 + Vector3(0, -.45, 0)
		var k := sm((tt - 4.8) / .6) * (1 - sm((tt - 5.6) / .6))
		var Rd := skel_tay(ng)
		tay = Rd if k > .5 else null
		kn.visible = true
		if tt < 5.4:
			kn.pos = ng
		else:
			kn.pos = skel_ban_tay(Basis.IDENTITY)
		if tt >= 5.4 and mot_lan("lay_chia"):
			skel_cam_chia = true
			play("gat", .7)
	elif 4.6 <= tt and tt < 6.4:
		inv["khoa_den"] = false
	if tt >= 6.4:
		skel_yaw += quay(PI - skel_yaw) * minf(1.0, dt * 6)
		var k := sm((tt - 6.6) / .7)
		var lo := k3("DN_CUA_KHOA")
		if k > .02 and tt < 8.0:
			tay = skel_tay(lo)
		if tt < 7.3:
			kn.visible = true
			kn.pos = skel_ban_tay(tay if tay != null else Basis.IDENTITY)
			kn.Rm = rot_y(PI / 2)
		elif mot_lan("tra_chia"):
			kn.pos = lo
			play("gat", 1.0)
			play("holy", 1.0)
			flash = .5
		if tt >= 7.6 and mot_lan("mo_cong"):
			kn.visible = false
			mo_cong = true
			mo_cua()
	skel_nghieng = nghieng
	skel_tu_the(nghieng, tay, chan, buoc)
	if cua_rung > 0:
		cua_rung = maxf(0.0, cua_rung - dt)
		N["cua_ra"].pos.z = EZ + sin(total * 60) * .03 * cua_rung
	ngoanh(Vector3(skel_root.x * .5, 1.5, (skel_root.z + EZ) / 2), dt, 2.0)
	if tt >= 8.2:
		phase = "OPEN"
		skel_dich = [["ben", -2.6, EZ + 2.4]]
		objective = obj_text()


# ------------------------------------------------------------ moc luu (chet thi lam lai tu day)
func bo_qua_tien_phong() -> void:
	phase = "PLAY"
	zone = "den"
	skel_gone = true
	for nd in skel_nodes():
		nd.visible = false
	L["holy_light"]["it"] = 0.0
	var sp := k2("DN_SPAWN")
	pos = Vector3(sp.x, 0, sp.y)
	N["cua_vao"].pos.y = 0.0


func ve_moc(snap: Dictionary) -> void:
	var moc = snap.get("moc")
	bo_qua_tien_phong()
	phase = "PLAY"
	cot_bat_do()
	cot_t = -1.0
	cot_vo(true)
	hp_hien = true
	hp = K["DN_HP"]
	hp_ve = hp
	var Lr := lord
	var G: float = K["DN_GIUA"]
	if moc == "B" and snap.get("p_xac") != null:
		var i := int(snap["p_xac"])
		dat_xac(i)
		var ph: Dictionary = phong[i]
		var sx: float = ph["sx"]
		var zc: float = ph["zc"]
		W["xac"].Rm = Basis.IDENTITY
		W["xac"].pos.x = xac_o.x + sx * .62
		xac_noi = true
		cua_vo(ph, true, true)
		pos = Vector3(sx * 18.2, 0.0, zc + 1.2)
		yaw = sx * PI / 2
		Lr.pos = Vector3(sx * (G - 2.4), 0.0, zc)
		hR = "shotgun"
		if inv["torch"]:
			hL = "den"
		hien_nhat_ki()
	else:
		var ng := k2("DN_NGA_O")
		var mh := k2("DN_MU_HOME")
		pos = Vector3(ng.x, 0.0, ng.y)
		yaw = atan2(-(mh.x - ng.x), -(mh.y - ng.y))
		Lr.pos = Vector3(mh.x, 0.0, mh.y)
	Lr.state = "dung"
	mu_cho = 1.4
	Lr.quay_ve(Vector2(pos.x, pos.z), 1.0, 1.0)
	Lr.sync()
	if moc == "C":
		if snap.get("p_xac") != null:
			var ph: Dictionary = phong[int(snap["p_xac"])]
			dat_xac(int(snap["p_xac"]))
			W["xac"].Rm = Basis.IDENTITY
			W["xac"].pos.x = xac_o.x + ph["sx"] * .62
			xac_noi = true
			cua_vo(ph, true, true)
		hR = "shotgun"
		Lr.hide()
		Lr.state = "chet"
		lord_chet = true
		hp_hien = false
		phase = "LUA"
		lua_o = Vector3(2.6, K["DN_LUA_CAO"], -41.3)
		N["lua_nd"].visible = true
		lua_k = 1.0
		khoa_dat = not inv["khoa_den"]
		N["khoa_nd"].visible = khoa_dat
		N["khoa_nd"].pos = Vector3(-.2, .03, -41.6)
		N["khoa_nd"].Rm = rot_y(1.1)
		pos = Vector3(-2.6, 0.0, -41.3)
		yaw = -PI / 2
	diem_luu = snap.duplicate(true)
	objective = obj_text()


func den_chung(dt: float) -> void:
	cot_tick(dt)
	vat_ly(dt)
	xt_dam_tick(dt)
	hp_lac = maxf(0.0, hp_lac - dt)
	hp_ve += (hp - hp_ve) * minf(1.0, dt * 2.2)
	if tia_t > 0:
		tia_t -= dt
		if tia_t <= 0:
			N["tia_nd"].visible = false


# ------------------------------------------------------------ muc tieu, tuong tac
func obj_text() -> String:
	if phase == "CAU":
		return "Cùng bộ xương đi hết con đường đỏ"
	if phase == "TIEN":
		return "Bước vào cánh cổng bên phải"
	if phase == "OPEN" or mo_cong:
		return "Bước qua cánh cổng"
	if phase in ["KEO", "NHATKI", "GAP", "GO", "BAN", "INTRO", "CHIA", "CHAM", "KIUC", "TINH", "DACONG"]:
		return ""
	if phase == "LUA":
		if khoa_dat:
			return "Nhặt chìa khoá"
		if not loi_cong:
			return "Mở cánh cổng sau cái ghế"
		return "Chạm vào đốm lửa"
	if phase == "DI":
		return "Đi tới cánh cổng cùng bộ xương"
	if inv["sg"]:
		return "Ra đường sau cái ghế của nó"
	if sg_san:
		return "Nhặt khẩu shotgun"
	if p_xac != null and not xac_noi and phong[p_xac]["dong"]:
		return "Lại gần cái xác"
	if xac_noi:
		return ""
	var p := phong_cua(pos.x, pos.z)
	if p >= 0 and not phong[p]["vo"]:
		return "" if phong[p]["dong"] else "Kéo cần gạt cạnh cửa để đóng cửa lại"
	return "Chạy vào một gian phòng, kéo cần gạt đóng cửa lại"


func ngam(x: float, y: float, z: float, cos_min: float, tam: float) -> bool:
	var v := Vector3(x, y, z) - eye_pos()
	var d := v.length()
	return d > .05 and d < tam and v.dot(forward()) / d >= cos_min


func interact(pressed: bool) -> void:
	prompt = ""
	var px := pos.x
	var pz := pos.z
	if phase == "TIEN":
		var ct := k2("DN_CONG_TA")
		if skel_gone and Vector2(px - ct.x, pz - ct.y).length() < 2.2:
			prompt = "[E]  Bước vào cổng"
			if pressed:
				vao_den()
		return
	nk_gan = false
	if phase == "LUA" and dlg == null:
		if Vector2(px - lua_o.x, pz - lua_o.z).length() < 2.0 and ngam(lua_o.x, lua_o.y, lua_o.z, .80, 2.6):
			prompt = "[E]  Chạm vào đốm lửa"
			nk_gan = true
			if pressed:
				cham_lua()
			return
		if khoa_dat:
			var kp: Vector3 = N["khoa_nd"].pos
			if Vector2(px - kp.x, pz - kp.z).length() < 2.0 and ngam(kp.x, .05, kp.z, .78, 2.6):
				prompt = "[E]  Nhặt chìa khoá"
				if pressed:
					nhat_chia()
				return
		var EZ: float = K["DN_EXIT_Z"]
		if pz < EZ + 3.2 and absf(px) < 3.0 and ngam(0, 1.4, EZ, .5, 4.0):
			if inv["khoa_den"]:
				prompt = "[E]  Tra chìa khoá"
				if pressed:
					cong_loi()
			else:
				prompt = "Cổng khoá chặt"
			return
		return
	if not (phase in ["PLAY", "OPEN"]) or dlg != null:
		return
	if sg_san:
		var gp: Vector3 = W["sg_dat"].pos
		if Vector2(px - gp.x, pz - gp.z).length() < 3.0 and ngam(gp.x, .05, gp.z, .80, 3.5):
			prompt = "[E]  Nhặt khẩu shotgun"
			if pressed:
				nhat_sg()
			return
	if phase == "PLAY" and W["nhat_ki"].visible:
		var nk := k2("DN_NHAT_KI")
		if Vector2(px - nk.x, pz - nk.y).length() < 2.4 and ngam(nk.x, .05, nk.y, .78, 2.9):
			prompt = "[E] / chuột  Mở cuốn nhật ký"
			nk_gan = true
			if pressed:
				mo_nhat_ki()
			return
	var G: float = K["DN_GIUA"]
	for ph in phong:
		var sx: float = ph["sx"]
		var lx := sx * (G + .40)
		var lz: float = ph["zc"] + 2.4
		if sx * px > G + .1 and Vector2(px - lx, pz - lz).length() < 2.2 and ngam(lx, 1.35, lz, .76, 2.6):
			if ph["vo"]:
				prompt = "Cần gạt kẹt cứng — cửa vỡ rồi"
			else:
				prompt = "[E]  Kéo cần gạt"
				if pressed:
					gat_can(ph)
			return


func skel_di() -> void:
	skel_walk = true
	play("holy", .6)


func skel_bien() -> void:
	for nd in skel_nodes():
		nd.visible = false
	skel_gone = true
	skel_walk = false
	L["holy_light"]["it"] = 0.0
	flash = .7
	play("holy", 1.0)
	set_lamp(L["den_cong_xuong"], 0.0)
	set_lamp(L["den_cong_ta"], 2.10)
	objective = obj_text()


# ------------------------------------------------------------ cap nhat
func update(dt: float) -> void:
	dt = minf(dt, 0.05)
	events = []
	total += dt
	if chet_han:
		chet_t -= dt
		red = maxf(.35, red)
		if chet_t <= 0 and xong == "":
			Luu.snap = snapshot()
			xong = "chet"
		return
	talk = maxf(0.0, talk - dt)
	t += dt
	var px := pos.x
	var pz := pos.z
	var TZ1: float = K["DN_TI_Z1"]
	if phase == "CAU":
		fade = maxf(0.0, 1.0 - t / 1.6)
		objective = "Cùng bộ xương đi hết con đường đỏ"
		var muc_z := minf(skel_root.z, pos.z - 1.3)
		var dz := muc_z - skel_root.z
		if dz < -.05:
			skel_root.z += maxf(dz, -2.3 * dt)
			skel_root.x += (-1.0 - skel_root.x) * minf(1.0, dt * 2)
			skel_walk = true
			skel_step += dt * 3.8
			skel_yaw = PI
		else:
			skel_walk = false
		sync_skeleton(dt)
		if pos.z < TZ1 - .3:
			skel_theo = false
			skel_walk = false
			white = .9
			play("holy", .8)
			var ts := k2("DN_TI_SPAWN")
			pos = Vector3(ts.x, 0, ts.y)
			yaw = 0.0
			pitch = -.04
			var ss := k2("DN_SKEL_STAND")
			skel_root = Vector3(ss.x, 0, ss.y)
			skel_yaw = PI
			N["cong_den_tu"].dat_em(0.0)
			solid(-1.8, 1.8, TZ1 - .2, TZ1 + .4, 5.0, false)
			phase = "INTRO"
			t = 3.3
			objective = ""
	if phase == "INTRO":
		if t > 3.4:
			phase = "TIEN"
			doc_bang = 0.0
	if phase == "TIEN" and doc_bang != null:
		doc_bang += dt
		if doc_bang > 2.4:
			var want := atan2(pos.x - skel_root.x, pos.z - skel_root.z)
			var dy := quay(want - skel_yaw)
			skel_yaw += dy * minf(1.0, dt * 2.4)
			if absf(dy) < .06 and doc_bang > 3.4:
				doc_bang = null
				start_dialog([
					["Bộ Xương", "Bên đây là cánh cổng dẫn đến một nơi có cả ngàn con thây ma."],
					["Bộ Xương", "Đối với một thằng 71 phép thần thông như ta thì dễ như ăn kẹo ấy mà."],
				], skel_di)
	if not (phase in ["INTRO", "CAU"]):
		fade = maxf(0.0, fade - dt * 1.2)
	white = maxf(0.0, white - dt * 0.55)
	if phase == "END":
		white = minf(1.0, white + dt * (.5 + .55))
		if white >= 1.0 and xong == "":
			var mang := inv.duplicate()
			mang["torch_batt"] = torch_batt
			am.vong("cang", 0.0)
			het_cua("pet", mang)
		return
	if phase == "KIUC":
		ku.tick(dt)
		if ku.xong:
			tinh_day()
		return
	if phase in ["KEO", "NHATKI", "GAP", "GO", "BAN", "CHIA", "CHAM", "TINH", "DACONG"]:
		nhip_nhai()
		match phase:
			"CHIA":
				chia_tick(dt)
				lua_tick(dt)
			"CHAM":
				cham_tick(dt)
				lua_tick(dt)
			"TINH":
				tinh_tick(dt)
			"DACONG":
				da_tick(dt)
			"KEO":
				if km_t < 1.5:
					look(inp["look"])
				keo_tick(dt)
			"NHATKI":
				nhat_ki_tick(dt)
			"GAP":
				gap_tick(dt)
			"GO":
				go_tick(dt)
			_:
				ban_tick(dt)
				recoil = maxf(0.0, recoil - dt * 4.0)
				muzzle = maxf(0.0, muzzle - dt)
		den_chung(dt)
		cuoi_khung(dt)
		return
	if phase == "TIEN":
		if skel_walk:
			var cx := k2("DN_CONG_XUONG")
			if Vector2(skel_root.x - cx.x, skel_root.z - cx.y).length() < .45 and not skel_gone:
				skel_bien()
		if (dlg != null or skel_walk) and not skel_gone:
			ngoanh(Vector3(skel_root.x, 1.55, skel_root.z), dt, 1.8)
		sync_skeleton(dt)
	if mo_cong:
		door_y = maxf(-8.6, door_y - dt * 1.8)
		N["cua_ra"].pos.y = door_y
		L["exit_light"]["it"] = minf(2.6, L["exit_light"]["it"] + dt * .9)
	if nhin_xac and p_xac != null:
		ngoanh(W["xac"].pos + Vector3(0, .25, 0), dt, 3.0)
	locked = dlg != null or phase in ["INTRO", "END"] or (phase == "CAU" and t < 1.0)
	if not locked:
		look(inp["look"])
	nhip_nhai()
	if dlg != null:
		if co_phim("interact") or co_phim("shoot"):
			advance_dialog()
	di_chuyen(dt, locked)
	px = pos.x
	pz = pos.z
	if not locked:
		if co_phim("swap"):
			var tmp = hL
			hL = hR
			hR = tmp
		if inp.get("slot"):
			doi_tay("R", 0, int(inp["slot"]))
		elif inp.get("scroll"):
			doi_tay("R", 1 if inp["scroll"] > 0 else -1)
		if co_phim("hand_l"):
			doi_tay("L", 1)
	recoil = maxf(0.0, recoil - dt * 7.0)
	muzzle = maxf(0.0, muzzle - dt)
	var reload := co_phim("reload")
	var battery := co_phim("battery")
	var SNT: Array = K["DN_SG_NAP_TIENG"]
	var NT: Array = K["DN_NAP_TIENG"]
	if sg_nap_t > 0:
		sg_nap_t = maxf(0.0, sg_nap_t - dt)
		while sg_nap_i < SNT.size() and 1.0 - sg_nap_t / K["DN_SG_NAP"] >= SNT[sg_nap_i][0]:
			play(SNT[sg_nap_i][1], .85)
			sg_nap_i += 1
		if sg_nap_t <= 0:
			nap_sg_xong()
	elif reload and not locked and hR == "shotgun":
		nap_sg()
		reload = false
		battery = false
	if nap > 0:
		nap = maxf(0.0, nap - dt)
		while nap_i < NT.size() and 1.0 - nap / K["DN_NAP_LAU"] >= NT[nap_i][0]:
			play(NT[nap_i][1], .85)
			nap_i += 1
		if nap <= 0:
			nap_xong()
	elif reload and not locked and co("sung"):
		nap_dan()
	if co("den"):
		if co_phim("torch") and not locked:
			if torch_batt > 0:
				torch_on = not torch_on
			else:
				toast("Đèn hết pin. Nhấn R để thay.")
		var uu_tien: bool = reload and co("sung") and nap <= 0 and inv["ammo"] < K["DN_BANG"] and du_tru() > 0
		if battery and not locked and not uu_tien:
			if inv["batt"] > 0 and torch_batt < 30:
				inv["batt"] -= 1
				torch_batt = 210.0
				toast("Đã thay pin mới.")
			elif inv["batt"] <= 0:
				toast("Không còn viên pin nào.")
		if torch_on:
			torch_batt -= dt
			if torch_batt <= 0:
				torch_batt = 0.0
				torch_on = false
				toast("Đèn pin tắt ngóm.")
	else:
		torch_on = false
	if co_phim("shoot") and not locked:
		if nk_gan and phase == "PLAY":
			mo_nhat_ki()
		elif phase in ["PLAY", "OPEN"] and (hR == "shotgun" or (hL == "shotgun" and hR != "sung")):
			ban_sg()
		elif co("sung") and phase in ["PLAY", "OPEN"]:
			shoot()
	interact(co_phim("interact") and dlg == null and not locked)
	if phase == "PLAY":
		phong_tick(dt, px, pz)
		if not lord_chet and not chet_han:
			lord_tick(dt, px, pz)
		objective = obj_text()
	if phase == "LUA":
		lua_tick(dt)
		loi_t = maxf(0.0, loi_t - dt)
	if phase == "DI":
		skel_di_tick(dt, px, pz)
	if phase == "OPEN" and da_xem:
		skel_di_tick(dt, px, pz, false)
	den_chung(dt)
	if phase == "OPEN" and pz < K["DN_EXIT_Z"] + .7:
		phase = "END"
		objective = ""
		play("holy", 1.0)
	cuoi_khung(dt)
	thanh_do()


func cuoi_khung(dt: float) -> void:
	var px := pos.x
	var pz := pos.z
	var song: bool = lord.state != "chet" and lord.body.visible and not lord_chet
	var d_lord := lord.dist_to(Vector2(px, pz))
	flash = maxf(0.0, flash - dt * 1.6)
	red = maxf(0.0, red - dt * .9)
	shake = maxf(0.0, shake - dt * .010)
	var dang := phase in ["PLAY", "GO"]
	dread = clampf((1.0 if song and dang else 0.0) * (1.0 - minf(1.0, d_lord / 13.0)), 0.0, 1.0)
	if absf(dread - _am_cang) > .04:
		_am_cang = dread
		am.vong("cang", .70 * dread)
		if dread > .08:
			am.im_lang()
	for tl in W["lamps"]:
		var Lp: Dictionary = tl[0]
		if Lp["it"] > 0:
			Lp["it"] = tl[1] * (1 + .07 * sin(total * 6 + tl[2]) + .05 * sin(total * 12 + tl[2] * 2))
	if sub != null and total > sub[2]:
		sub = null
	if note != "" and total > note_t:
		note = ""


# ------------------------------------------------------------ ve
func sync_hands(e: Vector3) -> void:
	var R := Rcam()
	var b := bob
	var bx := sin(step_t * 9.0) * .013 * b
	var by := -absf(cos(step_t * 9.0)) * .011 * b + .042
	if not on_ground:
		by -= .02
	var base := e + R * Vector3(bx, by, 0.0)
	var NL: float = K["DN_NAP_LAU"]
	var f_nap := (1.0 - nap / NL) if nap > 0 else 1.0
	var nk := sin(PI * f_nap) if nap > 0 else 0.0
	var nb := nap_bang_f(f_nap) if nap > 0 else [false, 0.0]
	var gun_base := e + R * Vector3(bx - nk * .030, by - recoil * .012 + nk * .100, recoil * .075 + nk * .055)
	var den := co("den")
	var sung := co("sung")
	var sg := co("shotgun")
	var hien := {}
	hien["vmTorch"] = den
	hien["vmLens"] = den and torch_on and torch_batt > 0
	hien["vmGun"] = sung
	hien["vmFlash"] = sung and muzzle > 0 and nap <= 0 and chop_ai != "sg"
	hien["vmBang"] = sung and nb[0]
	hien["vmSg"] = sg
	hien["vmSgChop"] = sg and muzzle > 0 and chop_ai == "sg" and sg_nap_t <= 0
	var an_het := phase in ["KEO", "NHATKI", "GAP", "GO", "CHAM", "TINH", "DACONG"]
	var key := {"vmTorch": "den", "vmLens": "den", "vmGun": "sung", "vmFlash": "sung", "vmBang": "sung",
			"vmSg": "shotgun", "vmSgChop": "shotgun"}
	N["vmHand"].visible = not sung and not sg and not (hR in ["den", "thanh", "cuon"]) and not an_het
	N["vmCross"].visible = false
	N["vmCrossG"].visible = false
	N["vmCuon"].visible = false
	N["vmHand"].pos = base
	N["vmHand"].yaw = yaw
	N["vmHand"].pitch = pitch
	var sd := -1.0 if hL == "sung" else 1.0
	var ks := sin(PI * (1.0 - sg_nap_t / K["DN_SG_NAP"])) if sg_nap_t > 0 else 0.0
	for k in VM_BEN:
		var trai: bool = hL == key[k]
		var nd := vm(k, trai)
		vm(k, not trai).visible = false
		nd.visible = hien[k] and not an_het
		if k == "vmSg" or k == "vmSgChop":
			nd.pos = e + R * Vector3(bx, by - recoil * .02 - ks * .09, recoil * .06)
			nd.yaw = yaw
			nd.pitch = pitch + recoil * .10 - ks * .55
			continue
		if k in ["vmGun", "vmFlash", "vmBang"]:
			var dy: float = nb[1] if k == "vmBang" else 0.0
			nd.pos = gun_base + R * Vector3(-nk * .055 * sd, dy, 0.0)
			nd.yaw = yaw + nk * .030
		else:
			nd.pos = base
			nd.yaw = yaw
		nd.pitch = pitch


func lights_ds(e: Vector3) -> Array:
	var out := []
	var near := []
	for tl in W["lamps"]:
		if tl[0]["it"] > 0:
			near.append(tl[0])
	near.sort_custom(func(a, b): return Vector2(a["pos"].x - pos.x, a["pos"].z - pos.z).length_squared() \
			< Vector2(b["pos"].x - pos.x, b["pos"].z - pos.z).length_squared())
	out = near.slice(0, 5)
	var f := forward()
	if co("den") and torch_on and torch_batt > 0:
		var w := clampf(torch_batt / 25.0, .25, 1.0)
		var tl: Dictionary = L["torch_light"]
		tl["it"] = 1.72 * w * (1 + .05 * sin(total * 31) * (1.2 - w))
		tl["pos"] = e + f * .15
		tl["dir"] = f
		out.append(tl)
	var tb = den_ban(L["torch_light"], 1.5)
	if tb != null:
		out.append(tb)
	if muzzle > 0:
		L["flash_gun"]["pos"] = e + f * .6
		L["flash_gun"]["it"] = 7.5 * (muzzle / .075)
		out.append(L["flash_gun"])
	if lord.body.visible and not lord_chet and zone == "den":
		L["eye_light"]["pos"] = lord.head.pos
		L["eye_light"]["it"] = 1.0 + .22 * sin(total * 4.2)
		out.append(L["eye_light"])
	if lord.kinh_di and phase in ["GAP", "GO", "BAN"] and zone == "den":
		var dx := pos.x - lord.pos.x
		var dz := pos.z - lord.pos.z
		var dd := Vector2(dx, dz).length()
		if dd == 0:
			dd = 1.0
		L["mu_light"]["pos"] = Vector3(lord.pos.x + dx / dd * 1.6, 2.2, lord.pos.z + dz / dd * 1.6)
		L["mu_light"]["it"] = 1.5 + .15 * sin(total * 9)
		out.append(L["mu_light"])
	if L["holy_light"]["it"] > .01 and not skel_gone:
		out.append(L["holy_light"])
	if L["exit_light"]["it"] > .01:
		out.append(L["exit_light"])
	if L["lua_light"]["it"] > .01:
		out.append(L["lua_light"])
	if loi_t > 0:
		L["loi_light"]["it"] = 2.2 * loi_t * (.6 + .4 * sin(total * 30))
		out.append(L["loi_light"])
	return out.slice(0, 8)


func frame() -> void:
	if phase == "KIUC" and ku != null:
		ku.frame()
		return
	c3.zone_hien = zone
	var e := eye_pos()
	sync_hands(e)
	tay_san()
	var y := yaw
	var p := pitch
	if shake > 0:
		y += sin(total * 51) * shake
		p += sin(total * 43) * shake
	var amb: Array = K["DN_TI_AMB"] if phase in ["INTRO", "TIEN"] else K["DN_AMB"]
	var fog: Array = K["DN_FOG"]
	if phase == "CAU":
		amb = [11, 10, 12]
		fog = [0.064, [4, 4, 5]]
	var k := flash * 46
	if k > 0:
		amb = [amb[0] + k, amb[1] + k, amb[2] + k * 1.2]
	env.background_color = Color8(int(fog[1][0]), int(fog[1][1]), int(fog[1][2]))
	cam.position = e
	cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)
	_dat_den(lights_ds(e), e, amb, fog, 1.8)
	khu.ap_het()
	mo_v = choang if choang > .01 else 0.0
	mo_kieu = "choang"


# ------------------------------------------------------------ giao dien
func hud_items() -> Array:
	if phase == "KIUC" and ku != null:
		return ku.hud_items()
	var out := []
	var canh := phase in ["KEO", "NHATKI", "GAP", "GO", "BAN", "CHIA", "CHAM", "TINH", "DACONG"]
	if dread > .02:
		out.append(["dread", dread])
	if not canh:
		out.append(["cross", co("sung") or co("shotgun")])
	if objective != "":
		out.append(["obj", objective])
	if prompt != "" and dlg == null and not canh:
		out.append(["prompt", prompt])
	if dlg != null:
		out.append(["sub", [dlg["lines"][dlg["i"]][0], dlg["lines"][dlg["i"]][1], true]])
	elif sub != null and total >= sub[3]:
		out.append(["sub", [sub[0], sub[1], false]])
	if not canh:
		var bits := []
		if co("den"):
			bits.append("Đèn %s · pin %d%% · dự phòng %d" % ["BẬT" if torch_on else "tắt",
					maxi(0, int(torch_batt / 210 * 100)), inv["batt"]])
		if co("sung"):
			if nap > 0:
				var n := int(round((1.0 - nap / K["DN_NAP_LAU"]) * 10))
				bits.append("Nạp đạn  " + "█".repeat(n) + "·".repeat(10 - n))
			else:
				bits.append("Súng  %d/%d viên  (dự trữ %d)" % [inv["ammo"], int(K["DN_BANG"]), du_tru()])
		if co("shotgun"):
			if sg_nap_t > 0:
				var n := int(round((1.0 - sg_nap_t / K["DN_SG_NAP"]) * 10))
				bits.append("Nạp shotgun  " + "█".repeat(n) + "·".repeat(10 - n))
			else:
				bits.append("Shotgun  %d/%d  (dự trữ %d)" % [inv["sg_nap"], int(K["DN_SG_BANG"]), inv["sg_du"]])
		if deaths:
			bits.append("Số lần chết: %d" % deaths)
		if not bits.is_empty():
			out.append(["corner", bits])
		out.append(["hotbar"])
	if note != "":
		out.append(["note", note])
	if red > .001:
		out.append(["red", red * 225.0 / 235.0])
	return out


func ve_hud(h, Wd: float, Hd: float) -> void:
	if phase == "KIUC" and ku != null:
		ku.ve_hud(h, Wd, Hd)
		return
	ve_mau_2d(h, Wd, Hd)
	if hp_hien and not lord_chet and phase != "NHATKI":
		ve_mau(h, Wd, Hd)
	if phase in ["NHATKI", "GAP"]:
		ve_nhat_ki(h, Wd, Hd)
	if phase == "GO":
		ve_go(h, Wd, Hd)
	if white > 0:
		h.draw_rect(Rect2(0, 0, Wd, Hd), Color8(244, 246, 255, int(255 * minf(1.0, white))))


func ve_mau(h, Wd: float, Hd: float) -> void:
	var sc := Hd / 720.0
	var bw := Wd * .20
	var bh := maxf(8, Hd * .022)
	var lx := sin(total * 60) * 5 * sc * hp_lac / .45
	var x := Wd - bw - Wd * .03 + lx
	var y := Hd * .075
	var HP: float = K["DN_HP"]
	h.draw_rect(Rect2(x - 3, y - 3, bw + 6, bh + 6), Color8(16, 6, 8))
	h.draw_rect(Rect2(x, y, bw, bh), Color8(40, 14, 16))
	h.draw_rect(Rect2(x, y, bw * maxf(0.0, hp_ve) / HP, bh), Color8(226, 196, 120))
	var w := bw * maxf(0.0, hp) / HP
	h.draw_rect(Rect2(x, y, w, bh), Color8(186, 22, 30))
	h.draw_rect(Rect2(x, y, w, maxf(2, bh / 4)), Color8(230, 80, 80))
	h.draw_rect(Rect2(x - 3, y - 3, bw + 6, bh + 6), Color8(120, 96, 96), false, 1)
	var sz := int(maxf(13, Hd / 42))
	var s := "MÁU  %d" % int(hp)
	h._chu(s, Vector2(x + bw - h._rong(s, sz), y - 4 * sc), sz, Color8(230, 206, 200), false)


func ve_mau_2d(h, Wd: float, Hd: float) -> void:
	var con := []
	for m in mau_2d:
		var k: float = (total - m[3]) / 6.0
		if k >= 1.0:
			continue
		con.append(m)
		var a := 220.0 * (1.0 - k) / 255.0
		var rr: float = m[2] * Hd
		var c := Vector2(m[0] * Wd, m[1] * Hd)
		h.draw_circle(c, rr, Color(120 / 255.0, 6 / 255.0, 10 / 255.0, a))
		var chay := minf(1.0, k * 3) * rr * 3
		h.draw_rect(Rect2(c.x - rr / 4, c.y, maxf(2, rr / 2), chay), Color(110 / 255.0, 4 / 255.0, 8 / 255.0, a))
		h.draw_circle(c + Vector2(0, chay), maxf(2, rr / 3), Color(110 / 255.0, 4 / 255.0, 8 / 255.0, a))
	mau_2d = con


func ve_nhat_ki(h, Wd: float, Hd: float) -> void:
	var a := nk_mo
	if a <= 0.01:
		return
	h.draw_rect(Rect2(0, 0, Wd, Hd), Color(0, 0, 0, 205.0 / 255.0 * a))
	var ph := Hd * .80
	var pw := ph * .74
	var p := 1.0 - nk_lat
	var kw := absf(cos(PI * p)) if nk_lat > 0 else 1.0
	var w := maxf(2, pw * kw)
	h.draw_rect(Rect2(Wd / 2 - pw / 2 - 10, Hd / 2 - ph / 2 - 10, pw + 20, ph + 20), Color8(70, 26, 24))
	var x0 := Wd / 2 - w / 2
	var y0 := Hd / 2 - ph / 2
	h.draw_rect(Rect2(x0, y0, w, ph), Color8(224, 210, 176, int(255 * a)))
	if kw > .6:
		var r := RandomNumberGenerator.new()
		r.seed = 100 + nk_hien
		for _i in 7:
			h.draw_circle(Vector2(x0 + r.randf() * w, y0 + r.randf() * ph), r.randf_range(pw * .05, pw * .18) * kw,
					Color8(r.randi_range(190, 210), r.randi_range(170, 190), r.randi_range(130, 150), int(255 * a)))
		var lh := maxf(18, ph / 17)
		var top := ph * .12
		for j in 15:
			var yy := top + j * lh
			if yy > ph - ph * .08:
				break
			h.draw_line(Vector2(x0 + w * .06, y0 + yy), Vector2(x0 + w * .95, y0 + yy), Color8(168, 176, 186), 1)
		h.draw_line(Vector2(x0 + w * .13, y0), Vector2(x0 + w * .13, y0 + ph), Color8(196, 120, 116), 1)
		var txt: String = K["DN_NK_TRANG"][nk_hien]
		var sz := int(maxf(16, Hd / 30))
		if txt.begins_with("~"):                 # chu nguech ngoac (so dau ~ = muc do)
			var n := 0
			while n < txt.length() and txt[n] == "~":
				n += 1
			_ve_nguech(h, txt.substr(n), n, x0 + w * .16, y0 + top, w, lh, sz, 77 + nk_hien)
			txt = ""
		if txt != "":
			var dong: Array = h._ngat_dong(txt, sz, w * .78)
			for j in dong.size():
				h._chu(dong[j], Vector2(x0 + w * .16, y0 + top + j * lh - 3), sz, Color8(52, 36, 40), false, null, false)
		h._chu("— %d —" % (nk_hien + 1), Vector2(Wd / 2, y0 + ph - ph * .03), sz, Color8(120, 104, 92), true, null, false)
	h.draw_rect(Rect2(x0, y0, w, ph), Color8(150, 130, 100), false, 2)
	if phase == "NHATKI" and nk_lat <= 0:
		h._chu(h.doi_phim("chuột trái — lật trang"), Vector2(Wd / 2, Hd * .95), int(maxf(13, Hd / 42)),
				Color8(150, 144, 136))


func ve_go(h, Wd: float, Hd: float) -> void:
	var O: Array = K["DN_GO_O"]
	var rw: float = Wd * O[2]
	var rh: float = Hd * O[3]
	var lx := sin(total * 70) * 9 * (go_sai / .55) if go_sai > 0 else 0.0
	var R := Rect2(Wd * O[0] - rw / 2 + lx, Hd * O[1] - rh / 2, rw, rh)
	h.draw_rect(R, Color(0, 0, 0, 150.0 / 255.0))
	var col := Color8(220, 40, 40) if go_sai > 0 else Color8(226, 214, 200)
	h.draw_rect(R, col, false, 2)
	var sz := int(maxf(16, Hd / 30))
	var tx := R.position.x + 14 * Hd / 720
	h._chu(go_txt, Vector2(tx, R.get_center().y + sz * .35), sz, Color8(236, 226, 214), false, null, false)
	if int(total * 2) % 2 == 0:
		var xc: float = tx + h._rong(go_txt, sz) + 2
		h.draw_line(Vector2(xc, R.position.y + rh / 4), Vector2(xc, R.end.y - rh / 4), Color8(236, 226, 214), 2)
	var szn := int(maxf(13, Hd / 42))
	h._chu("Enter", Vector2(R.end.x + 36 * Hd / 720, R.get_center().y + szn * .35), szn, Color8(130, 124, 118))
	h._chu(K["DN_GO_GOI_Y"], Vector2(R.get_center().x, R.position.y - 8 * Hd / 720 - szn * .3), szn,
			Color8(214, 204, 190, 140))


# ------------------------------------------------------------ tu choi thu (SN18_C3=duong_dan)
var _tt := 0.0
var _tb := 0
var _tb_cu := -1
var _chup := {}


func thu_ki_uc(S: String) -> void:
	var dt := get_process_delta_time()
	_tt += dt
	if phase != "KIUC" and ku == null and _tb == 0:
		phase = "KIUC"
		zone = "den"
		ku = KiUc.new(self)
		if OS.get_environment("SN18_KU_TU") != "":     # vao thang mot canh ki uc (de quay video)
			ku.sang_canh_moi(int(OS.get_environment("SN18_KU_TU")))
		_tb = 1
		return
	if ku == null:
		if not _chup.has("tinh"):
			_chup["tinh"] = true
			print("[ku] XONG -> ", phase)
		return
	var moc := [["cv_di", 6.0], ["cv_qua", 4.0], ["cv_qua", 9.0], ["hoang_hon", 6.0], ["le_cuoi", 6.0],
			["le_cuoi", 12.0], ["duong", 6.5], ["duong", 14.0], ["giam", 3.0], ["giam", 13.5],
			["giam", 17.6], ["giam", 20.5], ["nghi_le", 3.0], ["nghi_le", 7.0], ["danh", 3.0],
			["danh", 12.0], ["danh", 20.0]]
	for i in moc.size():
		var m: Array = moc[i]
		var k := "%02d_%s" % [i, m[0]]
		if ku.ten == m[0] and ku.t >= m[1] and not _chup.has(k):
			_chup[k] = true
			get_viewport().get_texture().get_image().save_png(S + "_" + k + ".png")
			print("[ku] chup ", k, " fps=", Engine.get_frames_per_second(), " nguoi=", ku.nguoi.size())
	if ku.ten == "danh" and not ku.vay:
		var best = null
		var bd := 99.0
		for p in ku.ac:
			if p.tt in ["nam", "day"]:
				continue
			var d: float = Vector2(p.pos.x - ku.pos.x, p.pos.z - ku.pos.z).length()
			if d < bd:
				bd = d
				best = p
		if best != null:
			ku.yaw = atan2(-(best.pos.x - ku.pos.x), -(best.pos.z - ku.pos.z))
			ku.pitch = -.1
			if fmod(_tt, .55) < dt:
				bam_phim("shoot")
	if ku.ten == "danh" and ku.vay and not _chup.has("vay1") and ku.vay_t > 2.5:
		_chup["vay1"] = true
		get_viewport().get_texture().get_image().save_png(S + "_90_vay.png")
	if ku.ten == "danh" and ku.vay and not _chup.has("vay2") and ku.vay_t > 5.0:
		_chup["vay2"] = true
		get_viewport().get_texture().get_image().save_png(S + "_91_moc.png")
		print("[ku] vay trung=", ku.trung, " ac=", ku.ac.size())


func thu_tu_dong() -> void:
	var SK := OS.get_environment("SN18_KU")
	if SK != "":
		thu_ki_uc(SK)
		return
	if OS.get_environment("SN18_GO") != "":     # (thu) go sai 2 lan roi dung im cho quai toi
		_thu_go(OS.get_environment("SN18_GO"))
		return
	var SN := OS.get_environment("SN18_NK")     # (thu) mo thang cuon nhat ki, chup tung trang
	if SN != "":
		_thu_nk(SN)
		return
	var S := OS.get_environment("SN18_C3")
	if S == "":
		return
	var dt := get_process_delta_time()
	_tt += dt
	hp = maxf(hp, 50.0)
	var chup := func(ten: String) -> void:
		if _chup.has(ten):
			return
		_chup[ten] = true
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[c3] chup ", ten, " phase=", phase, " fps=", Engine.get_frames_per_second(), " obj=", objective, " khung=", Engine.get_process_frames())
	var den := func(x: float, z: float, nx: float, ny: float, nz: float) -> void:
		pos = Vector3(x, 0, z)
		vel_y = 0.0
		var dx := nx - x
		var dz := nz - z
		yaw = atan2(-dx, -dz)
		pitch = atan2(ny - eye_h, Vector2(dx, dz).length())
	if dlg != null and fmod(_tt, 0.6) < dt:
		bam_phim("interact")
	if _tb != _tb_cu:
		_tb_cu = _tb
		_tt = 0.0
		print("[c3] buoc ", _tb, " phase=", phase, " pos=", pos)
	go["move"] = Vector2.ZERO
	match _tb:
		0:
			go["move"] = Vector2(0, 1)
			if t > 2.0:
				chup.call("01_duong_do")
			if phase == "TIEN":
				_tb = 1
		1:
			if _tt > 1.0:
				chup.call("02_tien_phong")
			if dlg != null:
				chup.call("03_bo_xuong_noi")
			if skel_gone:
				var ct := k2("DN_CONG_TA")
				den.call(ct.x, ct.y + 1.5, ct.x, 1.5, ct.y)
				bam_phim("interact")
				_tb = 2
		2:
			if phase == "KEO":
				if km_t > 3.5:
					chup.call("04_xuc_tu")
				if km_t > 6.0:
					chup.call("05_con_quai_noi")
				if km_t > 12.3:
					chup.call("06_cot_vo")
				if km_t > 14.5:
					chup.call("07_choang")
			if phase == "PLAY":
				_tb = 3
		3:
			if _tt > .5:
				chup.call("08_choi")
				var ph: Dictionary = phong[1]
				var G: float = K["DN_GIUA"]
				var sx: float = ph["sx"]
				den.call(sx * (G + 1.4), ph["zc"] + 2.4, sx * (G + .40), 1.35, ph["zc"] + 2.4)
				_tb = 4
		4:
			if _tt > .3:
				bam_phim("interact")
				_tb = 5
		5:
			if _tt > 1.2:
				chup.call("09_dong_cua")
				if p_xac != null:
					var ph: Dictionary = phong[p_xac]
					var G: float = K["DN_GIUA"]
					if not ph["dong"] and not ph["vo"]:
						den.call(ph["sx"] * (G + 1.4), ph["zc"] + 2.4, ph["sx"] * (G + .40), 1.35, ph["zc"] + 2.4)
						bam_phim("interact")
				_tb = 51
		51:
			if _tt > 1.0 and p_xac != null:
				var ph: Dictionary = phong[p_xac]
				den.call(xac_o.x - ph["sx"] * 1.6, xac_o.y, xac_o.x, .2, xac_o.y)
				if OS.get_environment("SN18_C3_QUAY") != "":
					yaw += PI * .8                 # thu: dang quay mat di cho khac luc cai xac noi
					pitch = .3
				_tb = 6
		6:
			if dlg != null and not fired.has("xac_noi_chup") and _tt > 1.2:
				fired["xac_noi_chup"] = true
				chup.call("10a_xac_noi")
				var xp: Vector3 = W["xac"].pos
				var want := atan2(-(xp.x - pos.x), -(xp.z - pos.z))
				print("[c3] lech goc nhin voi cai xac (do): ", rad_to_deg(absf(quay(want - yaw))))
			if xac_lat_t > 1.0:
				chup.call("10_xac_lat")
			if sg_san:
				var gp: Vector3 = W["sg_dat"].pos
				den.call(gp.x - phong[p_xac]["sx"] * 1.4, gp.z, gp.x, .05, gp.z)
				_tb = 7
			elif _tt > 15.0:
				print("[c3] KET o xac: xac_noi=", xac_noi, " p_xac=", p_xac)
				_tb = 7
		7:
			if _tt > .4:
				chup.call("11_shotgun_dat")
				bam_phim("interact")
				_tb = 8
		8:
			if _tt > .6:
				chup.call("12_cam_shotgun")
				lord.pos = Vector3(pos.x - phong[p_xac]["sx"] * 4.0, 0, pos.z)
				lord.state = "san"
				yaw = atan2(-(lord.pos.x - pos.x), -(lord.pos.z - pos.z))
				pitch = .15
				bam_phim("shoot")
				_tb = 9
		9:
			if _tt > .08:
				chup.call("13_ban")
			if _tt > 1.0:
				chup.call("14_quai_choang")
				var nk := k2("DN_NHAT_KI")
				den.call(nk.x - 1.6, nk.y, nk.x, .05, nk.y)
				_tb = 10
		10:
			if _tt > .4:
				bam_phim("interact")
				_tb = 11
		11:
			if phase == "NHATKI":
				if _tt > 1.0:
					chup.call("15_nhat_ki")
				if fmod(_tt, 1.0) < dt and _tt > 1.2:
					bam_phim("shoot")
			if phase == "GO":
				_tb = 12
		12:
			if _tt > 1.0:
				_go_vao = "abc"
			if _tt > 1.5:
				chup.call("16_go_chu")
				_go_enter = true
			if _tt > 2.5:
				bat_dau_ban()
				_tb = 13
		13:
			if ban_t > 2.0:
				chup.call("17_nap")
			if ban_t > 3.2:
				chup.call("18_no_dau")
			if ban_t > 5.6:
				chup.call("19_nga")
			if phase == "CHIA" and chia_t > 3.5:
				chup.call("20_chia")
			if phase == "LUA":
				_tb = 14
		14:
			if _tt > .5:
				chup.call("21_dom_lua")
				var kp: Vector3 = N["khoa_nd"].pos
				den.call(kp.x + 1.2, kp.z, kp.x, .05, kp.z)
				_tb = 15
		15:
			if _tt > .3:
				bam_phim("interact")
				_tb = 155
		155:
			if _tt > .5:
				den.call(0, K["DN_EXIT_Z"] + 2.4, 0, 1.4, K["DN_EXIT_Z"])
				_tb = 16
		16:
			if _tt > .4:
				bam_phim("interact")
			if loi_cong and _tt > .8:
				chup.call("22_cong_loi")
				den.call(lua_o.x + 1.4, lua_o.z, lua_o.x, lua_o.y, lua_o.z)
				_tb = 17
		17:
			if _tt > .4 and phase == "LUA":
				bam_phim("interact")
			if phase == "KIUC":
				_tb = 18
		18:
			if phase == "TINH":
				if tinh_t > 1.7:
					chup.call("23_tat_mat")
				if tinh_t > 4.0:
					chup.call("24_tinh")
			if phase == "DI":
				_tb = 19
		19:
			if _tt > 1.0:
				chup.call("25_di")
			if _tt > 4.0 and phase == "DI":
				pos = Vector3(0, 0, K["DN_EXIT_Z"] + 3.0)
			if phase == "DACONG":
				if da_t > 2.8:
					chup.call("26_da_cong")
				if da_t > 7.4:
					chup.call("27_tra_chia")
			if phase == "OPEN":
				_tb = 20
		20:
			if _tt > 1.0:
				chup.call("28_cong_mo")
				go["move"] = Vector2(0, 1)
				yaw = 0.0
				pos.x = 0.0
			if phase == "END" or xong != "":
				chup.call("29_het")
				print("[c3] XONG xong=", xong)
				_tb = 21


var _nk_t := 0.0


func _thu_nk(S: String) -> void:
	_nk_t += get_process_delta_time()
	if phase != "NHATKI" and _nk_t > 1.0 and _nk_t < 2.0:
		mo_nhat_ki()
	if phase == "NHATKI" and nk_mo >= 1.0 and nk_lat <= 0 and _nk_t > 2.0:
		var ten := "%s_%d.png" % [S, nk_hien + 1]
		if not FileAccess.file_exists(ten):
			get_viewport().get_texture().get_image().save_png(ten)
			print("[nk] chup trang ", nk_hien + 1)
			if nk_hien + 1 >= K["DN_NK_TRANG"].size():
				get_tree().quit()
			else:
				nk_i += 1
				nk_lat = 1.0


# Chu nguech ngoac trong cuon nhat ki. n = 1 nhe (doc ro), 2 vua (lech + vai vet gach), 3 khong doc noi.
func _ve_nguech(h, txt: String, n: int, x0: float, y0: float, w: float, lh: float, sz: int, sd: int) -> void:
	var rr := RandomNumberGenerator.new()
	rr.seed = sd
	var goc: float = [0.0, 10.0, 22.0, 55.0][n]
	var to: Vector2 = [Vector2.ONE, Vector2(1.0, 1.3), Vector2(.9, 1.6), Vector2(.75, 1.7)][n]
	var lac: float = [0.0, 3.0, 6.0, 13.0][n]
	var buoc: float = [1.0, .82, .78, .62][n]
	var dl: float = [1.0, 1.5, 1.6, 1.35][n]
	var f: Font = h.f_nho
	var dong: Array = h._ngat_dong(txt, int(sz * (to.x + to.y) / 2) if n < 3 else sz, w * (.70 if n < 3 else .86))
	if dong.size() > 9:
		dong.resize(9)
	for j in dong.size():
		var x := x0
		var y_dong := y0 + j * lh * dl - 3
		var x_dau := x
		for ch in String(dong[j]):
			var csz := int(sz * rr.randf_range(to.x, to.y))
			var y := y_dong + rr.randf_range(-lac, lac)
			h.draw_set_transform(Vector2(x + rr.randf_range(-lac * .5, lac * .5), y), deg_to_rad(rr.randf_range(-goc, goc)), Vector2.ONE)
			var mau := Color8(88 + rr.randi_range(0, 30), 22, 24)
			h.draw_string(f, Vector2.ZERO, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, csz, mau)
			if n >= 3 and rr.randf() < .35:          # viet de len lan nua, lech di
				h.draw_string(f, Vector2(rr.randf_range(-6, 6), rr.randf_range(-6, 6)), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, csz, mau)
			var cw: float = f.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, csz).x
			x += cw * (1.9 if n < 3 else 1.0) if ch == " " else cw * buoc + rr.randf_range(0, 3)
		h.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		# vet gach xoa: muc 2 thinh thoang mot vet ngan, muc 3 gach ngoan ngoeo ca dong
		if n == 2 and rr.randf() < .5:
			var xa := rr.randf_range(x_dau, x - 40)
			h.draw_line(Vector2(xa, y_dong - sz * .35), Vector2(xa + rr.randf_range(30, 60), y_dong - sz * .3 + rr.randf_range(-4, 4)),
					Color8(96, 24, 26), 2.0)
		if n >= 3:
			for lan in 2:
				var pts := PackedVector2Array()
				var xx := x_dau - 6
				while xx < x + 6:
					pts.append(Vector2(xx, y_dong - sz * .4 + rr.randf_range(-sz * .6, sz * .6)))
					xx += rr.randf_range(6, 14)
				h.draw_polyline(pts, Color(.38, .08, .09, .75), rr.randf_range(1.5, 3.0))
	if n >= 3:                                        # vet muc loang
		for i in 4:
			h.draw_circle(Vector2(x0 + rr.randf_range(0, w * .7), y0 + rr.randf_range(0, lh * dong.size() * dl)),
					rr.randf_range(3, 9), Color(.30, .05, .06, .8))


var _go_t := 0.0
var _go_lan := 0


func _thu_go(S: String) -> void:
	_go_t += get_process_delta_time()
	if not phase in ["NHATKI", "GAP", "GO"] and _go_t > 1.0 and _go_t < 2.0:
		mo_nhat_ki()
		nk_i = K["DN_NK_TRANG"].size() - 1
	if phase == "NHATKI" and nk_mo >= 1.0:
		gap_nhat_ki()
	if phase == "GO":
		var o_cu := _o_go
		if _go_lan < 2 and fmod(_go_t, 1.5) < get_process_delta_time():
			_go_vao = "sai"
			_go_enter = true
			_go_lan += 1
			await get_tree().process_frame
			await get_tree().process_frame
			print("[go] go sai lan ", _go_lan, " o moi=", _o_go != null and _o_go != o_cu,
					" focus=", _o_go != null and _o_go.has_focus())
		if _go_lan == 1 and not FileAccess.file_exists(S + "_go.png"):
			get_viewport().get_texture().get_image().save_png(S + "_go.png")
	if chet_han and not FileAccess.file_exists(S + "_chet.png"):
		print("[go] chet, d=", lord.dist_to(Vector2(pos.x, pos.z)), " hp=", hp)
		await get_tree().create_timer(.3).timeout
		get_viewport().get_texture().get_image().save_png(S + "_chet.png")
	if xong == "chet":
		print("[go] xong=chet")
		get_tree().quit()
