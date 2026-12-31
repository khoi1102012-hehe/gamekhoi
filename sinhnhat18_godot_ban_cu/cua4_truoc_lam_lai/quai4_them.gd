class_name Quai4Them
extends RefCounted
# Phan them cho Vat Te (cua 4, chi ban Godot): mat do phat sang, gai xuong tren lung,
# cuc mau phun ra, vet bao cho roi, song chan dong. Dinh kieu khu: mau o COLOR, do sang o UV.x.


static func _tg(vx: PackedVector3Array, co: PackedColorArray, uv: PackedVector2Array,
		a: Vector3, b: Vector3, c: Vector3, mau: Color, em: float) -> void:
	for p in [a, b, c]:
		vx.append(p)
		co.append(mau)
		uv.append(Vector2(em, 0))


static func _mesh(vx: PackedVector3Array, co: PackedColorArray, uv: PackedVector2Array, vat: Material) -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vx
	arr[Mesh.ARRAY_COLOR] = co
	arr[Mesh.ARRAY_TEX_UV] = uv
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, vat)
	return m


static func _hop(vx, co, uv, c: Vector3, s: Vector3, mau: Color, em: float) -> void:
	var h := s * .5
	var P := []
	for i in 8:
		P.append(c + Vector3(h.x * (1 if i & 1 else -1), h.y * (1 if i & 2 else -1), h.z * (1 if i & 4 else -1)))
	for f in [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]:
		_tg(vx, co, uv, P[f[0]], P[f[1]], P[f[2]], mau, em)
		_tg(vx, co, uv, P[f[0]], P[f[2]], P[f[3]], mau, em)


static func mesh_mat(vat: Material) -> ArrayMesh:
	# con mat: long trang do + con nguoi den, tu sang
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	_hop(vx, co, uv, Vector3.ZERO, Vector3(.10, .07, .05), Color(.95, .06, .04), 3.0)
	_hop(vx, co, uv, Vector3(0, 0, .02), Vector3(.025, .06, .02), Color(.05, 0, 0), 0.0)
	return _mesh(vx, co, uv, vat)


static func mesh_gai(vat: Material) -> ArrayMesh:
	# gai xuong nhon dai 1 theo truc +z, goc vuong 1x1 -> keo gian bang Rm
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	var n := 5
	var dinh := Vector3(0, 0, 1)
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		var p := Vector3(cos(a) * .5, sin(a) * .5, 0)
		var q := Vector3(cos(b) * .5, sin(b) * .5, 0)
		var sang := .78 + .22 * sin(a)
		var m := Color(.80 * sang, .74 * sang, .62 * sang)
		_tg(vx, co, uv, p, q, dinh, m, 0.0)
		_tg(vx, co, uv, q, p, Vector3.ZERO, Color(.35, .05, .06), .2)
	return _mesh(vx, co, uv, vat)


static func mesh_cuc(vat: Material) -> ArrayMesh:
	# cuc mau dac (bat dien gồ ghe), tu sang do sam
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	var r := .22
	var P := [Vector3(r, 0, 0), Vector3(-r, 0, 0), Vector3(0, r * 1.2, 0), Vector3(0, -r, 0), Vector3(0, 0, r), Vector3(0, 0, -r)]
	var F := [[0, 2, 4], [4, 2, 1], [1, 2, 5], [5, 2, 0], [0, 4, 3], [4, 1, 3], [1, 5, 3], [5, 0, 3]]
	for i in F.size():
		var f: Array = F[i]
		var m := Color(.55, .04, .05) if i % 2 else Color(.75, .10, .06)
		_tg(vx, co, uv, P[f[0]], P[f[1]], P[f[2]], m, 1.4)
	return _mesh(vx, co, uv, vat)


static func mesh_vong(vat: Material, day := .10, cao := .02, mau := Color(1.0, .2, .08), em := 2.0) -> ArrayMesh:
	# vong tron ban kinh 1 nam sat dat (bao cho cuc mau roi / song chan dong)
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	var n := 40
	for i in n:
		var a := TAU * i / n
		var b := TAU * (i + 1) / n
		var o1 := Vector3(cos(a), 0, sin(a))
		var o2 := Vector3(cos(b), 0, sin(b))
		var i1 := o1 * (1.0 - day)
		var i2 := o2 * (1.0 - day)
		var up := Vector3(0, cao, 0)
		_tg(vx, co, uv, i1 + up, o1 + up, o2 + up, mau, em)
		_tg(vx, co, uv, i1 + up, o2 + up, i2 + up, mau, em)
		if cao > .05:
			_tg(vx, co, uv, o1, o2, o2 + up, mau, em * .7)
			_tg(vx, co, uv, o1, o2 + up, o1 + up, mau, em * .7)
			_tg(vx, co, uv, i1, i2 + up, i2, mau, em * .7)
			_tg(vx, co, uv, i1, i1 + up, i2 + up, mau, em * .7)
	return _mesh(vx, co, uv, vat)


static func them(khu: Khu, ten: String, mesh: ArrayMesh) -> NutP:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.name = ten
	khu.add_child(mi)
	var p := NutP.new()
	p.mi = mi
	p.khu = khu
	p.ten = ten
	p.zone = "san"
	p.visible = false
	khu.N[ten] = p
	p.ap()
	return p


# ---------------------------------------------------------------- 4 cot da o san (cua 4)
static func _lang(vx, co, uv, r0: float, r1: float, y0: float, y1: float, n: int, mau: Color, em: float, pha := 0.0) -> void:
	# lang tru n canh, ban kinh r0 o y0 -> r1 o y1; to sang toi theo huong mat (gia anh sang)
	for i in n:
		var a := TAU * i / n + pha
		var b := TAU * (i + 1) / n + pha
		var s := .62 + .38 * (.5 + .5 * cos(a + PI / n - .8))
		var m := Color(mau.r * s, mau.g * s, mau.b * s)
		var p0 := Vector3(cos(a) * r0, y0, sin(a) * r0)
		var q0 := Vector3(cos(b) * r0, y0, sin(b) * r0)
		var p1 := Vector3(cos(a) * r1, y1, sin(a) * r1)
		var q1 := Vector3(cos(b) * r1, y1, sin(b) * r1)
		_tg(vx, co, uv, p0, p1, q1, m, em)
		_tg(vx, co, uv, p0, q1, q0, m, em)
		_tg(vx, co, uv, Vector3(0, y1, 0), q1, p1, Color(mau.r * .9, mau.g * .9, mau.b * .9), em)


static func mesh_cot(vat: Material) -> ArrayMesh:
	# cot da luc giac cao ~3.4: de vuong, than, vanh, dinh
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	var da := Color(.42, .38, .40)
	_lang(vx, co, uv, .95, .85, 0.0, .35, 4, da * .85, 0.0, PI / 4)
	_lang(vx, co, uv, .78, .72, .35, .55, 6, da, 0.0)
	_lang(vx, co, uv, .62, .55, .55, 2.85, 6, da, 0.0)
	_lang(vx, co, uv, .72, .80, 2.85, 3.10, 6, da * .9, 0.0)
	_lang(vx, co, uv, .80, .30, 3.10, 3.45, 6, da * .8, 0.0)
	# vet nut toi
	for i in 5:
		var a := TAU * i / 5 + .4
		var y := .8 + i * .38
		_hop(vx, co, uv, Vector3(cos(a) * .58, y, sin(a) * .58), Vector3(.05, .35, .05), Color(.12, .10, .11), 0.0)
	return _mesh(vx, co, uv, vat)


static func mesh_cot_chu(vat: Material) -> ArrayMesh:
	# chu co khac tren 6 mat cot + vong sang tren dinh: tu sang (dat_em de lam sang/tat)
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	var m := Color(1.0, .38, .12)
	var rng := RandomNumberGenerator.new()
	rng.seed = 404
	for i in 6:
		var a := TAU * (i + .5) / 6
		var n := Vector3(cos(a), 0, sin(a))
		var ng := Vector3(-sin(a), 0, cos(a))
		var r := .555
		for j in 4:
			var y := .95 + j * .46
			var c := n * r + Vector3(0, y, 0)
			# moi chu = 2-3 net (doc / ngang / cheo)
			_hop(vx, co, uv, c, Vector3(.035, .26, .035), m, 1.0)
			var lech := rng.randf_range(-.08, .08)
			_hop(vx, co, uv, c + ng * lech + Vector3(0, rng.randf_range(-.08, .08), 0),
					(ng * .16 + Vector3(0, .03, 0)).abs() + Vector3(.03, 0, .03), m, 1.0)
			if rng.randf() < .5:
				_hop(vx, co, uv, c + Vector3(0, .1, 0) + ng * .06, (ng * .08).abs() + Vector3(.03, .12, .03), m, 1.0)
	_lang(vx, co, uv, .63, .63, 2.70, 2.78, 6, m, 1.0)
	_lang(vx, co, uv, .66, .66, .62, .70, 6, m, 1.0)
	return _mesh(vx, co, uv, vat)


static func mesh_manh_da(vat: Material) -> ArrayMesh:
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var uv := PackedVector2Array()
	_hop(vx, co, uv, Vector3.ZERO, Vector3(.42, .30, .36), Color(.40, .36, .38), 0.0)
	_hop(vx, co, uv, Vector3(.12, .12, .05), Vector3(.22, .16, .24), Color(.30, .27, .29), 0.0)
	return _mesh(vx, co, uv, vat)
