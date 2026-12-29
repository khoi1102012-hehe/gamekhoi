class_name VatTeHinh
extends RefCounted
# Hinh moi cua Vat Te (cua 4, ban Godot): dung luoi bang code thay cho luoi cu trong c4.bin.
# Giu nguyen khung toa do cua tung bo phan (Ghep4 dat vi tri/xoay), chi thay hinh dang:
#   than  : xac nguoi gay tro xuong, khau va, lo suon + cot song, bung co "mieng" rang (cho yeu)
#   dau   : dau de nua thoi nua tro so, sung xoan, hoc mat do ruc   | ham: ham duoi + luoi the
#   cut   : vet cut co (giai doan 2, 3)    | tay/chan: tay nguoi dai, ngon nhu vuot
#   xuc / xchan / gan: xuc tu thit song thon dan
# Dinh kieu khu: mau o COLOR, do tu sang o UV.x.

var vx := PackedVector3Array()
var co := PackedColorArray()
var uv := PackedVector2Array()

const DA := Color(.43, .40, .33)        # da xac tai
const DA_THOI := Color(.31, .34, .24)   # mang thoi xanh
const DA_BAM := Color(.34, .23, .29)    # vet bam tim
const MAU := Color(.42, .04, .05)       # mau kho
const THIT := Color(.58, .15, .16)      # thit song
const THIT_TOI := Color(.30, .05, .07)
const XUONG := Color(.72, .66, .52)
const CHI := Color(.10, .06, .05)       # chi khau
const SUNG := Color(.24, .19, .15)
const SUNG2 := Color(.36, .30, .23)
const LONG := Color(.24, .20, .17)      # long de
const GI := Color(.38, .21, .12)        # dinh gi
const DO_RUC := Color(.95, .08, .04)


# ------------------------------------------------------------------ co ban
func tg(a: Vector3, b: Vector3, c: Vector3, m: Color, em := 0.0) -> void:
	vx.append(a)
	vx.append(b)
	vx.append(c)
	for i in 3:
		co.append(m)
		uv.append(Vector2(em, 0))


func mesh(vat: Material) -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vx
	arr[Mesh.ARRAY_COLOR] = co
	arr[Mesh.ARRAY_TEX_UV] = uv
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, vat)
	return m


static func bam(p: Vector3) -> float:
	# so gia ngau nhien 0..1 theo vi tri (on dinh moi lan dung)
	var h := sin(p.dot(Vector3(12.9898, 78.233, 37.719))) * 43758.5453
	return h - floor(h)


static func vet(p: Vector3, f := 1.0) -> float:
	# vet loang -1..1 (de to mang thoi, vet bam)
	return sin(p.x * 7.1 * f + 1.3) * sin(p.y * 8.7 * f + .7) * sin(p.z * 6.3 * f + 2.1)


static func mau_da(p: Vector3) -> Color:
	var c := DA
	var ban := vet(p + Vector3(.9, 2.3, 1.1), 3.1)
	if ban > .2:
		c = c.lerp(Color(.30, .27, .23), clampf((ban - .2) * 1.6, 0, .8))      # cau ban, dat bun
	var v := vet(p)
	if v > .25:
		c = c.lerp(DA_THOI, clampf((v - .25) * 2.2, 0, 1))
	var b := vet(p + Vector3(3.1, 1.7, .4), 1.6)
	if b > .45:
		c = c.lerp(DA_BAM, clampf((b - .45) * 2.5, 0, 1))
	return c


func _sac(m: Color, p: Vector3) -> Color:
	var s := .86 + .18 * bam(p)
	return Color(m.r * s, m.g * s, m.b * s)


func tg_mau(a: Vector3, b: Vector3, c: Vector3, mau, em := 0.0) -> void:
	var tam := (a + b + c) / 3.0
	var m: Color = mau.call(tam) if mau is Callable else mau
	tg(a, b, c, _sac(m, tam), em)


func cau(c: Vector3, r: Vector3, mau, nu := 10, nv := 7, run := 0.0, em := 0.0) -> void:
	# khoi cau / bau duc gho ghe
	var P := []
	for i in nv + 1:
		var lat := -PI / 2 + PI * i / nv
		var hang := []
		for j in nu:
			var lon := TAU * j / nu
			var d := Vector3(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon))
			var k := 1.0 + run * (bam(d * 3.7 + c) - .5)
			hang.append(c + Vector3(d.x * r.x, d.y * r.y, d.z * r.z) * k)
		P.append(hang)
	for i in nv:
		for j in nu:
			var j2 := (j + 1) % nu
			var a: Vector3 = P[i][j]
			var b: Vector3 = P[i][j2]
			var c2: Vector3 = P[i + 1][j2]
			var d2: Vector3 = P[i + 1][j]
			if i > 0:
				tg_mau(a, c2, b, mau, em)
			if i < nv - 1:
				tg_mau(a, d2, c2, mau, em)


func ong(pts: Array, rs: Array, mau, n := 6, nap := true, em := 0.0, det := 0.0) -> void:
	# ong uon theo cac diem, ban kinh tung diem (det: lam dep theo truc y)
	var rings := []
	var cnt := pts.size()
	for i in cnt:
		var p: Vector3 = pts[i]
		var d: Vector3
		if i == 0:
			d = pts[1] - p
		elif i == cnt - 1:
			d = p - pts[i - 1]
		else:
			d = pts[i + 1] - pts[i - 1]
		d = d.normalized()
		var up := Vector3.UP if absf(d.y) < .9 else Vector3.RIGHT
		var u := up.cross(d).normalized()
		var v := d.cross(u)
		var ring := []
		var r: float = rs[i]
		for j in n:
			var a := TAU * j / n
			ring.append(p + u * cos(a) * r + v * sin(a) * r * (1.0 - det))
		rings.append(ring)
	for i in cnt - 1:
		for j in n:
			var j2 := (j + 1) % n
			tg_mau(rings[i][j], rings[i][j2], rings[i + 1][j2], mau, em)
			tg_mau(rings[i][j], rings[i + 1][j2], rings[i + 1][j], mau, em)
	if nap:
		for e in [0, cnt - 1]:
			var tam: Vector3 = pts[e]
			for j in n:
				var j2 := (j + 1) % n
				if e == 0:
					tg_mau(tam, rings[e][j2], rings[e][j], mau, em)
				else:
					tg_mau(tam, rings[e][j], rings[e][j2], mau, em)


func khoi(c: Vector3, ax: Vector3, ay: Vector3, az: Vector3, mau, em := 0.0) -> void:
	# hop lech: ax/ay/az la nua canh theo 3 huong
	var P := []
	for i in 8:
		P.append(c + ax * (1 if i & 1 else -1) + ay * (1 if i & 2 else -1) + az * (1 if i & 4 else -1))
	for f in [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]]:
		tg_mau(P[f[0]], P[f[1]], P[f[2]], mau, em)
		tg_mau(P[f[0]], P[f[2]], P[f[3]], mau, em)


func chop(goc: Vector3, dinh: Vector3, r: float, mau, n := 4, em := 0.0) -> void:
	# chop nhon (rang, vuot, dinh)
	var d := (dinh - goc).normalized()
	var up := Vector3.UP if absf(d.y) < .9 else Vector3.RIGHT
	var u := up.cross(d).normalized()
	var v := d.cross(u)
	for j in n:
		var a := TAU * j / n
		var b := TAU * (j + 1) / n
		var p := goc + (u * cos(a) + v * sin(a)) * r
		var q := goc + (u * cos(b) + v * sin(b)) * r
		tg_mau(p, q, dinh, mau, em)
		tg_mau(q, p, goc, mau, em)


func khau(a: Vector3, b: Vector3, ra: Vector3) -> void:
	# duong chi khau tu a toi b, ra = huong phap tuyen be mat
	var d := b - a
	var L := d.length()
	var t := d / L
	var ngang := ra.cross(t).normalized()
	khoi((a + b) / 2 + ra * .004, t * L / 2, ngang * .004, ra * .005, Color(.22, .07, .07))
	var n := int(L / .05)
	for i in n + 1:
		var p := a + t * (L * i / maxf(1, n))
		khoi(p + ra * .006, t * .004, ngang * .02, ra * .005, CHI)


func khau_vong(c: Vector3, r: float, truc: Vector3, n := 12) -> void:
	var up := Vector3.UP if absf(truc.y) < .9 else Vector3.RIGHT
	var u := up.cross(truc).normalized()
	var v := truc.cross(u)
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		var p := c + (u * cos(a) + v * sin(a)) * r
		var q := c + (u * cos(b) + v * sin(b)) * r
		khau(p, q, (p - c).normalized())


# ------------------------------------------------------------------ bo phan
static func lung(z: float) -> float:
	# do cao mat lung tai z (theo ba khoi nguc / bung / hong ben duoi)
	var y := -1.0
	for e in [[1.0, .06, .29, .46], [.55, .02, .20, .30], [.05, -.02, .20, .22]]:
		var k: float = (z - e[0]) / e[3]
		if absf(k) < 1.0:
			y = maxf(y, e[1] + e[2] * sqrt(1.0 - k * k))
	return y


static func than_mesh(vat: Material) -> ArrayMesh:
	var b := VatTeHinh.new()
	var da := Callable(VatTeHinh, "mau_da")
	var nguc := func(p: Vector3) -> Color:
		# khe giua cac xuong suon tham lai cho suon noi len
		if p.z > .62 and p.z < 1.30 and p.y < .30 and absf(p.x) > .10:
			return mau_da(p).lerp(Color(.16, .10, .09), .65)
		return mau_da(p)
	b.cau(Vector3(0, .06, 1.0), Vector3(.36, .29, .46), nguc, 12, 8, .07)        # nguc
	b.cau(Vector3(0, .02, .55), Vector3(.24, .20, .30), da, 10, 7, .10)          # bung lep kep
	b.cau(Vector3(0, -.02, .05), Vector3(.28, .20, .22), da, 10, 7, .08)         # hong
	# xuong ba vai nho len
	for sx in [-1.0, 1.0]:
		b.cau(Vector3(sx * .17, .27, 1.13), Vector3(.12, .05, .14), da, 7, 4, .15)
		b.ong([Vector3(sx * .06, .31, 1.22), Vector3(sx * .27, .26, 1.08)], [.02, .016], XUONG, 4)
	# co (noi voi dau de)
	b.ong([Vector3(0, .08, 1.30), Vector3(0, .16, 1.45), Vector3(0, .20, 1.56)], [.18, .14, .12], da, 8, false)
	b.khau_vong(Vector3(0, .19, 1.52), .125, Vector3(0, .25, 1).normalized(), 10)
	# xuong suon chia ra hai ben
	for k in 5:
		var z := .74 + k * .12
		var s := sqrt(maxf(0.0, 1.0 - pow((z - 1.0) / .46, 2)))
		for sx in [-1.0, 1.0]:
			var pts := []
			var rs := []
			for i in 8:
				var a := deg_to_rad(84.0 - i * 21.0)
				var phong := 1.07 + .03 * sin(i * 1.3 + k)
				pts.append(Vector3(sx * cos(a) * .36 * s * phong, .06 + sin(a) * .29 * s * phong, z - .02 * i * (1 - k * .2)))
				rs.append(.026 if i in [1, 2, 3, 4, 5] else .017)
			b.ong(pts, rs, XUONG, 5, true)
	# cot song gho len doc lung
	var z0 := -.12
	while z0 < 1.40:
		var y := lung(z0)
		b.khoi(Vector3(0, y + .015, z0), Vector3(.035, 0, 0), Vector3(0, .03, 0), Vector3(0, 0, .03), XUONG)
		b.chop(Vector3(0, y + .03, z0), Vector3(0, y + .085, z0 - .03), .022, XUONG)
		for sx in [-1.0, 1.0]:
			b.khoi(Vector3(sx * .05, y + .005, z0), Vector3(.022, 0, 0), Vector3(0, .012, 0), Vector3(0, 0, .014), XUONG)
		z0 += .115
	# khop vai + hong (cho tay chan khau vao)
	for o in Ghep4.VAI + Ghep4.HONG:
		var p: Vector3 = o
		var sx := signf(p.x)
		b.cau(p + Vector3(-sx * .04, .01, 0), Vector3(.09, .085, .09), da, 7, 5, .12)
	# cai "mieng" o bung: cho yeu (lat ngua la ban vao day)
	var bm := Vector3(0, -.235, .60)
	b.cau(bm, Vector3(.15, .035, .21), THIT_TOI, 10, 4, 0.0, 1.3)
	for i in 14:
		var a := TAU * i / 14
		var p := bm + Vector3(cos(a) * .15, -.01, sin(a) * .21)
		var vao := (bm - p).normalized()
		b.chop(p, p + vao * .07 + Vector3(0, -.035, 0), .016, XUONG)           # rang nhon chia vao trong
		var ngoai := -vao
		b.tg_mau(p + ngoai * .0 + Vector3(0, .01, 0), p + ngoai * .09 + Vector3(0, -.05, .03),
				p + ngoai * .09 + Vector3(0, -.05, -.03), da)                          # mep da rach
	# vai duong khau lech (cho cac mieng xac bi khau lai)
	for d in [[-.20, .20, .10, .45], [.05, .62, .22, .88], [-.10, 1.20, -.26, 1.36], [.16, .30, .25, .10]]:
		var a := Vector3(d[0], 0, d[1])
		var q := Vector3(d[2], 0, d[3])
		a.y = lung(a.z) - absf(a.x) * .35
		q.y = lung(q.z) - absf(q.x) * .35
		b.khau(a, q, Vector3(signf(a.x + q.x) * .3, 1, 0).normalized())
	# dau an hien te khac tren lung, phat sang do
	var tam := Vector3(0, lung(1.0) - .005, 1.0)
	for i in 10:
		var a1 := TAU * i / 10
		var a2 := TAU * (i + 1) / 10
		var p := tam + Vector3(cos(a1) * .17, 0, sin(a1) * .17)
		var q := tam + Vector3(cos(a2) * .17, 0, sin(a2) * .17)
		p.y = lung(p.z) + .004
		q.y = lung(q.z) + .004
		b.khoi((p + q) / 2, (q - p) / 2, Vector3(0, .006, 0), (q - p).cross(Vector3.UP).normalized() * .009, DO_RUC, 1.8)
	for a in [PI / 2, PI / 2 + TAU / 3, PI / 2 + 2 * TAU / 3]:
		var p := tam + Vector3(cos(a) * .16, 0, sin(a) * .16)
		var q := tam + Vector3(cos(a + PI) * .05, 0, sin(a + PI) * .05)
		p.y = lung(p.z) + .006
		q.y = lung(q.z) + .006
		b.khoi((p + q) / 2, (q - p) / 2, Vector3(0, .006, 0), (q - p).cross(Vector3.UP).normalized() * .009, DO_RUC, 1.8)
	# day thung troi vat te (quan quanh nguc va bung)
	var thung := func(p: Vector3) -> Color:
		return Color(.46, .36, .22) if int((p.x + p.y + p.z) * 34.0) % 2 else Color(.34, .26, .15)
	for d in [[1.08, .36, .29, .06, 1.0], [.86, .37, .29, .06, .95], [.55, .245, .205, .02, 1.0]]:
		var pts := []
		var rs := []
		for i in 17:
			var a := TAU * i / 16
			pts.append(Vector3(cos(a) * d[1] * 1.02, d[3] + sin(a) * d[2] * 1.03, d[0] + .03 * sin(a * 2.0)))
			rs.append(.017)
		b.ong(pts, rs, thung, 5, false)
	b.ong([Vector3(.30, .18, 1.08), Vector3(.33, .05, .97), Vector3(.30, -.08, .86)], [.016, .016, .016], thung, 5)
	b.ong([Vector3(.20, -.05, .55), Vector3(.30, -.26, .58), Vector3(.33, -.42, .62)], [.015, .013, .01], thung, 5)   # dau day lung lang
	# vai liem do rach treo tren lung
	for d in [[-.16, .42, -1.0], [.14, .70, 1.0], [-.06, 1.12, -1.0], [.22, .25, 1.0]]:
		var z: float = d[1]
		var sx: float = d[2]
		var g := Vector3(d[0], lung(z) + .01, z)
		var c1 := Color(.52, .06, .07)
		var c2 := Color(.36, .04, .05)
		var w := .09
		var dai := .30 + .12 * bam(Vector3(z, 1, 2))
		var p1 := g + Vector3(sx * .17, -.05, 0)
		var p2 := g + Vector3(sx * .26, -dai, .03)
		b.tg_mau(g + Vector3(0, 0, -w), p1 + Vector3(0, 0, -w), p1 + Vector3(0, 0, w), c1)
		b.tg_mau(g + Vector3(0, 0, -w), p1 + Vector3(0, 0, w), g + Vector3(0, 0, w), c1)
		b.tg_mau(p1 + Vector3(0, 0, -w), p2 + Vector3(0, 0, -w * .7), p2 + Vector3(0, 0, w * .4), c2)
		b.tg_mau(p1 + Vector3(0, 0, -w), p2 + Vector3(0, 0, w * .4), p1 + Vector3(0, 0, w), c2)
		b.tg_mau(p2 + Vector3(0, 0, -w * .7), p2 + Vector3(sx * .02, -.07, -w * .2), p2 + Vector3(0, 0, w * .4), c2)
	# dinh gi dong vao lung
	for d in [[-.17, .38, -.4], [.20, .62, .5], [-.10, 1.28, -.2], [.24, 1.05, .7]]:
		var p := Vector3(d[0], lung(d[1]) - .03, d[1])
		var ra := Vector3(d[2], 1.0, -.3).normalized()
		b.ong([p, p + ra * .17], [.013, .011], GI, 4)
		b.khoi(p + ra * .17, Vector3(.03, 0, 0), ra * .008, Vector3(0, 0, .03), GI)
		b.cau(p + Vector3(0, -.01, 0), Vector3(.035, .012, .035), MAU, 6, 3)
	# vet mau chay
	for i in 9:
		var z := .1 + bam(Vector3(i, 2, 3)) * 1.2
		var sx := 1.0 if i % 2 else -1.0
		var y := lung(z) * .6
		b.khoi(Vector3(sx * (.25 + .05 * bam(Vector3(i, 1, 1))), y, z), Vector3(.02, 0, 0), Vector3(0, .09, 0), Vector3(0, 0, .015), MAU)
	return b.mesh(vat)


static func dau_mesh(vat: Material) -> ArrayMesh:
	var b := VatTeHinh.new()
	var long_ := func(p: Vector3) -> Color:
		var c := LONG
		if vet(p, 2.6) > .35:
			c = c.lerp(THIT_TOI, .75)              # mang long tuot, lo thit
		return c
	var mom_mau := func(p: Vector3) -> Color:
		if p.y > .17 and p.z > .30 and vet(p, 3.0) < .45:
			return XUONG                          # so tro ra
		return LONG.lerp(THIT_TOI, .5) if vet(p, 2.2) > 0 else LONG
	# co + so
	b.ong([Vector3(0, .16, -.08), Vector3(0, .22, .06)], [.11, .13], long_, 8, false)
	b.khau_vong(Vector3(0, .17, -.045), .112, Vector3(0, .3, 1).normalized(), 10)
	b.cau(Vector3(0, .30, .10), Vector3(.16, .15, .17), long_, 12, 8, .05)
	b.cau(Vector3(0, .30, .22), Vector3(.145, .125, .15), long_, 12, 8, .03)       # tran noi so voi mom (khong ho)
	# mom de: ngan, tron, thon dan
	var mom := []
	var rs := []
	for k in 7:
		var s_ := k / 6.0
		mom.append(Vector3(0, lerpf(.28, .155, s_) - .02 * sin(s_ * PI), lerpf(.13, .62, s_)))
		rs.append(lerpf(.115, .052, pow(s_, 1.2)) * (.85 if k == 0 else 1.0))     # khuc dau chim trong tran
	b.ong(mom, rs, mom_mau, 9, true, 0.0, .12)
	for sx in [-1.0, 1.0]:
		b.cau(Vector3(sx * .025, .165, .62), Vector3(.014, .01, .008), CHI, 5, 3)          # lo mui
	# rang tren lo ra
	for k in 6:
		var s_ := (k + 1.5) / 8.0
		var z := lerpf(.20, .62, s_)
		var yc := lerpf(.28, .155, s_) - .02 * sin(s_ * PI)
		var r := lerpf(.125, .052, pow(s_, 1.2)) * .88
		for sx in [-1.0, 1.0]:
			var g := Vector3(sx * r * .55, yc - r * .78, z)
			b.chop(g, g + Vector3(0, -.055 - .025 * (k % 2), .008), .012, XUONG)
	# hoc mat sau hoam + con nguoi do ruc
	for sx in [-1.0, 1.0]:
		# hoc mat lom sat mat tran (khong loi ra ngoai), con nguoi do nam trong hoc
		b.cau(Vector3(sx * .127, .332, .262), Vector3(.016, .044, .05), CHI, 8, 5)
		b.cau(Vector3(sx * .134, .332, .268), Vector3(.010, .022, .024), DO_RUC, 7, 5, 0.0, 2.4)
		b.khoi(Vector3(sx * .1445, .332, .268), Vector3(.002, 0, 0), Vector3(0, .016, 0), Vector3(0, 0, .0035), Color(.08, 0, 0))   # dong tu doc
		# go may nho, bam sat so
		b.ong([Vector3(sx * .085, .392, .20), Vector3(sx * .105, .385, .26), Vector3(sx * .09, .375, .31)], [.018, .02, .014], long_, 5)
	# sung xoan kieu cuu duc
	for sx in [-1.0, 1.0]:
		var pts := []
		var rr := []
		for i in 18:
			var s_ := i / 17.0
			var a := s_ * PI * 1.7
			var r := .18 * (1.0 - .4 * s_)
			pts.append(Vector3(sx * (.11 + .22 * s_), .40 + r * sin(a), .10 - r * (1.0 - cos(a))))
			rr.append(lerpf(.056, .011, s_))
		b.ong(pts, rr, func(p: Vector3) -> Color:
			return SUNG if int(p.length() * 55) % 2 else SUNG2, 7, true)
	# tai rach ru xuong duoi sung
	for sx in [-1.0, 1.0]:
		b.ong([Vector3(sx * .14, .30, .04), Vector3(sx * .23, .22, .02), Vector3(sx * .26, .12, .03)], [.03, .026, .01], long_, 5, true, 0.0, .55)
	# rau de bet mau
	for k in 4:
		var x := -.03 + k * .02
		var g := Vector3(x, .17, .26 + .02 * (k % 2))
		b.chop(g, g + Vector3(x * .5, -.13 - .03 * (k % 2), -.02), .022, LONG.lerp(MAU, .4 * (k % 2)), 5)
	# mau va da rach lung lang o gay co
	for i in 7:
		var a := TAU * i / 7
		var p := Vector3(cos(a) * .11, .16 + sin(a) * .11, -.08)
		b.tg_mau(p, p + Vector3(cos(a + .4) * .03, -.10, -.02), p + Vector3(cos(a - .4) * .03, -.08, -.03), MAU if i % 2 else long_)
	return b.mesh(vat)


static func ham_mesh(vat: Material) -> ArrayMesh:
	var b := VatTeHinh.new()
	b.ong([Vector3(0, -.02, 0), Vector3(0, -.045, .20), Vector3(0, -.04, .40)], [.075, .06, .038], func(p: Vector3) -> Color:
		return XUONG if vet(p, 3.0) < .3 else LONG.lerp(THIT_TOI, .5), 7, true, 0.0, .3)
	for k in 6:
		var z := .14 + k * .05
		for sx in [-1.0, 1.0]:
			var g := Vector3(sx * .03, -.02, z)
			b.chop(g, g + Vector3(0, .05, .005), .011, XUONG)
	# luoi the dai, mau me
	b.ong([Vector3(0, -.01, .08), Vector3(0, -.02, .30), Vector3(.02, -.08, .46), Vector3(.03, -.17, .52)],
			[.03, .028, .022, .012], THIT, 6, true, .25, .5)
	return b.mesh(vat)


static func cut_mesh(vat: Material) -> ArrayMesh:
	var b := VatTeHinh.new()
	b.cau(Vector3(0, 0, .03), Vector3(.16, .16, .06), THIT, 10, 5, .2, .5)
	b.ong([Vector3(0, .03, .0), Vector3(0, .04, .14)], [.035, .028], XUONG, 6)
	b.cau(Vector3(0, .04, .15), Vector3(.045, .035, .03), XUONG, 6, 4)
	for i in 10:
		var a := TAU * i / 10
		var p := Vector3(cos(a) * .15, sin(a) * .15, .02)
		var ra := Vector3(cos(a), sin(a), 0)
		b.tg_mau(p - ra * .02, p + ra * .03 + Vector3(0, 0, .08 + .04 * (i % 2)), p + ra.rotated(Vector3.BACK, .5) * .05, Callable(VatTeHinh, "mau_da"))
	return b.mesh(vat)


static func tay_mesh(vat: Material, doan: int, i: int) -> ArrayMesh:
	# doan 0: canh tay tren, 1: canh tay duoi. Dai 1 theo +z (Ghep4 keo gian)
	var b := VatTeHinh.new()
	var da := Callable(VatTeHinh, "mau_da")
	var r0 := .060 if doan == 0 else .050
	var r1 := .046 if doan == 0 else .034
	var pts := [Vector3(0, 0, 0), Vector3(0, .005, .12), Vector3(0, .01, .5), Vector3(0, 0, .88), Vector3(0, 0, 1)]
	var rs := [r0 * 1.05, r0, (r0 + r1) / 2 * .9, r1, r1 * 1.15]
	if i >= 2 and doan == 1:
		# tay giua: thit tuot het, tro xuong
		b.ong(pts, [r1, r1 * .8, r1 * .7, r1 * .8, r1], XUONG, 5)
		b.ong([Vector3(.015, .01, .15), Vector3(.02, .015, .55)], [.022, .012], THIT, 5)
	else:
		b.ong(pts, rs, da, 7)
	if doan == 0:
		b.khau_vong(Vector3(0, 0, .1), r0 * 1.05, Vector3(0, 0, 1), 7)
	b.cau(Vector3(0, 0, 1), Vector3(r1 * 1.25, r1 * 1.25, .05), XUONG if doan == 0 else da, 6, 4)
	return b.mesh(vat)


static func ban_tay_mesh(vat: Material) -> ArrayMesh:
	var b := VatTeHinh.new()
	var da := Callable(VatTeHinh, "mau_da")
	b.khoi(Vector3(0, .0, .05), Vector3(.045, 0, 0), Vector3(0, .016, 0), Vector3(0, 0, .055), da)
	for k in 4:
		var x := -.033 + k * .022
		var dai := 1.0 + .15 * (1 - absf(k - 1.5) / 1.5)
		var p0 := Vector3(x, 0, .10)
		var p1 := Vector3(x * 1.3, .012, .10 + .09 * dai)
		var p2 := Vector3(x * 1.6, -.03, .10 + .17 * dai)
		var p3 := Vector3(x * 1.7, -.07, .10 + .21 * dai)
		b.ong([p0, p1, p2, p3], [.012, .010, .008, .007], da, 4)
		b.chop(p3, p3 + Vector3(0, -.035, .025), .007, CHI)                   # mong vuot den
	b.ong([Vector3(-.045, 0, .04), Vector3(-.08, -.01, .10), Vector3(-.10, -.05, .14)], [.012, .009, .007], da, 4)
	b.chop(Vector3(-.10, -.05, .14), Vector3(-.11, -.08, .17), .007, CHI)
	return b.mesh(vat)


static func chan_mesh(vat: Material, doan: int) -> ArrayMesh:
	var b := VatTeHinh.new()
	var da := Callable(VatTeHinh, "mau_da")
	var r0 := .080 if doan == 0 else .058
	var r1 := .060 if doan == 0 else .040
	b.ong([Vector3(0, 0, 0), Vector3(0, .01, .4), Vector3(0, 0, .85), Vector3(0, 0, 1)], [r0, r0 * .95, r1, r1 * 1.1], da, 7)
	if doan == 0:
		b.khau_vong(Vector3(0, 0, .08), r0, Vector3(0, 0, 1), 8)
	else:
		# ban chan veo, keo le
		b.khoi(Vector3(0, -.03, 1.0), Vector3(.045, 0, 0), Vector3(0, .03, 0), Vector3(0, 0, .07), da)
	b.cau(Vector3(0, 0, 1), Vector3(r1 * 1.2, r1 * 1.2, .05), da, 6, 4)
	return b.mesh(vat)


static func xuc_mesh(vat: Material, k: int, n: int, loai: String) -> ArrayMesh:
	# mot khuc xuc tu (dai 1 theo +z), thon dan tu goc (k = 0) toi ngon
	var b := VatTeHinh.new()
	var rg: Array = {"xuc": [.085, .026], "xchan": [.11, .045], "gan": [.035, .02]}[loai]
	var r0: float = lerpf(rg[0], rg[1], float(k) / n)
	var r1: float = lerpf(rg[0], rg[1], float(k + 1) / n)
	var thit := func(p: Vector3) -> Color:
		var c := THIT if loai != "xchan" else Color(.44, .11, .13)
		return c.lerp(THIT_TOI, .55) if int((p.z + .07) * 8.0) % 2 == 0 else c
	b.ong([Vector3(0, 0, -.04), Vector3(0, 0, .5), Vector3(0, 0, 1.04)], [r0, (r0 + r1) / 2 * 1.06, r1], thit, 7, false, .15)
	if loai != "gan":
		for z in [.25, .6, .9]:
			var r: float = lerpf(r0, r1, z)
			b.cau(Vector3(0, -r * .9, z), Vector3(r * .38, r * .2, r * .38), Color(.86, .64, .60), 5, 3)
	if loai == "xchan" and k == n - 1:
		b.chop(Vector3(0, 0, .9), Vector3(0, 0, 1.35), r1 * 1.1, XUONG, 5)   # mong xuong cam xuong dat
	return b.mesh(vat)


static func mat_mesh(vat: Material) -> ArrayMesh:
	# con mat moc o vet cut co: nhan cau do ruc + dong tu den
	var b := VatTeHinh.new()
	b.cau(Vector3.ZERO, Vector3(.034, .03, .03), Color(.92, .78, .66), 7, 5)
	b.cau(Vector3(0, 0, .016), Vector3(.022, .02, .018), DO_RUC, 6, 4, 0.0, 2.4)
	b.khoi(Vector3(0, 0, .033), Vector3(.004, 0, 0), Vector3(0, .016, 0), Vector3(0, 0, .002), Color(.05, 0, 0))
	return b.mesh(vat)


static func ap_dung(g, vat: Material) -> void:
	# thay hinh cho tat ca bo phan cua mot Ghep4
	g.than.mi.mesh = than_mesh(vat)
	g.dau.mi.mesh = dau_mesh(vat)
	g.ham.mi.mesh = ham_mesh(vat)
	g.cut.mi.mesh = cut_mesh(vat)
	var bt := ban_tay_mesh(vat)
	for i in g.tay.size():
		g.tay[i][0].mi.mesh = tay_mesh(vat, 0, i)
		g.tay[i][1].mi.mesh = tay_mesh(vat, 1, i)
		g.tay[i][2].mi.mesh = bt
	for c in g.chan:
		c[0].mi.mesh = chan_mesh(vat, 0)
		c[1].mi.mesh = chan_mesh(vat, 1)
	for x in g.xuc:
		for k in x.nodes.size():
			x.nodes[k].mi.mesh = xuc_mesh(vat, k, x.nodes.size(), "xuc")
	for x in g.xchan:
		for k in x.nodes.size():
			x.nodes[k].mi.mesh = xuc_mesh(vat, k, x.nodes.size(), "xchan")
	for k in g.gan.nodes.size():
		g.gan.nodes[k].mi.mesh = xuc_mesh(vat, k, g.gan.nodes.size(), "gan")
