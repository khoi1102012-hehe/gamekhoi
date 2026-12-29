class_name ChuaQuyHinh
extends VatTeHinh
# Hinh moi cua Chua Quy (cua 5, ban Godot), dung bang code thay luoi cu trong c5.bin:
#   mat     : mat quy khong lo chim trong bong toi: sung cong, go may nhau, hai hoc mat tam
#             giac (giu dang cu) voi dom do ruc, vet nut than hong chay, mieng cuoi rang nhon,
#             khoi den toa ra phia sau. Mat ngo ve +Z. mat_mesh(k, nham): k = 1 dang cuoi,
#             nham = 1 nham mat. Moi (k, nham) cung so dinh, cung thu tu -> tron dan duoc.
#   tay     : canh tay dai 1 don vi doc +Z (goc o mieng quy), keo dai bang Rm.
#   tay_bop : ban tay chu C siet co (truc +Z huong vao nguoi choi, Y len).

const DEN := Color(.16, .08, .08)       # da chay sam
const DEN2 := Color(.24, .11, .09)
const SUNG_Q := Color(.36, .29, .23)
const SUNG_Q2 := Color(.21, .16, .13)
const THAN := Color(1.0, .32, .07)        # than hong
const RANG := Color(.66, .58, .46)
const MONG := Color(.05, .02, .02)
const MIENG_SANG := Color(.85, .12, .05)
const DZ_MAT := .25                        # day hoc mat ra truoc cho khoi chim vao da mat

const HEAD_C := Vector3(0, -.45, -1.2)
const HEAD_R := Vector3(2.2, 2.1, 1.35)


static func mat_z(x: float, y: float) -> float:
	# do noi cua be mat mat quy tai (x, y)
	var u := 1.0 - pow(x / HEAD_R.x, 2) - pow((y - HEAD_C.y) / HEAD_R.y, 2)
	return HEAD_C.z + HEAD_R.z * sqrt(maxf(0.0, u))


static func mau_mat(p: Vector3) -> Color:
	var c := DEN
	var v := vet(p, 1.7)
	if v > .15:
		c = c.lerp(DEN2, clampf((v - .15) * 2.0, 0, 1))
	var r := vet(p + Vector3(1.7, .3, 2.2), 3.3)
	if r > .55:
		c = c.lerp(Color(.24, .07, .05), clampf((r - .55) * 3.0, 0, .9))   # vet bong do am i
	return c


static func vien_mat(sx: float, k: float, nham: float) -> Array:
	# vien hoc mat tam giac nhu ban cu (18 diem), k = cuoi, nham = mi dong lai
	var T1 := Vector2(.35, .30)
	var T2 := Vector2(1.70, .30)
	var D := Vector2(1.02, -.80)
	var pts := []
	for i in 8:
		var t := i / 7.0
		pts.append(Vector2(lerpf(T1.x, T2.x, t), T1.y + k * (.30 * sin(PI * t) - .06)))
	for i in range(1, 6):
		pts.append(T2.lerp(D, i / 5.0))
	for i in range(1, 5):
		pts.append(D.lerp(T1, i / 5.0))
	for i in range(8, pts.size()):
		var p: Vector2 = pts[i]
		var u := (p.x - T1.x) / (T2.x - T1.x)
		var ytren := T1.y + k * (.30 * sin(PI * u) - .06)
		if k > 0:
			var ycuoi := ytren - .10 - .20 * sin(PI * u)
			p.y += (ycuoi - p.y) * k
		p.y += (ytren - .02 - p.y) * nham                # mi duoi keo len sat mi tren
		pts[i] = p
	var out := []
	for p in pts:
		out.append(Vector2(sx * p.x, p.y))
	return out


func than_nut(pts: Array, r := .022, em := 2.4) -> void:
	# vet nut than hong chay tren mat da (pts la Vector2 x,y -> bam theo be mat)
	var p3 := []
	var rs := []
	for i in pts.size():
		var q: Vector2 = pts[i]
		p3.append(Vector3(q.x, q.y, mat_z(q.x, q.y) + .015))
		rs.append(r * (1.0 - .6 * absf(i - (pts.size() - 1) * .5) / maxf(1.0, pts.size() * .5)))
	ong(p3, rs, THAN, 4, false, em)


static func cq_mat(vat: Material, k := 0.0, nham := 0.0) -> ArrayMesh:
	var b := ChuaQuyHinh.new()
	b._mat(k, nham)
	return b.mesh(vat)


func _mat(k: float, nham: float) -> void:
	# ---- dau + ham
	cau(HEAD_C, HEAD_R, mau_mat, 18, 12, .04, .12)
	cau(Vector3(0, -1.85, -.95), Vector3(1.45, .75, 1.0), mau_mat, 14, 8, .05, .12)
	cau(Vector3(0, -2.25, -.75), Vector3(.95, .75, .8), mau_mat, 12, 7, .06, .12)          # cam nhon dai xuong
	chop(Vector3(0, -2.75, -.45), Vector3(0, -3.35, -.2), .32, mau_mat, 6, .12)
	for sx in [-1.0, 0.0, 1.0]:
		chop(Vector3(sx * .45, -2.55, -.55), Vector3(sx * .6, -3.0, -.4), .09, SUNG_Q2, 5, .18)   # gai xuong duoi cam
	for sx in [-1.0, 1.0]:
		cau(Vector3(sx * 1.3, -.95, -.18), Vector3(.55, .30, .36), mau_mat, 10, 6, .06, .14)   # go ma
		cau(Vector3(sx * 1.85, -.1, -.75), Vector3(.45, .7, .55), mau_mat, 9, 6, .06, .12)     # thai duong
	# ---- go may nhau giu (cuoi thi dau trong may nhuong len)
	for sx in [-1.0, 1.0]:
		var pts := []
		var rs := []
		for i in 7:
			var t := i / 6.0
			var x := lerpf(.18, 1.95, t)
			var y := lerpf(.40 + .16 * k, .66, t) + .08 * sin(PI * t)
			pts.append(Vector3(sx * x, y, mat_z(x, y) + .12))
			rs.append(lerpf(.15, .08, t))
		ong(pts, rs, mau_mat, 7, true, .16, .45)
	# ---- song mui kieu so + hai lo mui khe
	ong([Vector3(0, .25, mat_z(0, .25) + .2), Vector3(0, -.35, mat_z(0, -.35) + .16), Vector3(0, -.78, mat_z(0, -.78) + .12)],
			[.12, .1, .08], mau_mat, 6, true, .14, .2)
	for sx in [-1.0, 1.0]:
		var c := Vector3(sx * .17, -.86, mat_z(.17, -.86) + .09)
		khoi(c, Vector3(.025, -.01 * sx, 0), Vector3(.01 * sx, .08, 0), Vector3(0, 0, .03), Color(.02, .01, .01))
	# ---- hai hoc mat tam giac (giu dang mat cu)
	for sx in [-1.0, 1.0]:
		var vien := vien_mat(sx, k, nham)
		var n := vien.size()
		var y0 := vien_mat(sx, 0.0, 0.0)
		var cx: float = sx * (.35 + 1.70) / 2 * .98
		var cy := 0.0
		for p in y0:
			cy += p.y
		cy = cy / n + .02
		if k > 0:
			cy += (.30 + .24 - .14 - cy) * k
		cy += (.28 - cy) * nham
		var ngoai := []
		for p in vien:
			ngoai.append(Vector2(cx + (p.x - cx) * 1.16, cy + (p.y - cy) * 1.16 + .02))
		for i in n:
			var j := (i + 1) % n
			var o0: Vector2 = ngoai[i]
			var o1: Vector2 = ngoai[j]
			var v0: Vector2 = vien[i]
			var v1: Vector2 = vien[j]
			var a0 := Vector3(o0.x, o0.y, mat_z(o0.x, o0.y) + .05)
			var a1 := Vector3(o1.x, o1.y, mat_z(o1.x, o1.y) + .05)
			var b0 := Vector3(v0.x, v0.y, mat_z(v0.x, v0.y) + .13)
			var b1 := Vector3(v1.x, v1.y, mat_z(v1.x, v1.y) + .13)
			tg(a0, a1, b1, Color(.62, .07, .07), .9)
			tg(a0, b1, b0, Color(.62, .07, .07), .9)
			tg(a0, a1, a1 - Vector3(0, 0, .3), Color(.10, .02, .03), .15)
			tg(a0, a1 - Vector3(0, 0, .3), a0 - Vector3(0, 0, .3), Color(.10, .02, .03), .15)
		var zc := mat_z(cx, cy) + .05
		for i in n:
			var j := (i + 1) % n
			var v0: Vector2 = vien[i]
			var v1: Vector2 = vien[j]
			tg(Vector3(cx, cy, zc), Vector3(v0.x, v0.y, mat_z(v0.x, v0.y) + .13), Vector3(v1.x, v1.y, mat_z(v1.x, v1.y) + .13), Color(.02, .008, .01))
		# dom do ruc + con nguoi khe doc (nheo khi cuoi, tat khi nham)
		var sy := (1.0 - .70 * k) * (1.0 - nham)
		for d in [[.24, Color(.35, .02, .02), .8, -.05], [.13, Color(1.0, .16, .07), 1.0, -.04], [.055, Color(1.0, .9, .78), 1.0, -.03]]:
			var r: float = d[0]
			for i in 14:
				var a0 := TAU * i / 14
				var a1 := TAU * (i + 1) / 14
				var z: float = zc + .07 + d[3]
				tg(Vector3(cx, cy, z), Vector3(cx + cos(a0) * r * (1 + .5 * k), cy + sin(a0) * r * sy, z),
						Vector3(cx + cos(a1) * r * (1 + .5 * k), cy + sin(a1) * r * sy, z), d[1], d[2])
		khoi(Vector3(cx, cy, zc + .056), Vector3(.016, 0, 0), Vector3(0, .12 * sy + .001, 0), Vector3(0, 0, .004), Color(.03, 0, 0), 0.0)
		# vet nut than chay tu duoi hoc mat xuong ma (nhu nuoc mat lua)
		than_nut([Vector2(sx * 1.0, -.92), Vector2(sx * 1.08, -1.15), Vector2(sx * 1.02, -1.38), Vector2(sx * 1.12, -1.62)], .026, 2.6)
		than_nut([Vector2(sx * .62, .95), Vector2(sx * .78, 1.2), Vector2(sx * .7, 1.42), Vector2(sx * .86, 1.62)], .02, 2.0)
		than_nut([Vector2(sx * 1.6, -.6), Vector2(sx * 1.85, -.9), Vector2(sx * 1.78, -1.2)], .02, 1.8)
	than_nut([Vector2(0, 1.0), Vector2(.08, 1.25), Vector2(-.05, 1.5), Vector2(.04, 1.75)], .024, 2.2)
	# ---- mieng cuoi rang nhon (cuoi thi kheo mieng keo len, ha rong)
	var N_ := 15
	var tren := []
	var duoi := []
	for i in N_:
		var u := lerpf(-1.0, 1.0, i / float(N_ - 1))
		var x := u * (1.3 + .15 * k)
		var y := -1.48 + (.18 + .42 * k) * u * u
		var ho := (.16 + .26 * k) * (1.0 - u * u)
		var z := mat_z(x, y) + .06
		tren.append(Vector3(x, y + ho * .35, z))
		duoi.append(Vector3(x, y - ho, z - .01))
	for i in N_ - 1:
		# long mieng sang do tham phia sau
		var a: Vector3 = tren[i]
		var b2: Vector3 = tren[i + 1]
		var c: Vector3 = duoi[i + 1]
		var d: Vector3 = duoi[i]
		var sau := Vector3(0, 0, -.14)
		tg(a + sau, b2 + sau, c + sau, MIENG_SANG, 1.6)
		tg(a + sau, c + sau, d + sau, MIENG_SANG, 1.6)
		tg(a, b2, b2 + sau, Color(.08, .01, .01))
		tg(a, b2 + sau, a + sau, Color(.08, .01, .01))
		tg(d, d + sau, c + sau, Color(.08, .01, .01))
		tg(d, c + sau, c, Color(.08, .01, .01))
	ong(tren, range(N_).map(func(i): return .05), mau_mat, 5, true, .14)
	ong(duoi, range(N_).map(func(i): return .045), mau_mat, 5, true, .14)
	for i in range(1, N_ - 1):
		var u := lerpf(-1.0, 1.0, i / float(N_ - 1))
		var dai := .27 * (1.0 - .5 * absf(u))
		var a: Vector3 = tren[i]
		var b2: Vector3 = duoi[i]
		chop(a + Vector3(0, -.01, .0), a + Vector3(0, -dai, .03), .055, RANG, 4, .35)
		chop(b2 + Vector3(0, .01, -.01), b2 + Vector3(0, dai * .75, .02), .05, RANG, 4, .35)
	# ---- sung lon cong vut len + vuong mien gai tren tran
	for sx in [-1.0, 1.0]:
		var pts := [Vector3(1.6, .95, -.95), Vector3(2.25, 1.4, -1.0), Vector3(2.7, 2.1, -.9),
				Vector3(2.85, 2.9, -.6), Vector3(2.62, 3.5, -.15), Vector3(2.18, 3.82, .28)]
		var sp := []
		for p in pts:
			sp.append(Vector3(sx * p.x, p.y, p.z))
		ong(sp, [.42, .37, .29, .21, .13, .035], func(p: Vector3) -> Color:
				return SUNG_Q if int(p.y * 7.0) % 2 else SUNG_Q2, 9, true, .22)
		chop(sp[4], sp[5] + (sp[5] - sp[4]) * .2, .1, Color(.9, .3, .08), 6, 1.4)   # chop sung am do
		for d in [[.5, 1.32, -.35, .32], [1.05, 1.18, -.55, .26]]:
			var g := Vector3(sx * d[0], d[1], d[2])
			chop(g, g + Vector3(sx * .12, d[3] + .25, .05), .11, SUNG_Q2, 5, .18)
	# ---- khoi den toa ra phia sau (dau chim vao hu khong)
	for i in 10:
		var a := TAU * i / 10.0 + .3
		var g := HEAD_C + Vector3(cos(a) * 1.7, sin(a) * 1.6, -.6)
		var pts := [g]
		var p: Vector3 = g
		for s in 4:
			p = p + Vector3(cos(a) * .45 + (bam(p) - .5) * .3, sin(a) * .4 + (bam(p + Vector3.ONE) - .5) * .3, -.7)
			pts.append(p)
		ong(pts, [.38, .28, .19, .1, .02], Color(.035, .015, .02), 5, false, .06)


# ------------------------------------------------------------- canh tay
static func cq_tay(vat: Material) -> ArrayMesh:
	var b := ChuaQuyHinh.new()
	# than tay chay sam gay guoc, dai theo +Z (bi keo dai), vet nut than chay doc than
	var pts := []
	var rs := []
	for i in 11:
		var z := i / 10.0
		pts.append(Vector3(.0, .01 * sin(z * 9.0), z))
		var r := lerpf(.15, .085, z)
		if absf(z - .45) < .06:
			r *= 1.25              # khuyu tay
		rs.append(r)
	b.ong(pts, rs, mau_mat, 8, true, .12, .15)
	b.cau(Vector3(0, -.02, .45), Vector3(.13, .12, .05), mau_mat, 8, 5, .1, .12)
	b.chop(Vector3(0, -.08, .45), Vector3(0, -.24, .40), .05, Color(.5, .44, .36), 4, .2)       # mom xuong khuyu
	b.cau(Vector3(0, 0, .985), Vector3(.1, .085, .02), mau_mat, 8, 4, .1, .12)                   # co tay u
	for z in [.10, .2, .3, .55, .66, .77, .87]:
		var y := lerpf(.14, .085, z)
		b.chop(Vector3(0, y * .8, z), Vector3(0, y + .13, z - .02), .028, SUNG_Q, 4, .18)        # gai xuong doc lung
	for k in 3:
		var x := (k - 1) * .07
		var p := []
		var r2 := []
		for i in 9:
			var z := .04 + i / 8.0 * .92
			var rr := lerpf(.15, .085, z)
			var a := (k - 1) * .9 + PI * .5 + .25 * sin(z * 17.0 + k)
			p.append(Vector3(cos(a) * rr * 1.02, -sin(a) * rr * .2 - rr * .9 * (1 if k != 1 else .7), z))
			r2.append(.012)
		b.ong(p, r2, THAN, 4, false, 2.2)             # vet nut than hong mat duoi
	for k in 2:
		var p := []
		var r2 := []
		for i in 7:
			var z := .08 + i / 6.0 * .8
			var rr := lerpf(.15, .085, z)
			var a := PI * (.15 + .7 * k) + .3 * sin(z * 13.0)
			p.append(Vector3(cos(a) * rr * 1.02, sin(a) * rr * 1.02, z))
			r2.append(.01)
		b.ong(p, r2, THAN, 4, false, 1.8)
	return b.mesh(vat)


static func cq_ban_tay(vat: Material) -> ArrayMesh:
	var b := ChuaQuyHinh.new()
	# long ban tay dung, gan guoc, khop u; bon ngon dai quap ben phai, ngon cai ben trai, mong vuot
	b.cau(Vector3(0, 0, 0), Vector3(.078, .092, .036), mau_mat, 10, 6, .12, .45)
	b.cau(Vector3(.0, -.07, -.02), Vector3(.05, .04, .03), mau_mat, 8, 5, .1, .45)        # co tay
	for x in [-.035, 0.0, .035]:
		b.ong([Vector3(x * .6, -.075, -.03), Vector3(x * 1.1, .0, -.036), Vector3(x * 1.5, .07, -.03)], [.004, .005, .004], THAN, 4, false, 1.3)
	for i in 4:
		var y := .062 - i * .041
		var p := Vector3(.065, y, .012)
		var ds := [p]
		var rs := [.021]
		var dirs := [Vector3(.04, -.002, .062), Vector3(-.012, -.003, .066), Vector3(-.045, -.003, .05)]
		for d in dirs:
			p = p + d * (1.0 - .08 * i)
			ds.append(p)
			rs.append(rs[-1] * .86)
		b.ong(ds, rs, mau_mat, 6, true, .45)
		for j in range(1, 3):
			b.cau(ds[j], Vector3(.022, .022, .022), mau_mat, 6, 4, .1, .45)       # khop u
			b.chop(ds[j] + Vector3(.012, 0, 0), ds[j] + Vector3(.035, 0, -.008), .007, SUNG_Q, 4, .2)   # gai khop
		var dt: Vector3 = ds[-1]
		var huong: Vector3 = (ds[-1] - ds[-2]).normalized()
		b.chop(dt, dt + (huong + Vector3(-.4, 0, -.25)).normalized() * .075, .016, Color(.18, .03, .03), 4, .5)   # mong vuot
	var p := Vector3(-.065, -.03, .012)
	var ds := [p]
	var rs := [.021]
	for d in [Vector3(-.03, .008, .05), Vector3(.012, .008, .055)]:
		p = p + d
		ds.append(p)
		rs.append(rs[-1] * .85)
	b.ong(ds, rs, mau_mat, 6, true, .45)
	b.chop(ds[-1], ds[-1] + Vector3(.055, .0, .035), .017, Color(.18, .03, .03), 4, .5)
	return b.mesh(vat)
