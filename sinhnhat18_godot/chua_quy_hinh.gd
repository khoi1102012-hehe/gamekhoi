class_name ChuaQuyHinh
extends VatTeHinh
# Hinh moi cua Chua Quy (cua 5, ban Godot), dung bang code thay luoi cu trong c5.bin:
#   mat     : mat quy dai gay guoc chim trong bong toi (tac theo be mat z = f(x, y)): go ma nho,
#             ma hop, hoc mat sau voi mat ho phach ruc va con nguoi khe, hoc mui kieu so, mieng
#             cuoi rong toi mang tai rang nhu kim, con mat thu ba doc giua tran (chi mo khi cuoi),
#             sung lon vut ra sau + sung cuu o thai duong + vuong mien gai, vet nut than hong.
#             Mat ngo ve +Z. cq_mat(k, nham): k = 1 dang cuoi, nham = 1 nham mat.
#             Moi (k, nham) cung so dinh, cung thu tu -> tron dan duoc.
#   tay     : canh tay dai 1 don vi doc +Z (goc o mieng quy), keo dai bang Rm.
#   tay_bop : ban tay chu C siet co (truc +Z huong vao nguoi choi, Y len).

const DEN := Color(.2, .09, .08)       # da chay sam
const DEN2 := Color(.24, .11, .09)
const SUNG_Q := Color(.36, .29, .23)
const SUNG_Q2 := Color(.21, .16, .13)
const THAN := Color(1.0, .32, .07)        # than hong
const RANG := Color(.70, .62, .50)
const MONG := Color(.05, .02, .02)
const MIENG_SANG := Color(.80, .10, .04)
const MAT_SANG := Color(1.0, .62, .12)    # mat ho phach ruc
const TO_MAT := 1.3                        # phong to ca dau
const MIENG := Vector3(0, -1.25, .5) * TO_MAT   # cho canh tay thoi ra (cua5 dung)

const Y0 := -2.62                          # dinh cam
const Y1 := 1.80                           # dinh dau
# be ngang khuon mat theo do cao (cam nhon, ma hop, go ma rong, thai duong, so)
const W_Y := [-2.62, -2.3, -1.85, -1.35, -.85, -.4, .1, .6, 1.15, 1.55, 1.8]
const W_X := [.06, .38, .78, 1.0, 1.22, 1.5, 1.45, 1.36, 1.22, .85, .12]
# do noi giua mat theo do cao
const Z_Y := [-2.62, -2.2, -1.6, -1.1, -.6, -.1, .45, 1.0, 1.5, 1.8]
const Z_Z := [.45, .78, .86, .92, 1.0, 1.02, 1.08, .95, .7, .2]


static func noi(ys: Array, xs: Array, y: float) -> float:
	if y <= ys[0]:
		return xs[0]
	for i in ys.size() - 1:
		if y <= ys[i + 1]:
			var t: float = (y - ys[i]) / (ys[i + 1] - ys[i])
			var a: float = xs[maxi(0, i - 1)]
			var d: float = xs[mini(xs.size() - 1, i + 2)]
			return cubic_interpolate(xs[i], xs[i + 1], a, d, t)
	return xs[-1]


static func rong(y: float) -> float:
	return maxf(.02, noi(W_Y, W_X, y))


static func g2(x: float, y: float, cx: float, cy: float, sx: float, sy: float) -> float:
	return exp(-pow((x - cx) / sx, 2) - pow((y - cy) / sy, 2))


static func net(x: float, y: float, k: float) -> float:
	# chi tiet khac tren mat (cong them vao do noi)
	var ax := absf(x)
	var h := 0.0
	h -= .5 * g2(ax, y, .64, .1, .42, .3)                       # hoc mat
	var y_may := .52 - .16 * (1.0 - clampf(ax / 1.15, 0, 1)) + .05 * k
	h += .2 * g2(ax, y, .62, y_may, .55, .09) * (1.0 if ax < 1.25 else .3)   # go may nhau
	h += .22 * g2(ax, y, 1.08, -.42 + .08 * k, .34, .2)           # go ma
	h -= .26 * g2(ax, y, .86, -1.05, .3, .32) * (1.0 - .5 * k)    # ma hop
	h -= .3 * g2(ax, y, 0.0, -.55, .14, .16)                      # hoc mui
	h += .1 * g2(ax, y, 0.0, -.2, .1, .3)                         # song mui
	h -= .12 * g2(ax, y, 1.25, .55, .2, .3)                       # thai duong lom
	h += .14 * g2(ax, y, .0, .95, .4, .35)                        # tran gu
	h -= .06 * g2(ax, y, .0, -1.25 + .12 * k * pow(ax, 2), 1.1, .08) # ranh mieng
	return h


static func mat_z(x: float, y: float, k := 0.0) -> float:
	var W := rong(y)
	var s := clampf(absf(x) / W, 0.0, 1.0)
	var zc := noi(Z_Y, Z_Z, y)
	return zc * pow(maxf(0.0, 1.0 - pow(s, 2.4)), .55) + net(x, y, k) * (1.0 - pow(s, 6.0))


static func mau_mat(p: Vector3) -> Color:
	var c := DEN
	var v := vet(p, 1.7)
	if v > .15:
		c = c.lerp(DEN2, clampf((v - .15) * 2.0, 0, 1))
	var r := vet(p + Vector3(1.7, .3, 2.2), 3.3)
	if r > .55:
		c = c.lerp(Color(.26, .08, .05), clampf((r - .55) * 3.0, 0, .9))
	return c


static func mau_da_mat(p: Vector3) -> Color:
	var c := mau_mat(p)
	var ax := absf(p.x)
	var sau := g2(ax, p.y, .64, .1, .42, .3)
	c = c.lerp(Color(.03, .01, .01), clampf(sau * 1.3 - .2, 0, .95))        # hoc mat toi om
	var mui := g2(ax, p.y, 0.0, -.55, .12, .14)
	c = c.lerp(Color(.01, 0, 0), clampf(mui * 1.6 - .3, 0, 1))              # hoc mui den
	var go := g2(ax, p.y, 1.08, -.42, .3, .18) + g2(ax, p.y, .62, .48, .45, .08) * .8
	c = c.lerp(Color(.5, .21, .14), clampf(go * .85, 0, .7))                # go ma, go may sang hon
	return c


func than_nut(pts: Array, k: float, r := .022, em := 2.4) -> void:
	var p3 := []
	var rs := []
	for i in pts.size():
		var q: Vector2 = pts[i]
		p3.append(Vector3(q.x, q.y, mat_z(q.x, q.y, k) + .012))
		rs.append(r * (1.0 - .6 * absf(i - (pts.size() - 1) * .5) / maxf(1.0, pts.size() * .5)))
	ong(p3, rs, THAN, 4, false, em)


static func cq_mat(vat: Material, k := 0.0, nham := 0.0) -> ArrayMesh:
	var b := ChuaQuyHinh.new()
	b._mat(k, nham)
	for i in b.vx.size():
		b.vx[i] *= TO_MAT
	return b.mesh(vat)


func _luoi(k: float) -> void:
	# mat truoc tac theo z = f(x, y) + vo sau khep kin
	var NS := 34
	var NY := 46
	var F := []
	var Bk := []
	for j in NY + 1:
		var y := lerpf(Y0, Y1, j / float(NY))
		var W := rong(y)
		var hf := []
		var hb := []
		for i in NS + 1:
			var s := -cos(PI * i / NS)
			var x := s * W
			hf.append(Vector3(x, y, mat_z(x, y, k)))
			var dsau := 1.25 * sqrt(maxf(0.0, 1.0 - s * s)) * clampf((y - Y0) / .9, .25, 1.0) * clampf((Y1 - y) / .6, .2, 1.0)
			hb.append(Vector3(x, y, -dsau))
		F.append(hf)
		Bk.append(hb)
	for j in NY:
		for i in NS:
			var a: Vector3 = F[j][i]
			var b: Vector3 = F[j][i + 1]
			var c: Vector3 = F[j + 1][i + 1]
			var d: Vector3 = F[j + 1][i]
			tg_mau(a, b, c, mau_da_mat, .14)
			tg_mau(a, c, d, mau_da_mat, .14)
			a = Bk[j][i]
			b = Bk[j][i + 1]
			c = Bk[j + 1][i + 1]
			d = Bk[j + 1][i]
			tg_mau(a, c, b, mau_mat, .1)
			tg_mau(a, d, c, mau_mat, .1)


func _mat_mo(c: Vector2, trong: Vector2, ngoai: Vector2, cao_tren: float, cao_duoi: float, k: float, nham: float, ba := false) -> void:
	# mot con mat hinh hat hanh giua hai mi; mat ho phach ruc, con nguoi khe doc
	var N_ := 9
	var tren := []
	var duoi := []
	for i in N_:
		var t := i / float(N_ - 1)
		var p := trong.lerp(ngoai, t)
		var bung := sin(PI * pow(t, .8))
		var bt := bung if ba else sin(PI * pow(t, 1.7)) * (.55 + .45 * t)    # mi tren xien, gian du
		var yt := p.y + cao_tren * bt
		var yd := p.y - cao_duoi * bung
		yd += (yt - .02 - yd) * nham
		if ba:
			# mat thu ba doc: "tren" la mi trai, "duoi" la mi phai -> dung toa do x
			tren.append(Vector3(p.x - cao_tren * bung, p.y, 0))
			var xd := p.x + cao_duoi * bung
			xd += (p.x - cao_tren * bung + .01 - xd) * nham
			duoi.append(Vector3(xd, p.y, 0))
		else:
			tren.append(Vector3(p.x, yt, 0))
			duoi.append(Vector3(p.x, yd, 0))
	# mat phang: ca con mat nam tren mot mat phang truoc da (khong bi da hoc mat che mat)
	var ze := -99.0
	for arr in [tren, duoi]:
		for q in arr:
			ze = maxf(ze, mat_z(q.x, q.y, k) + .03)
	for arr in [tren, duoi]:
		for i in N_:
			var q: Vector3 = arr[i]
			q.z = ze + .012
			arr[i] = q
	var mo := 1.0 - nham
	# cho mo rong nhat -> tam con nguoi
	var im := N_ / 2
	var hmax := -1.0
	for i in N_:
		var h: float = (tren[i] - duoi[i]).length()
		if h > hmax:
			hmax = h
			im = i
	var tam: Vector3 = (tren[im] + duoi[im]) * .5
	tam.z = ze - .015
	var vd := duoi.slice(1, N_ - 1)
	vd.reverse()
	var vien := tren + vd
	for i in vien.size():
		var p: Vector3 = vien[i]
		var q: Vector3 = vien[(i + 1) % vien.size()]
		tg(tam, Vector3(p.x, p.y, ze), Vector3(q.x, q.y, ze), MAT_SANG.lerp(Color(.9, .2, .05), .35), 1.0)
	# trong do + con nguoi khe, nam gon trong khe mat
	var rr := .095 if not ba else .07
	var rx := rr
	var ry := rr
	if ba:
		rx = minf(rr, hmax * .42)
		ry = rr * 1.3
	else:
		ry = minf(rr, hmax * .42)
	var ct := Vector3(tam.x, tam.y, ze + .01)
	for i in 14:
		var a0 := TAU * i / 14
		var a1 := TAU * (i + 1) / 14
		tg(ct, ct + Vector3(cos(a0) * rx, sin(a0) * ry, 0), ct + Vector3(cos(a1) * rx, sin(a1) * ry, 0), Color(.85, .1, .03), 1.0)
	khoi(ct + Vector3(0, 0, .006), Vector3(minf(.013, rx * .3), 0, 0), Vector3(0, ry * .85 + .001, 0), Vector3(0, 0, .003), Color(.02, 0, 0))
	# mi mat day om lay con mat
	ong(tren, range(N_).map(func(i): return .036), mau_mat, 5, true, .14)
	ong(duoi, range(N_).map(func(i): return .03), mau_mat, 5, true, .14)


func _mat(k: float, nham: float) -> void:
	_luoi(k)
	# ---- hai mat chinh (mi duoi nheo len khi cuoi)
	for sx in [-1.0, 1.0]:
		var trong := Vector2(sx * .26, -.03)
		var ngoai := Vector2(sx * 1.05, .3)
		_mat_mo(Vector2(sx * .7, .12), trong, ngoai, .2 - .03 * k, .13 - .09 * k, k, nham)
	# ---- con mat thu ba doc giua tran: nham khi binh thuong, mo trung khi cuoi
	_mat_mo(Vector2(0, .98), Vector2(0, .72), Vector2(0, 1.26), .11 * k + .001, .11 * k + .001, k, maxf(nham, 1.0 - k), true)
	# ---- mieng cuoi rong toi mang tai, rang nhu kim
	var N_ := 19
	var tren := []
	var duoi := []
	for i in N_:
		var u := lerpf(-1.0, 1.0, i / float(N_ - 1))
		var x := u * (.92 + .22 * k)
		var y := -1.22 + (.06 + .34 * k) * pow(absf(u), 2.2)
		var ho := (.05 + .22 * k) * pow(1.0 - u * u, .7)
		tren.append(Vector3(x, y + ho * .3, mat_z(x, y + ho * .3, k) + .03))
		duoi.append(Vector3(x, y - ho, mat_z(x, y - ho, k) + .025))
	for i in N_ - 1:
		var a: Vector3 = tren[i]
		var b2: Vector3 = tren[i + 1]
		var c: Vector3 = duoi[i + 1]
		var d: Vector3 = duoi[i]
		tg(a, b2, c, MIENG_SANG, 1.5)
		tg(a, c, d, MIENG_SANG, 1.5)
	ong(tren, range(N_).map(func(i): return .03), mau_mat, 5, true, .14)
	ong(duoi, range(N_).map(func(i): return .028), mau_mat, 5, true, .14)
	for i in range(1, N_ - 1):
		var u := lerpf(-1.0, 1.0, i / float(N_ - 1))
		var dai := .2 * (1.0 - .5 * absf(u)) * (.75 + .25 * k)
		var a: Vector3 = tren[i]
		var b2: Vector3 = duoi[i]
		chop(a + Vector3(0, -.005, .012), a + Vector3(0, -dai, .03), .028, RANG, 4, .4)
		chop(b2 + Vector3(0, .005, .012), b2 + Vector3(0, dai * .8, .03), .024, RANG, 4, .4)
	# vet rach keo dai tu kheo mieng len ma (nu cuoi bi xe)
	for sx in [-1.0, 1.0]:
		var g: Vector3 = tren[-1] if sx > 0 else tren[0]
		var p2 := Vector2(sx * (1.18 + .1 * k), -1.05 + .22 * k)
		var p3 := Vector2(sx * (1.3 + .08 * k), -.85 + .2 * k)
		ong([g, Vector3(p2.x, p2.y, mat_z(p2.x, p2.y, k) + .015), Vector3(p3.x, p3.y, mat_z(p3.x, p3.y, k) + .01)],
				[.03, .022, .008], MIENG_SANG, 4, false, 1.2)
	# ---- vet nut than hong
	for sx in [-1.0, 1.0]:
		than_nut([Vector2(sx * .7, -.22), Vector2(sx * .76, -.48), Vector2(sx * .7, -.72), Vector2(sx * .8, -.98)], k, .02, 2.4)
		than_nut([Vector2(sx * .35, 1.05), Vector2(sx * .5, 1.28), Vector2(sx * .42, 1.5), Vector2(sx * .55, 1.7)], k, .018, 2.0)
		than_nut([Vector2(sx * 1.1, .85), Vector2(sx * 1.25, .62), Vector2(sx * 1.2, .35)], k, .016, 1.8)
		than_nut([Vector2(sx * .3, -1.7), Vector2(sx * .42, -1.95), Vector2(sx * .35, -2.2)], k, .015, 1.6)
	# ---- sung lon vut ra sau, sung cuu o thai duong, vuong mien gai
	for sx in [-1.0, 1.0]:
		var to := [Vector3(.98, 1.28, -.1), Vector3(1.6, 1.9, -.3), Vector3(2.2, 2.6, -.6),
				Vector3(2.55, 3.25, -1.0), Vector3(2.45, 3.75, -1.5)]
		var sp := []
		for p in to:
			sp.append(Vector3(sx * p.x, p.y, p.z))
		ong(sp, [.3, .25, .19, .11, .025], func(p: Vector3) -> Color:
				return SUNG_Q if int(p.y * 8.0) % 2 else SUNG_Q2, 9, true, .24)
		var cuu := [Vector3(1.3, .62, -.3), Vector3(1.78, .72, -.62), Vector3(2.02, .38, -1.0),
				Vector3(1.92, -.05, -1.25), Vector3(1.62, -.22, -1.2), Vector3(1.5, .02, -1.0)]
		var sc := []
		for p in cuu:
			sc.append(Vector3(sx * p.x, p.y, p.z))
		ong(sc, [.2, .18, .14, .1, .06, .02], func(p: Vector3) -> Color:
				return SUNG_Q2 if int((p.y + p.z) * 9.0) % 2 else SUNG_Q, 8, true, .22)
		chop(sp[3], sp[4] + (sp[4] - sp[3]) * .25, .07, Color(.9, .3, .08), 6, 1.4)
	for i in 7:
		var x := lerpf(-.7, .7, i / 6.0)
		var y := 1.52 + .2 * (1.0 - absf(x) / .7)
		var g := Vector3(x, y, mat_z(x, y, k) * .6)
		var cao := .38 - .2 * absf(x) / .7
		chop(g, g + Vector3(x * .25, cao, -.32), .07 - .02 * absf(x), SUNG_Q2, 5, .2)
	# ---- khoi den toa ra phia sau (dau chim vao hu khong)
	for i in 10:
		var a := TAU * i / 10.0 + .3
		var g := Vector3(cos(a) * 1.15, -.4 + sin(a) * 1.7, -.7)
		var pts := [g]
		var p: Vector3 = g
		for s in 4:
			p = p + Vector3(cos(a) * .4 + (bam(p) - .5) * .3, sin(a) * .35 + (bam(p + Vector3.ONE) - .5) * .3, -.7)
			pts.append(p)
		ong(pts, [.34, .25, .17, .09, .02], Color(.035, .015, .02), 5, false, .06)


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
