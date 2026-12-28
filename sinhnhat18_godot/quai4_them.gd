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
