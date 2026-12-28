class_name ChaiNem
extends RefCounted
# Chai thuy tinh nem de lua quai mu (chi co o ban Godot, cua 1).
# Hinh chai + manh vo dung chung kieu dinh voi khu (mau o COLOR, do sang o UV.x).

const MAU_CHAI := Color(0.16, 0.36, 0.22)
const MAU_NHAN := Color(0.55, 0.47, 0.30)
const MAU_NUT := Color(0.30, 0.20, 0.12)
# cho dat chai trong nha: [x, y, z, xoay]
const CHO := [[-12.25, 0.76, 3.75, 0.4], [-9.85, 0.76, -6.5, 1.2], [-8.5, 0.44, 4.55, 2.1], [-9.7, 4.05, 2.0, 0.8]]
const TIENG := 24.0          # tieng vo chai nghe xa bao nhieu (sung = 30)
const TOC := 8.5             # van toc nem
const G := 9.8


static func _vong(r: float, y: float, n: int) -> Array:
	var v := []
	for i in n:
		var a := TAU * i / n
		v.append(Vector3(cos(a) * r, y, sin(a) * r))
	return v


static func _ong(vx: PackedVector3Array, co: PackedColorArray, a: Array, b: Array, c: Color) -> void:
	var n := a.size()
	for i in n:
		var j := (i + 1) % n
		var sang := 0.82 + 0.18 * sin(TAU * i / n)          # chut sac do tren be mat
		var cc := Color(c.r * sang, c.g * sang, c.b * sang)
		for p in [a[i], b[i], b[j], a[i], b[j], a[j]]:
			vx.append(p)
			co.append(cc)


static func _nap(vx: PackedVector3Array, co: PackedColorArray, vong: Array, tam: Vector3, c: Color) -> void:
	var n := vong.size()
	for i in n:
		for p in [tam, vong[(i + 1) % n], vong[i]]:
			vx.append(p)
			co.append(c)


static func _mesh(vx: PackedVector3Array, co: PackedColorArray, vat: Material) -> ArrayMesh:
	var uv := PackedVector2Array()
	uv.resize(vx.size())
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vx
	arr[Mesh.ARRAY_COLOR] = co
	arr[Mesh.ARRAY_TEX_UV] = uv
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, vat)
	return m


static func mesh_chai(vat: Material) -> ArrayMesh:
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var n := 8
	var day := _vong(.046, 0.0, n)
	var than := _vong(.046, .17, n)
	var vai := _vong(.022, .215, n)
	var co_c := _vong(.016, .29, n)
	var mieng := _vong(.019, .30, n)
	_nap(vx, co, day, Vector3(0, 0, 0), MAU_CHAI * .7)
	_ong(vx, co, day, _vong(.0465, .06, n), MAU_CHAI)
	_ong(vx, co, _vong(.0465, .06, n), _vong(.0465, .13, n), MAU_NHAN)      # nhan giay
	_ong(vx, co, _vong(.0465, .13, n), than, MAU_CHAI)
	_ong(vx, co, than, vai, MAU_CHAI * 1.1)
	_ong(vx, co, vai, co_c, MAU_CHAI)
	_ong(vx, co, co_c, mieng, MAU_NUT)
	_nap(vx, co, mieng, Vector3(0, .30, 0), MAU_NUT)
	# dao chieu tam giac nap day cho dung mat ngoai
	return _mesh(vx, co, vat)


static func mesh_manh(vat: Material) -> ArrayMesh:
	# vai manh vo nam phang tren san
	var vx := PackedVector3Array()
	var co := PackedColorArray()
	var rng := RandomNumberGenerator.new()
	rng.seed = 404
	for i in 14:
		var c := Vector3(rng.randf_range(-.24, .24), .025, rng.randf_range(-.24, .24))
		var r := rng.randf_range(.018, .045)
		var a := rng.randf() * TAU
		var cl := (MAU_CHAI * rng.randf_range(1.3, 2.2)).clamp()
		for k in [0, 2, 1]:
			vx.append(c + Vector3(cos(a + k * 2.1) * r, (.012 if k == 0 else -.012), sin(a + k * 2.1) * r))
			co.append(cl)
	# day chai con nguyen
	var day := _vong(.046, .02, 8)
	_nap(vx, co, day, Vector3(0, .02, 0), MAU_CHAI * .8)
	_ong(vx, co, day, _vong(.044, .06, 8), MAU_CHAI * 1.3)
	return _mesh(vx, co, vat)
