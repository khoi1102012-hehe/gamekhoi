class_name KiUc
extends RefCounted
# Doan ki uc cua con quai (class KiUc ben Python). Moi canh la mot khu rieng ku<i>
# (xuat tu ban Python). Cuoi cung nguoi choi lam chang trai cam gay sat danh nhau
# roi bi moc mat.

const CANH := [["cv_di", 13.0], ["cv_qua", 13.5], ["hoang_hon", 11.5], ["le_cuoi", 15.0],
		["duong", 17.0], ["giam", 25.0], ["nghi_le", 10.0]]
const MAT := 1.62
const DANH_LAU := 26.0
const DANH_TRUNG := 10
const GAY_CD := .50
const GAY_TAM := 2.15
const AC_SPD := 2.0
const AC_MAX := 14
const BAN := [Vector2(0.0, -3.4), Vector2(2.94, 1.7), Vector2(-2.94, 1.7)]

var g                      # Cua3
var khu: Khu
var N: Dictionary
var D: Dictionary
var canh_i := -1
var ten := ""
var t := 0.0
var tong := 0.0
var xong := false
var den := 1.0
var loi = null             # [ai, chu, het_luc]
var eye := Vector3(0, MAT, 0)
var yaw := 0.0
var pitch := 0.0
var lac := 0.0
var mau: Array = []
var mau_do := 0.0
var mo := 0.0
var choi := false
var muc := ""
var chim_t := 1.0
var vo_tay_t := -1.0
var sang: Array = []
var amb := [90, 90, 90]
var fog := [0.02, [120, 140, 170]]
var nguoi: Array = []
var nam: KuNguoi
var nu: KuNguoi
var cha: KuNguoi
var gac: KuNguoi
var khach: Array = []
var ac: Array = []
var vay_o = null
var buoc_cam := 0.0
# danh nhau
var vm: NutP
var vung := -1.0
var vung_cd := 0.0
var trung := 0
var spawn_t := 2.0
var vay := false
var vay_t := 0.0
var pos := Vector3.ZERO
var eye_h := MAT
var giot: Array = []
var tay_moc: NutP
var ac_moc: KuNguoi
var du_cho: Array = []      # nguoi du tru cho ten ac them vao
var _vignette: ImageTexture


static func e(x: float) -> float:
	x = clampf(x, 0, 1)
	return x * x * (3 - 2 * x)


static func lerp_(a: float, b: float, k: float) -> float:
	return a + (b - a) * k


static func huong(dx: float, dz: float) -> float:
	return atan2(-dx, -dz)


func _init(game) -> void:
	g = game
	g.am.vong("kiuc", .55)
	g.c3.visible = false
	sang_canh_moi(0)


func bo() -> void:
	if khu != null:
		khu.queue_free()
		khu = null


# ------------------------------------------------------------ tien ich
func noi(ai: String, chu: String, lau: float) -> void:
	loi = [ai, chu, tong + lau]


func play(k: String, v := 1.0) -> void:
	g.play(k, v)


func cam(e_: Vector3, at: Vector3) -> void:
	eye = e_
	var d := at - e_
	yaw = atan2(-d.x, -d.z)
	pitch = atan2(d.y, Vector2(d.x, d.z).length())


func cam_muot(e_: Vector3, at: Vector3, dt: float, toc := 3.0) -> void:
	var k := minf(1.0, dt * toc)
	eye += (e_ - eye) * k
	var d := at - eye
	var y := atan2(-d.x, -d.z)
	var p := atan2(d.y, Vector2(d.x, d.z).length())
	yaw += (fposmod(y - yaw + PI, TAU) - PI) * k
	pitch += (p - pitch) * k


func ng(i: int) -> KuNguoi:
	return nguoi[i]


func ng_moi(d: Dictionary, tien_to: String) -> KuNguoi:
	var p := KuNguoi.new(N, tien_to, d)
	nguoi.append(p)
	return p


# ------------------------------------------------------------ dung canh
func sang_canh_moi(i: int) -> void:
	canh_i = i
	t = 0.0
	loi = null
	bo()
	khu = Khu.new()
	khu.dung_visible = true
	g.add_child(khu)
	khu.nap("ku%d" % i, g.sh)
	g.khu = khu
	N = khu.N
	D = khu.D
	ten = CANH[i][0]
	amb = D["amb"]
	fog = D["fog"]
	sang = []
	for L in D["sang"]:
		sang.append(g.den_tu(L))
	nguoi = []
	for k in D["nguoi"].size():
		ng_moi(D["nguoi"][k], "ng.%d." % k)
	var v: Dictionary = D["vai"]
	nam = nguoi[int(v["nam"])] if v.has("nam") else null
	nu = nguoi[int(v["nu"])] if v.has("nu") else null
	cha = nguoi[int(v["cha"])] if v.has("cha") else null
	gac = nguoi[int(v["gac"])] if v.has("gac") else null
	khach = []
	for k in v.get("khach", []):
		khach.append(nguoi[int(k)])
	ac = []
	for k in v.get("ac", []):
		ac.append(nguoi[int(k)])
	eye = Vector3(D["eye"][0], D["eye"][1], D["eye"][2])
	yaw = D["yaw"]
	pitch = D["pitch"]
	vay_o = null
	match ten:
		"le_cuoi":
			play("chuong", .9)
		"duong":
			g.am.vong("kiuc", 0.0)               # (Khoi) bi phuc kich ma nhac vui -> doi sang nhac cang
			_nhac_cang(.40)
		"giam":
			g.am.vong("kiuc", 0.0)
			_nhac_cang(0.0)
			N["chia"].visible = false
		"nghi_le":
			N["tim"].Rm = Basis.from_scale(Vector3.ONE * 1.8)
			buoc_cam = 0.0
			du_cho = D.get("du", []).duplicate()
		"cv_qua":
			for k in ["qua.do", "qua.xanh"]:
				N[k].visible = false


var _cang := -1.0


func _nhac_cang(v: float) -> void:
	if absf(v - _cang) > .02:
		_cang = v
		g.am.vong("cang", v)


# ------------------------------------------------------------ chay canh
func tick(dt: float) -> void:
	tong += dt
	t += dt
	lac = maxf(0.0, lac - dt * .5)
	var lau: float = CANH[canh_i][1] if canh_i < CANH.size() else 1e9
	if ten != "danh":
		den = maxf(e(1.0 - t / .9), e((t - (lau - .9)) / .9))
	call("chay_" + ten, dt)
	for p: KuNguoi in nguoi:
		p.sync()
	if ten in ["cv_di", "cv_qua"]:
		chim_t -= dt
		if chim_t <= 0:
			chim_t = randf_range(1.2, 3.5)
			play("chim", randf_range(.25, .5))
	if ten != "danh" and t >= lau:
		if canh_i + 1 < CANH.size():
			sang_canh_moi(canh_i + 1)
		else:
			bat_dau_danh()


func chay_cv_di(dt: float) -> void:
	var x := -10.5 + t * 1.05
	nam.pos = Vector3(x, 0, .40)
	nu.pos = Vector3(x, 0, -.40)
	nam.buoc_di(dt, 1.0)
	nu.buoc_di(dt, 1.0)
	nam.tay["L"] = [.05, 0.0, .22]
	nu.tay["R"] = [.05, 0.0, .26]
	nam.vung_tay = true
	nu.vung_tay = true
	var nh := pow(maxf(0.0, sin(t * .9)), 2)
	nam.dau_y = .55 * nh
	nu.dau_y = -.6 * nh
	nu.dau_z = -.12 * nh
	cam_muot(Vector3(lerp_(1.5, 3.0, t / 13), MAT, 5.2), Vector3(x, 1.25, 0), dt, 2.2)


func chay_cv_qua(dt: float) -> void:
	nam.tu_the()
	nu.tu_the()
	nam.vung_tay = false
	nu.vung_tay = false
	var gan := e((t - 7.3) / .8)
	nam.pos.x = lerp_(7.50, 7.86, gan)
	nam.buoc_di(dt, 1.0 if (7.3 < t and t < 8.1) else 0.0)
	var q1: NutP = N["qua.do"]
	var q2: NutP = N["qua.xanh"]
	var a := e((t - 1.2) / 1.0) * (1 - e((t - 4.2) / .6))
	nu.tay["L"] = [1.05 * a, 0.0, -.30 * a + .06]
	nu.tay["R"] = [1.05 * a, 0.0, -.30 * a + .06]
	var b := maxf(e((t - 3.2) / .8) * (1 - e((t - 4.6) / .6)), e((t - 5.0) / .9) * (1 - e((t - 7.4) / .6)))
	nam.tay["L"] = [1.0 * b, 0.0, -.28 * b + .06]
	nam.tay["R"] = [1.0 * b, 0.0, -.28 * b + .06]
	var d := e((t - 6.4) / .8)
	if d > a:
		nu.tay["L"] = [.55 * d, 0.0, -.30 * d + .06]
		nu.tay["R"] = [.55 * d, 0.0, -.30 * d + .06]
	nam.sync()
	nu.sync()
	if 1.2 < t and t < 4.4:
		q1.visible = true
		var h := (nu.ban_tay("L") + nu.ban_tay("R")) / 2 if t < 3.9 else (nam.ban_tay("L") + nam.ban_tay("R")) / 2
		q1.pos = h + Vector3(0, .03, 0)
	elif t >= 4.4:
		q1.visible = true
		q1.pos = Vector3(nam.pos.x - .22, .92, nam.pos.z - .25)
	if 5.2 < t and t < 6.9:
		q2.visible = true
		q2.pos = (nam.ban_tay("L") + nam.ban_tay("R")) / 2 + Vector3(0, .03, 0)
	elif t >= 6.9:
		q2.visible = true
		q2.pos = (nu.ban_tay("L") + nu.ban_tay("R")) / 2 + Vector3(0, .03, 0)
	var ee := e((t - 8.0) / .9)
	if ee > 0:
		var vo := sin((t - 8.6) * 7.0) * .10 * e((t - 8.8) / .3)
		nam.tay["R"] = [lerp_(nam.tay["R"][0], 2.32 + vo, ee), 0.0, lerp_(.06, -.36, ee)]
		nam.than_x = -.10 * ee
		nam.dau_x = .18 * ee
		nu.dau_x = -.22 * ee
		nu.dau_z = .10 * ee
		nu.than_x = .04 * ee
	nam.dau_x += .1 * e((t - 1.4) / .5) * (1 - e((t - 7.5) / .5))
	nu.dau_x += .08
	cam_muot(Vector3(lerp_(8.6, 8.2, t / 13), 1.5, lerp_(3.4, 2.5, t / 13)), Vector3(8.0, 1.3, -.6), dt, 2.0)


func chay_hoang_hon(dt: float) -> void:
	var k := e((t - 1.5) / 2.0)
	nu.than_z = -.16 * k
	nu.dau_z = -.42 * k
	nu.dau_x = .05 * k
	nu.pos.x = -.31 + .07 * k
	nam.dau_z = .14 * e((t - 3.5) / 1.5)
	nam.tay["L"] = [.25, 0.0, .55]
	nu.tay["R"] = [.6, 0.0, -.2]
	nu.tay["L"] = [.5, 0.0, .1]
	nam.tay["R"] = [.45, 0.0, 0.0]
	cam_muot(Vector3(lerp_(2.0, 1.05, t / 11.5), lerp_(1.45, 1.3, t / 11.5), lerp_(3.2, 2.4, t / 11.5)),
			Vector3(0, .9, -6), dt, 1.6)


func chay_le_cuoi(dt: float) -> void:
	cha.tay["L"] = [1.15, 0.0, -.25]
	var k := e((t - 3.0) / 1.2)
	cha.tay["R"] = [lerp_(.1, 2.45, k) + sin(t * 1.4) * .08 * k, 0.0, lerp_(.06, .15, k)]
	cha.dau_x = .2 - .3 * k
	cha.sync()
	N["sach"].pos = cha.ban_tay("L") + Vector3(0, .04, 0)
	var q := e((t - 8.5) / 1.2)
	nam.yaw = lerp_(0.0, -PI / 2 + .25, q)
	nu.yaw = lerp_(0.0, PI / 2 - .25, q)
	nam.tay["L"] = [.7 * q, 0.0, -.2 * q + .06]
	nam.tay["R"] = nam.tay["L"]
	nu.tay["L"] = [.7 * q, 0.0, -.2 * q + .06]
	nu.tay["R"] = nu.tay["L"]
	nu.dau_x = .12 * q
	for p: KuNguoi in khach:
		p.dau_x = -.05 + .02 * sin(t * .7 + p.buoc)
	if t > 11.3:
		if vo_tay_t < 0:
			vo_tay_t = 0.0
			play("vo_tay", .8)
			play("chuong", .7)
		for p: KuNguoi in khach:
			var v := absf(sin(t * 13 + p.buoc * 3))
			p.tay["L"] = [1.0, 0.0, -.18 - .12 * v]
			p.tay["R"] = [1.0, 0.0, -.18 - .12 * v]
	var z := lerp_(14.5, 3.6, e(t / 15.0))
	cam_muot(Vector3(0, MAT, z), Vector3(0, 1.55, -6), dt, 2.0)


func chay_duong(dt: float) -> void:
	nam.vung_tay = true
	nu.vung_tay = true
	var z := 8.0 - minf(t, 10.2) * .9
	var di := t < 10.2
	for pr in [[nam, .29], [nu, -.29]]:
		var p: KuNguoi = pr[0]
		p.pos.x = pr[1]
		p.pos.z = z
		p.buoc_di(dt, 1.0 if di else 0.0)
		if di:
			p.buoc = nam.buoc + (PI if p == nu else 0.0)
	if t < 10.4:
		nam.tay["L"] = [.05, 0.0, .30]
		nu.tay["R"] = [.05, 0.0, .30]
	var cx := (nam.pos.x + nu.pos.x) / 2
	_nhac_cang(.40 if t < 4.6 else (.62 if t < 10.2 else .85))
	if t < 4.6:
		cam_muot(Vector3(2.4, MAT, z + 5.0), Vector3(cx, 1.25, z), dt, 2.0)
	elif t < 8.6:
		cam_muot(Vector3(-4.6, 1.9, -6.2), Vector3(-7.5, 1.45, -9.1), dt, 1.8)
		if t - dt < 5.6 and 5.6 <= t:
			noi("Gã lạ mặt", "Hai con mồi này ngon này.", 2.8)
		for p: KuNguoi in ac.slice(0, 2):
			p.huong_ve(cx, z, dt, 2.0)
			p.dau_x = -.12
	elif t < 10.2:
		cam_muot(Vector3(2.4, MAT, z + 5.0), Vector3(cx, 1.25, z), dt, 2.0)
	if t >= 10.2:
		if vay_o == null:
			vay_o = []
			for i in ac.size():
				var a := float(i) / ac.size() * 6.283 + .4
				vay_o.append(a)
			play("vut", .8)
		# (Khoi) vay xong khong dung im: thu hep vong roi xong vao bat hai nguoi
		var r := 1.35 - .55 * e((t - 11.2) / 1.2)
		for i in ac.size():
			var p: KuNguoi = ac[i]
			var a: float = vay_o[i]
			var tx := cos(a) * r + cx
			var tz := sin(a) * r + z
			var dich: KuNguoi = null
			if t >= 12.0 and i < 4:
				dich = nam if i < 2 else nu
				var ben := 1.0 if dich == nam else -1.0
				if i % 2 == 0:
					tx = dich.pos.x + ben * .46          # ben ngoai, nam canh tay
					tz = dich.pos.z + .05
				else:
					tx = dich.pos.x + ben * .12          # dang truoc, tum vai
					tz = dich.pos.z - .48
			p.quy = maxf(0.0, p.quy - dt * 4)
			p.than_x = minf(0.0, p.than_x + dt * 3)
			var dx := tx - p.pos.x
			var dz := tz - p.pos.z
			var d := Vector2(dx, dz).length()
			if d > .06:
				var b := minf(d, (4.2 if t < 11.2 else 2.4) * dt)
				p.pos.x += dx / d * b
				p.pos.z += dz / d * b
				p.buoc_di(dt, 1.7 if t < 11.2 else 1.0)
				p.vung_tay = true
			else:
				p.buoc_di(dt, 0.0)
			if t < 11.2 and d > .3:
				p.huong_ve(tx, tz, dt, 8)
			else:
				p.huong_ve(dich.pos.x if dich else cx, dich.pos.z if dich else z, dt, 7)
			if dich != null:
				p.vung_tay = false
				var k := e((t - 12.3) / .5)
				var vai := dich.pos + Vector3((.20 if dich == nam else -.20) * (1.0 if i % 2 == 0 else .3), 1.28, 0)
				for h in ["L", "R"]:
					var o := Vector3(.05 if h == "R" else -.05, -.04 if h == "R" else .04, 0)
					var nghi: Vector3 = p._tay[h][0] + Vector3(0, -.55, 0)
					p.tay_huong[h] = (nghi + (vai + o - nghi) * k) - p._tay[h][0]
			elif t >= 11.2:
				p.tay["L"] = [.5, 0.0, -.15]           # khong bat duoc thi gio tay chan duong
				p.tay["R"] = [.5, 0.0, -.15]
		var nhin := sin((t - 10.2) * 3.2) * .7
		nam.dau_y = nhin
		nu.dau_y = -nhin
		if t < 12.6:
			nam.tay["L"] = [.2, 0.0, .6]
			nu.tay["R"] = [.3, 0.0, .3]
			nu.tay["L"] = [.9, 0.0, -.1]
		cam_muot(Vector3(2.6, MAT, z + 4.2), Vector3(cx, 1.2, z), dt, 2.0)
	if t >= 12.6:
		if t - dt < 12.6:
			play("dap", .7)
		var gg := sin(t * 17) * .2
		nam.tay["L"] = [-.35 + gg, 0.0, .2]
		nam.tay["R"] = [-.35 - gg, 0.0, .2]
		nu.tay["L"] = [-.3 - gg, 0.0, .15]
		nu.tay["R"] = [-.3 + gg, 0.0, .15]
		nam.than_x = .08 * sin(t * 11)
		nu.than_z = .10 * sin(t * 13)


func chay_giam(dt: float) -> void:
	nam.tu_the()
	gac.tu_the()
	nam.vung_tay = false
	nam.yaw = PI
	var nghe := t - dt
	if t < 12.4:
		# (Khoi) lao toi dap hai tay vao song sat truoc, roi moi noi
		var lao := e((t - .55) / .35)
		var dap := e((t - 1.2) / .15) * (1.0 - e((t - 1.35) / .15)) # rut ra dap lan hai
		nam.pos = Vector3(.1, 0, -1.10 - .20 * lao + .05 * dap)
		var a := 1.32 * lao - .25 * dap
		nam.tay["L"] = [a, 0.0, -.06]
		nam.tay["R"] = [a, 0.0, -.06]
		nam.than_x = -.10 * lao * (1.0 - e((t - 1.8) / .4))
		if (nghe < .9 and .9 <= t) or (nghe < 1.5 and 1.5 <= t):
			play("cong", .9)
			play("dap", .5)
		if 2.0 < t and t < 6.6:
			nam.pos.x += sin(t * 23) * .015
			nam.dau_x = -.1 + sin(t * 9) * .05
		elif t >= 7.0:
			var k := e((t - 7.0) / .8)
			nam.pos.z = -1.30 + .06 * k
			nam.dau_z = .12 * k
			nam.dau_x = .06 * k
	if nghe < 2.0 and 2.0 <= t:
		noi("Chàng trai", "Chúng mày làm gì thì làm chứ chúng mày đụng đến người tao yêu là chúng mày chết rồi.", 4.8)
	if nghe < 7.4 and 7.4 <= t:
		noi("Chàng trai", "Tao có mẹo cho mày kiếm được nhiều hơn cả công việc này gấp ba lần cơ.", 4.2)
	if nghe < 11.8 and 11.8 <= t:
		noi("Chàng trai", "Mẹo mày bé.", 2.2)
	if t < 14.0:
		var k := e((t - 10.0) / 1.4)
		gac.pos = Vector3(lerp_(-1.30, -.10, k), 0, lerp_(-.40, -.60, k))
		gac.buoc_di(dt, .7 if (10.0 < t and t < 11.3) else 0.0)
		gac.vung_tay = true
		var quay := e((t - 9.8) / .9)
		gac.yaw = PI * (1 - quay)
		if t < 10.0:
			gac.tay["L"] = [.15, 0.0, .12]
			gac.tay["R"] = [.15, 0.0, .12]
			var ng_ := e((t - 3.0) / .4) * (1 - e((t - 4.2) / .4)) + e((t - 8.6) / .5)
			gac.dau_y = -.9 * minf(1.0, ng_)
		var ghe := e((t - 11.1) / .6)
		gac.than_x = -.30 * ghe
		gac.dau_y = gac.dau_y * (1 - ghe) + .25 * ghe
	if t >= 12.4:
		nam.pos = Vector3(-.08, 0, -1.30)
	if 12.4 <= t and t < 14.6:
		gac.sync()
		nam.sync()
		var dich := gac.dau() + Vector3(0, -.02, 0)
		var k := e((t - 12.4) / .8)
		for pr in [[-1.0, "L"], [1.0, "R"]]:
			var p: Vector3 = nam._tay[pr[1]][0]
			var tg := dich + Vector3(pr[0] * .10, 0, 0)
			var nghi := p + Vector3(0, -.6, 0)
			nam.tay_huong[pr[1]] = (nghi + (tg - nghi) * k) - p
	if 13.4 <= t and t < 14.0:
		var k := e((t - 13.4) / .5)
		gac.pos = Vector3(-.10, 0, lerp_(-.60, -.74, k))
		gac.nga = -.20 * k
		gac.than_x = -.30 - .15 * k
		gac.tay["L"] = [.7 * k, 0.0, .3]
		gac.tay["R"] = [.7 * k, 0.0, .3]
	if nghe < 13.9 and 13.9 <= t:
		play("cong", 1.0)
		play("dap", .7)
	if t >= 14.0:
		var k := e((t - 14.0) / 1.2)
		gac.yaw = 0.0
		gac.pos = Vector3(-.10 - .15 * k, 0, -.74 + .26 * k)
		gac.quy = k
		gac.nga = -.20 + .06 * k
		gac.than_x = -.45 + .20 * k
		gac.nghieng = .12 * k
		gac.dau_z = .45 * k
		gac.tay["L"] = [.15 + .2 * (1 - k), 0.0, .12]
		gac.tay["R"] = [.15 + .2 * (1 - k), 0.0, .12]
	var chia: NutP = N["chia"]
	gac.sync()
	var dz_dau := -.78 - gac.dau().z                # song sat o z ~ -0.89..-1.04, cai nguc o ngoai
	if dz_dau > 0:
		gac.pos.z += dz_dau
		gac.sync()
	var that: NutP = gac.n["than"]
	var that_hong: Vector3 = that.pos + that.Rm * Vector3(.30, .04, 0) / gac.c
	if t < 16.4:
		chia.pos = that_hong
		chia.yaw = gac.yaw
		chia.visible = false
	elif t < 20.0:
		chia.visible = true
	if 14.6 <= t and t < 17.4:
		nam.tay_huong["L"] = null
		nam.tay_huong["R"] = null
		var k := e((t - 14.6) / 1.0)
		nam.quy = .85 * k * (1 - e((t - 16.7) / .6))
		nam.than_x = -.18 * k * (1 - e((t - 16.7) / .6))
		nam.pos = Vector3(.10, 0, -1.32)
		nam.sync()
		var p: Vector3 = nam._tay["R"][0]
		var kk := e((t - 15.2) / 1.0) * (1 - e((t - 16.7) / .5))
		var nghi := p + Vector3(0, -.58, 0)
		nam.tay_huong["R"] = (nghi + (that_hong - nghi) * kk) - p
		if 15.9 < t and t < 16.4:
			nam.tay_huong["R"] = nam.tay_huong["R"] + Vector3(sin(t * 30) * .03, sin(t * 23) * .03, 0)
		nam.tay["L"] = [.25, 0.0, .1]
		if t >= 16.4:
			nam.sync()
			chia.pos = nam.ban_tay("R") + Vector3(0, -.04, 0)
			chia.yaw = sin(t * 11) * .6
		if nghe < 16.4 and 16.4 <= t:
			play("leng", 1.0)
	if 17.4 <= t and t < 20.0:                # (Khoi) bo doan gio chia len xem: cam chia mo khoa luon
		nam.pos = Vector3(.30, 0, -1.30)
		nam.sync()
		var khoa := Vector3(.52, 1.05, -.88)
		var p: Vector3 = nam._tay["R"][0]
		var kk := e((t - 17.4) / 1.0)
		var nghi := p + Vector3(0, -.58, 0)
		nam.tay_huong["R"] = (nghi + (khoa - nghi) * kk) - p
		nam.sync()
		chia.pos = nam.ban_tay("R")
		chia.yaw = 0.0
		if nghe < 18.4 and 18.4 <= t:
			play("gat", 1.0)
		if nghe < 19.0 and 19.0 <= t:
			play("cua", .7)
	var mo_ := e((t - 19.0) / 1.2)
	N["cua"].yaw = -1.75 * mo_
	if t >= 20.0:
		nam.tay_huong["R"] = null
		chia.visible = false
		var k := t - 20.0
		if k < .7:
			nam.pos = Vector3(lerp_(.30, 0.0, k / .7), 0, lerp_(-1.30, .2, k / .7))
			nam.huong_ve(0, 1.0)
		else:
			nam.pos = Vector3(-(k - .7) * 4.4, 0, .6)
			nam.yaw = huong(-1, 0)
		nam.vung_tay = true
		nam.buoc_di(dt, 1.8)
		nam.tay["L"] = [0.0, 0.0, .1]
		nam.tay["R"] = [0.0, 0.0, .1]
		if int(t * 3.2) != int(nghe * 3.2):
			play("step", .7)
	if t < 11.2:
		cam_muot(Vector3(2.9, 1.55, 2.6), Vector3(-.2, 1.35, -.9), dt, 1.6)
	elif t < 14.6:
		cam_muot(Vector3(2.1, 1.3, 1.3), Vector3(-.1, 1.15, -.8), dt, 2.0)
	elif t < 17.2:
		cam_muot(Vector3(1.75, 1.25, .45), Vector3(.05, .60, -.80), dt, 2.2)
	elif t < 20.0:
		cam_muot(Vector3(2.3, 1.4, 1.4), Vector3(.4, 1.1, -1.0), dt, 2.0)
	else:
		cam_muot(Vector3(2.6, 1.55, 1.9), Vector3(nam.pos.x, 1.3, nam.pos.z), dt, 3.0)


func chay_nghi_le(dt: float) -> void:
	var z := lerp_(12.5, 5.4, e(t / 3.4))
	var bob := sin(t * 13) * .04 * (1 - e((t - 2.8) / .6))
	if t < 3.4 and int(t * 3.4) != int((t - dt) * 3.4):
		play("step", .8)
	var at := Vector3(0, .4, .9)
	if t < 4.6:
		pass
	elif t < 6.2:
		var k := e((t - 4.6) / .8)
		at = Vector3(lerp_(0, BAN[1].x, k), .9, lerp_(.9, BAN[1].y, k))
		if t > 5.4:
			var k2 := e((t - 5.4) / .8)
			at = Vector3(lerp_(BAN[1].x, BAN[0].x, k2), 1.0, lerp_(BAN[1].y, BAN[0].y, k2))
	else:
		at = Vector3(ac[1].pos.x * .5, 1.6, ac[1].pos.z * .5)
	cam_muot(Vector3(0, MAT + bob, z), at, dt, 4.0)
	var a0: KuNguoi = ac[0]
	a0.tay["R"] = [.9 + sin(t * 6) * .25, sin(t * 3) * .4, .1]
	a0.than_x = -.4
	for i in ac.size():
		var p: KuNguoi = ac[i]
		if t > 5.6 + i * .15:
			p.huong_ve(0, z, dt, 5)
			if i == 0:
				a0.quy = maxf(0.0, a0.quy - dt * 1.4)
				a0.than_x = -.4 * a0.quy
	if t - dt < 6.4 and 6.4 <= t:
		noi("Tên cầm đầu", "Mày đến đúng lúc ghê, tao đang thiếu đôi mắt.", 3.4)
	if t > 8.2:
		for p: KuNguoi in ac:
			p.huong_ve(0, z, dt, 6)
			var dx := 0 - p.pos.x
			var dz := z - p.pos.z
			var d := Vector2(dx, dz).length()
			if d > 2.4:
				p.pos.x += dx / d * dt * 1.2
				p.pos.z += dz / d * dt * 1.2
				p.buoc_di(dt, .8)
				p.vung_tay = true


# ------------------------------------------------------------ danh nhau
func bat_dau_danh() -> void:
	ten = "danh"
	canh_i = CANH.size()
	choi = true
	den = 0.0
	t = 0.0
	muc = "Đánh bọn chúng"
	vm = N["gay_vm"]
	vm.vm = true
	vung = -1.0
	vung_cd = 0.0
	trung = 0
	spawn_t = 2.0
	vay = false
	vay_t = 0.0
	pos = Vector3(0, 0, eye.z)
	eye_h = MAT
	giot = []
	tay_moc = N["tay_moc"]
	tay_moc.visible = false
	for p: KuNguoi in ac:
		ac_moi(p)


func ac_moi(p: KuNguoi) -> void:
	p.tt = "toi"
	p.cd = randf_range(.6, 1.4)
	p.nga_t = 0.0
	p.dam_t = -1.0
	p.tu_the()
	p.vung_tay = true
	p.spd = randf_range(.85, 1.15) * AC_SPD


func ac_them(z: float) -> bool:
	if du_cho.is_empty():
		return false
	var d: Dictionary = du_cho.pop_front()
	var p := ng_moi(d, "du.%d." % int(d["seed"]))
	p.c = randf_range(.98, 1.06)
	p.pos = Vector3(randf_range(-.6, .6), 0, z)
	p.yaw = 0.0
	p.visible = true
	ac.append(p)
	ac_moi(p)
	return true


func chay_danh(dt: float) -> void:
	var inp: Dictionary = g.inp
	if not vay:
		var rel: Vector2 = inp.get("look", Vector2.ZERO)
		yaw -= rel.x * g.K["DN_MOUSE_SENS"]
		pitch = clampf(pitch - rel.y * g.K["DN_MOUSE_SENS"], -1.3, 1.3)
		var mv: Vector2 = inp.get("move", Vector2.ZERO)
		if mv != Vector2.ZERO:
			mv = mv.normalized()
			var fx := -sin(yaw)
			var fz := -cos(yaw)
			var rx := cos(yaw)
			var rz := -sin(yaw)
			var spd := 4.0 if g.co_phim("sprint") else 2.8
			var nx := pos.x + (fx * mv.y + rx * mv.x) * spd * dt
			var nz := pos.z + (fz * mv.y + rz * mv.x) * spd * dt
			nx = clampf(nx, -7.6, 7.6)
			nz = clampf(nz, -7.6, 6.6 if absf(nx) > .7 else 12.0)
			for b in BAN:
				var dx: float = nx - b.x
				var dz: float = nz - b.y
				var d := Vector2(dx, dz).length()
				if d < .85:
					nx = b.x + dx / maxf(d, 1e-3) * .85
					nz = b.y + dz / maxf(d, 1e-3) * .85
			pos.x = nx
			pos.z = nz
			buoc_cam += dt * (11 if g.co_phim("sprint") else 8)
		vung_cd = maxf(0.0, vung_cd - dt)
		if g.co_phim("shoot") and vung_cd <= 0:
			vung = 0.0
			vung_cd = GAY_CD
			play("vut", .6)
		if t >= DANH_LAU or trung >= DANH_TRUNG:
			bat_dau_vay()
	if vung >= 0:
		var v0 := vung
		vung += dt / .34
		if v0 < .38 and .38 <= vung:
			gay_trung()
		if vung >= 1.0:
			vung = -1.0
	if not vay:
		spawn_t -= dt
		if spawn_t <= 0 and ac.size() < AC_MAX:
			spawn_t = 2.3
			ac_them(11.5)
	var px := pos.x
	var pz := pos.z
	for i in ac.size():
		ac_tick(ac[i], i, dt, px, pz)
	for i in ac.size():
		var a: KuNguoi = ac[i]
		for j in range(i + 1, ac.size()):
			var b: KuNguoi = ac[j]
			if a.tt == "nam" or b.tt == "nam":
				continue
			var dx := b.pos.x - a.pos.x
			var dz := b.pos.z - a.pos.z
			var d := Vector2(dx, dz).length()
			if 1e-3 < d and d < .62:
				var k := (.62 - d) / 2 / d
				a.pos.x -= dx * k
				a.pos.z -= dz * k
				b.pos.x += dx * k
				b.pos.z += dz * k
	for gd in giot.duplicate():
		var nd: NutP = gd["nd"]
		gd["v"].y -= 9.8 * dt
		nd.pos += gd["v"] * dt
		if nd.pos.y < .02:
			nd.pos.y = .02
			gd["v"] = Vector3.ZERO
		gd["t"] -= dt
		if gd["t"] <= 0:
			giot.erase(gd)
			khu.bo_ban(nd)
	if vay:
		vay_tick(dt)
	var bob := sin(buoc_cam) * .035
	eye = Vector3(pos.x, eye_h + bob, pos.z)
	sync_gay()


func ac_tick(p: KuNguoi, i: int, dt: float, px: float, pz: float) -> void:
	var dx := px - p.pos.x
	var dz := pz - p.pos.z
	var d := Vector2(dx, dz).length()
	if p.tt == "nam":
		p.nga_t += dt
		var k := e(p.nga_t / .55)
		p.nga = 1.45 * k
		p.y = .12 * k
		p.tay["L"] = [.4 * k, 0.0, .8 * k]
		p.tay["R"] = [.6 * k, 0.0, .9 * k]
		p.buoc_di(dt, 0.0)
		if p.nga_t > p.nam_lau and not vay:
			p.tt = "day"
			p.nga_t = 0.0
		return
	if p.tt == "day":
		p.nga_t += dt
		var k := 1 - e(p.nga_t / 1.1)
		p.nga = 1.45 * k
		p.y = .12 * k
		if p.nga_t > 1.1:
			p.tu_the()
			p.vung_tay = true
			p.tt = "toi"
		return
	if vay:
		return
	p.huong_ve(px, pz, dt, 6)
	if p.tt == "toi":
		if d > 1.05:
			var b := minf(d - 1.0, p.spd * dt)
			p.pos.x += dx / d * b
			p.pos.z += dz / d * b
			p.buoc_di(dt, 1.4)
			p.tay["R"] = [0.0, 0.0, .06]
		else:
			p.buoc_di(dt, 0.0)
			p.cd -= dt
			if p.cd <= 0:
				p.tt = "dam"
				p.dam_t = 0.0
	elif p.tt == "dam":
		p.dam_t += dt
		var k := p.dam_t
		p.vung_tay = false
		p.tay["R"] = [lerp_(.3, -.5, e(k / .35)) if k < .35 else lerp_(-.5, 1.55, e((k - .35) / .12)), 0.0, .1]
		if k - dt < .47 and .47 <= k:
			if d < 1.45:
				bi_dam()
		if k > .8:
			p.tt = "toi"
			p.cd = randf_range(1.1, 1.8)
			p.tay["R"] = [0.0, 0.0, .06]
			p.vung_tay = true


func gay_trung() -> void:
	var f := Vector3(-sin(yaw), 0, -cos(yaw))
	var best: KuNguoi = null
	var bd := 9.0
	for p: KuNguoi in ac:
		if p.tt in ["nam", "day"]:
			continue
		var v := Vector3(p.pos.x - pos.x, 0, p.pos.z - pos.z)
		var d := v.length()
		if d < GAY_TAM and (d < .5 or v.dot(f) / d > .55) and d < bd:
			best = p
			bd = d
	if best == null:
		return
	best.tt = "nam"
	best.nga_t = 0.0
	best.nam_lau = randf_range(3.2, 5.0)
	best.yaw = huong(pos.x - best.pos.x, pos.z - best.pos.z)
	best.pos.x += f.x * .25
	best.pos.z += f.z * .25
	play("dam", 1.0)
	play("toe", .7)
	lac = maxf(lac, .025)
	best.sync()
	var h := best.dau()
	for i in 16:
		var nd := khu.nhan_ban("giot")
		nd.visible = true
		nd.pos = h + Vector3(randf_range(-.08, .08), randf_range(-.08, .08), randf_range(-.08, .08))
		var v := Vector3(f.x * randf_range(1, 3) + randf_range(-1.2, 1.2), randf_range(.5, 3.2),
				f.z * randf_range(1, 3) + randf_range(-1.2, 1.2))
		giot.append({"nd": nd, "v": v, "t": randf_range(2.5, 5.0)})


func bi_dam() -> void:
	trung += 1
	play("dam", .9)
	lac = maxf(lac, .04)
	mau_do = minf(1.0, mau_do + .10)
	if mau.size() < 9:
		var x := randf_range(.03, .3) if randf() < .5 else randf_range(.7, .97)
		mau.append([x, randf_range(.05, .85), randf_range(.03, .07)])


func bat_dau_vay() -> void:
	vay = true
	vay_t = 0.0
	muc = ""
	vung = -1.0
	while ac.size() < 9:
		if not ac_them(9.0):
			break
	var a0 := yaw
	for i in ac.size():
		var p: KuNguoi = ac[i]
		var a := a0 + float(i) / ac.size() * 6.283
		p.vay_o = Vector2(pos.x - sin(a) * 1.5, pos.z - cos(a) * 1.5)
		p.tt = "vay"
	ac_moc = ac[0]


func vay_tick(dt: float) -> void:
	vay_t += dt
	var tt := vay_t
	var px := pos.x
	var pz := pos.z
	for i in ac.size():
		var p: KuNguoi = ac[i]
		if p.tt != "vay":
			p.tt = "vay"
			p.tu_the()
		var vo: Vector2 = p.vay_o
		var dx := vo.x - p.pos.x
		var dz := vo.y - p.pos.z
		var d := Vector2(dx, dz).length()
		if d > .05:
			var b := minf(d, 3.4 * dt)
			p.pos.x += dx / d * b
			p.pos.z += dz / d * b
			p.buoc_di(dt, 1.4)
		else:
			p.buoc_di(dt, 0.0)
		p.nga = maxf(0.0, p.nga - dt * 3)
		p.y = maxf(0.0, p.y - dt)
		p.huong_ve(px, pz, dt, 8)
		p.vung_tay = false
		var cui := e((tt - 1.0) / 1.2)
		p.than_x = -.28 * cui
		p.dau_x = -.50 * cui
		if p != ac_moc or tt < 3.6:
			var k := fmod(tt * 3.1 + i * .37, 1.0)
			p.tay["R"] = [lerp_(.4, 1.9, e(k / .4)) if k < .5 else 1.9 - 1.5 * (k - .5) * 2, 0.0, -.2]
			p.tay["L"] = [1.0 + .5 * sin(tt * 7 + i), 0.0, -.2]
	eye_h = lerp_(MAT, .40, e(tt / 1.3))
	if tt < 5.8:
		pitch += (lerp_(0.0, .62, e(tt / 1.6)) - pitch) * minf(1.0, dt * 4)
	if tt < 4.4 and int(tt * 3.3) != int((tt - dt) * 3.3):
		bi_dam()
		mau_do = minf(1.0, mau_do + .03)
	mo = e((tt - 2.2) / 3.0) * .5
	var p := ac_moc
	if tt >= 3.0:
		var a := atan2(p.vay_o.x - px, p.vay_o.y - pz)
		var r := lerp_(1.5, 1.05, e((tt - 3.0) / 1.0))
		p.vay_o = Vector2(px + sin(a) * r, pz + cos(a) * r)
	if tt >= 3.6:
		p.quy = e((tt - 3.6) / .8) * .8
		p.than_x = -.7
		p.sync()
		var ee := eye
		var f := Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
		var k := e((tt - 4.2) / 1.6)
		var p0: Vector3 = p._tay["R"][0]
		var hg := (ee - p0) / maxf(1e-3, (ee - p0).length())
		var dich := ee - hg * lerp_(.9, .22, k)
		p.tay_huong["R"] = dich - p0
		p.tay_huong["L"] = (ee + f * .35 + Vector3(0, .2, 0)) - p._tay["L"][0]
		tay_moc.visible = k > .05
		tay_moc.pos = dich
		tay_moc.Rm = Cua3Goc.huong_toi(hg) * Basis(Vector3.RIGHT, -PI / 2) * 1.4
		pitch += (.30 - pitch) * minf(1.0, dt * 2)
	if tt - dt < 5.8 and 5.8 <= tt:
		play("toe", 1.0)
		play("dam", .6)
	if tt >= 5.8:
		den = 1.0
		tay_moc.visible = false
	if tt >= 8.6:
		xong = true


func sync_gay() -> void:
	var R := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	var v := vung
	var a := 0.0
	if v >= 0:
		a = e(v / .32) if v < .4 else 1.0 - e((v - .55) / .45)
	var Rs := Basis(Vector3.BACK, .40 + .45 * a) * Basis(Vector3.RIGHT, -.40 - 1.35 * a)
	var off := Vector3(.25 - .15 * a, -.25 + .02 * a, -.50 - .06 * a)
	vm.pos = eye + R * off
	vm.Rm = R * Rs
	vm.visible = not vay


# ------------------------------------------------------------ ve
func frame() -> void:
	var y := yaw
	var p := pitch
	if lac > 0:
		y += sin(tong * 51) * lac
		p += sin(tong * 43) * lac
	var ds := sang.duplicate()
	ds.sort_custom(func(a, b): return (a["pos"] - eye).length_squared() < (b["pos"] - eye).length_squared())
	ds = ds.slice(0, 6)
	g.env.background_color = Color8(int(fog[1][0]), int(fog[1][1]), int(fog[1][2]))
	g.cam.position = eye
	g.cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)
	# mau phim cu: am vang nhe (nhan mau 255,236,206)
	for vat in khu.vats:
		vat.set_shader_parameter("nhan_mau", Vector3(1.0, 236.0 / 255.0, 206.0 / 255.0))
	g._dat_den(ds, eye, amb, fog, 2.2)
	khu.ap_het()
	g.mo_v = mo * 1.4 if mo > .02 else 0.0
	g.mo_kieu = "bop"


func hud_items() -> Array:
	var out := []
	if choi and not vay:
		out.append(["cross", false])
		g.slots = [{"id": "tay", "label": "Trống", "have": true}, {"id": "gay_sat", "label": "Gậy sắt", "have": true}]
		g.hand = {"L": 0, "R": 1}
		out.append(["hotbar"])
	if muc != "":
		out.append(["obj", muc])
	if loi != null and tong < loi[2]:
		out.append(["sub", [loi[0], loi[1], false]])
	return out


func _goc_toi() -> ImageTexture:
	if _vignette == null:
		var w := 64
		var h := 36
		var im := Image.create(w, h, false, Image.FORMAT_RGBA8)
		for yy in h:
			for xx in w:
				var r := sqrt(pow((xx - w / 2.0) / (w / 2.0), 2) + pow((yy - h / 2.0) / (h / 2.0), 2))
				var a := pow(clampf((r - .55) / .75, 0, 1), 1.6) * 200.0 / 255.0
				im.set_pixel(xx, yy, Color(0, 0, 0, a))
		_vignette = ImageTexture.create_from_image(im)
	return _vignette


func ve_hud(h, Wd: float, Hd: float) -> void:
	h.draw_texture_rect(_goc_toi(), Rect2(0, 0, Wd, Hd), false)
	if mo > .02:
		h.draw_rect(Rect2(0, 0, Wd, Hd), Color(0, 0, 0, 150.0 / 255.0 * mo))
	if mau_do > 0:
		h.draw_rect(Rect2(0, 0, Wd, Hd), Color(120 / 255.0, 0, 0, minf(.5, mau_do) * 120.0 / 255.0))
		for i in mau.size():
			var m: Array = mau[i]
			var rg := RandomNumberGenerator.new()
			rg.seed = i * 97 + int(m[0] * 1000)
			var rr: float = m[2] * Hd
			var cx: float = m[0] * Wd
			var cy: float = m[1] * Hd
			var c1 := Color8(118, 6, 10, 190)
			var c2 := Color8(100, 4, 8, 190)
			for _k in 7:
				var dx := rg.randf_range(-1, 1) * rr
				var dy := rg.randf_range(-1, 1) * rr * .7
				h.draw_circle(Vector2(cx + dx, cy + dy), maxf(2, rr * rg.randf_range(.25, .6)), c1)
			for _k in 3:
				var dx := rg.randf_range(-.7, .7) * rr
				var w_ := maxf(2, rr * .12)
				var h_ := rr * rg.randf_range(.8, 2.2)
				h.draw_rect(Rect2(cx + dx, cy, w_, h_), c2)
				h.draw_circle(Vector2(cx + dx + w_ / 2, cy + h_), w_, c2)
	if den > 0:
		h.draw_rect(Rect2(0, 0, Wd, Hd), Color(0, 0, 0, minf(1.0, den)))


# ============================================================ nguoi trong ki uc
class KuNguoi:
	const HIP := .86
	const THAN := .60
	const VAI := Vector2(.25, .53)
	const DUI := .44
	const TAY := .58
	var n := {}
	var nodes: Array = []
	var kieu := ""
	var co_vay := false
	var c := 1.0
	var pos := Vector3.ZERO
	var yaw := 0.0
	var visible := true
	var buoc := 0.0
	var di := 0.0
	var _tay := {}
	var _co := Vector3.ZERO
	var _dau := Vector3.ZERO
	var nga := 0.0
	var nghieng := 0.0
	var y := 0.0
	var than_x := 0.0
	var than_z := 0.0
	var dau_x := 0.0
	var dau_y := 0.0
	var dau_z := 0.0
	var tay := {}
	var dui := {}
	var cang := {}
	var ngoi := 0.0
	var quy := 0.0
	var tay_huong := {}
	var vung_tay := true
	# danh nhau
	var tt := ""
	var cd := 0.0
	var nga_t := 0.0
	var dam_t := -1.0
	var nam_lau := 4.0
	var spd := 2.0
	var vay_o := Vector2.ZERO

	func _init(N: Dictionary, tien_to: String, d: Dictionary) -> void:
		for k in ["than", "dau", "tayL", "tayR", "duiL", "duiR", "cangL", "cangR"]:
			n[k] = N[tien_to + k]
			nodes.append(n[k])
		kieu = d["kieu"]
		co_vay = d["co_vay"]
		c = d["c"]
		pos = Vector3(d["pos"][0], d["pos"][1], d["pos"][2])
		yaw = d["yaw"]
		tu_the()
		buoc = d["buoc"]
		ngoi = d["ngoi"]
		quy = d["quy"]
		than_x = d["than_x"]
		than_z = d["than_z"]
		dau_x = d["dau_x"]
		dau_y = d["dau_y"]
		dau_z = d["dau_z"]
		nga = d["nga"]
		y = d["y"]
		vung_tay = d["vung_tay"]
		for k in ["L", "R"]:
			var a: Array = d["tay"][k]
			tay[k] = [float(a[0]), float(a[1]), float(a[2])]
		sync()

	func tu_the() -> void:
		nga = 0.0
		nghieng = 0.0
		y = 0.0
		than_x = 0.0
		than_z = 0.0
		dau_x = 0.0
		dau_y = 0.0
		dau_z = 0.0
		tay = {"L": [0.0, 0.0, .06], "R": [0.0, 0.0, .06]}
		dui = {"L": 0.0, "R": 0.0}
		cang = {"L": 0.0, "R": 0.0}
		ngoi = 0.0
		quy = 0.0
		tay_huong = {"L": null, "R": null}
		vung_tay = true

	func huong_ve(x: float, z: float, dt := -1.0, toc := 6.0) -> void:
		var want := atan2(-(x - pos.x), -(z - pos.z))
		if dt < 0:
			yaw = want
			return
		var dy := fposmod(want - yaw + PI, TAU) - PI
		yaw += dy * minf(1.0, dt * toc)

	static func rx(a: float) -> Basis:
		return Basis(Vector3.RIGHT, a)

	static func ry(a: float) -> Basis:
		return Basis(Vector3.UP, a)

	static func rz(a: float) -> Basis:
		return Basis(Vector3.BACK, a)

	func sync() -> void:
		for nd in nodes:
			nd.visible = visible
		if not visible:
			return
		var a := di
		var w := buoc
		var sw := sin(w) * .55 * a
		var bob := absf(cos(w)) * .035 * minf(1.0, a)
		var y_off := y - ngoi * (HIP * c - .52) - quy * (HIP * c - .50)
		var Rr := ry(yaw) * rx(nga) * rz(nghieng)
		var P := pos + Vector3(0, y_off, 0)
		var hip := Vector3(0, HIP * c + bob, 0)
		var Rt := rx(than_x - quy * .12) * rz(than_z)
		_dat(n["than"], P, Rr, hip, Rt)
		var co_ := hip + Rt * Vector3(0, THAN * c, 0)
		_co = P + Rr * co_
		var Rd := Rt * ry(dau_y) * rx(dau_x) * rz(dau_z)
		_dat(n["dau"], P, Rr, co_, Rd)
		_dau = P + Rr * (co_ + Rd * Vector3(0, .21 * c, 0))
		for pr in [[-1.0, "L"], [1.0, "R"]]:
			var s: float = pr[0]
			var k: String = pr[1]
			var vai := hip + Rt * Vector3(s * VAI.x * c, VAI.y * c, 0)
			var nd: NutP = n["tay" + k]
			var tv: Array = tay[k]
			var vung := ((sw if k == "L" else -sw) * .9) if vung_tay else 0.0
			var h = tay_huong[k]
			if h != null:
				var Ra_w: Basis = Cua3Goc.huong_toi(h) * rx(PI / 2)
				nd.pos = P + Rr * vai
				nd.Rm = Ra_w * c
				_tay[k] = [nd.pos, Ra_w]
			else:
				var Ra := Rt * ry(tv[1]) * rx(tv[0] + vung) * rz(s * (tv[2] + (.13 if co_vay else 0.0)))
				_dat(nd, P, Rr, vai, Ra)
				_tay[k] = [nd.pos, Rr * Ra]
			var sd := sw * (.50 if co_vay else 1.0)
			var du: float = dui[k] + (sd if k == "R" else -sd) + ngoi * PI / 2 + quy * .15
			var ca: float = cang[k] - maxf(0.0, sin(w + (0.0 if k == "R" else PI))) \
					* (.38 if co_vay else .7) * a - ngoi * PI / 2 - quy * 1.72
			var hj := Vector3(s * .11 * c, HIP * c + bob, 0)
			var R1 := rx(du)
			_dat(n["dui" + k], P, Rr, hj, R1)
			var goi := hj + R1 * Vector3(0, -DUI * c, 0)
			_dat(n["cang" + k], P, Rr, goi, R1 * rx(ca))

	func _dat(nd: NutP, P: Vector3, Rr: Basis, p: Vector3, R: Basis) -> void:
		nd.pos = P + Rr * p
		nd.Rm = Rr * R * c

	func ban_tay(k: String, d := -1.0) -> Vector3:
		var p: Vector3 = _tay[k][0]
		var R: Basis = _tay[k][1]
		if d < 0:
			d = TAY
		return p + R * Vector3(0, -d * c, 0)

	func dau() -> Vector3:
		return _dau

	func tay_toi(k: String, dich: Vector3) -> void:
		var p: Vector3 = _tay[k][0]
		tay_huong[k] = dich - p

	func buoc_di(dt: float, toc := 1.0) -> void:
		di = minf(1.0, di + dt * 4) if toc > 0 else maxf(0.0, di - dt * 4)
		buoc += dt * (5.2 * maxf(toc, .3)) * (1.35 if co_vay else 1.0)
