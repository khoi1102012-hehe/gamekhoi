class_name Khu
extends Node3D
# Mot khu (vuc / nha): dung moi vat the tu file .bin + .json da xuat tu ban Python.

var D: Dictionary
var N := {}                   # ten -> NutP
var vats: Array = []          # moi vat lieu (de dat den moi khung)
var shader: Shader
var dung_visible := false     # cua 3 tro di: vat nao cung theo co visible (nhu Python)
var zone_hien := ""


func nap(ten: String, sh: Shader) -> void:
	shader = sh
	D = JSON.parse_string(FileAccess.get_file_as_string("res://du_lieu/%s.json" % ten))
	var fl := FileAccess.get_file_as_bytes("res://du_lieu/%s.bin" % ten).to_float32_array()
	# phap tuyen theo dinh cho nguoi (to bong muot), xuat san trong file .nrm
	var f_nrm := "res://du_lieu/%s.nrm" % ten
	var nr := PackedFloat32Array()
	if FileAccess.file_exists(f_nrm):
		nr = FileAccess.get_file_as_bytes(f_nrm).to_float32_array()
	var vat := ShaderMaterial.new()
	vat.shader = shader
	vats.append(vat)
	for nd in D["nodes"]:
		var off: int = nd["off"]
		var n: int = nd["n"]
		var vx := PackedVector3Array()
		var co := PackedColorArray()
		var uv := PackedVector2Array()
		vx.resize(n * 3)
		co.resize(n * 3)
		uv.resize(n * 3)
		var lo := Vector3(1e9, 1e9, 1e9)
		var hi := -lo
		var noff: int = int(nd.get("noff", -1)) if nr.size() > 0 else -1
		var pt := PackedVector3Array()
		if noff >= 0:
			pt.resize(n * 3)
			for j in n * 3:
				var q := (noff * 3 + j) * 3
				pt[j] = Vector3(nr[q], nr[q + 1], nr[q + 2])
		for i in n:
			var b := (off + i) * 13
			var c := Color(fl[b + 9] / 255.0, fl[b + 10] / 255.0, fl[b + 11] / 255.0)
			var em := Vector2(fl[b + 12], 1.0 if noff >= 0 else 0.0)
			for k in 3:
				var v := Vector3(fl[b + k * 3], fl[b + k * 3 + 1], fl[b + k * 3 + 2])
				vx[i * 3 + k] = v
				co[i * 3 + k] = c
				uv[i * 3 + k] = em
				lo = lo.min(v)
				hi = hi.max(v)
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = vx
		arr[Mesh.ARRAY_COLOR] = co
		arr[Mesh.ARRAY_TEX_UV] = uv
		if noff >= 0:
			arr[Mesh.ARRAY_NORMAL] = pt
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		m.surface_set_material(0, vat)
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.name = nd["ten"]
		add_child(mi)
		var p := NutP.new()
		p.mi = mi
		p.khu = self
		p.ten = nd["ten"]
		p.pos = Vector3(nd["pos"][0], nd["pos"][1], nd["pos"][2])
		p.yaw = nd["yaw"]
		p.pitch = nd["pitch"]
		if nd["Rm"] != null:
			p.Rm = ma_tran(nd["Rm"])
		p.vm = nd["vm"]
		p.gone = nd["gone"]
		p.visible = nd["hien"] if (p.vm or dung_visible) else true
		p.zone = nd.get("zone", "")
		p.bc = (lo + hi) / 2
		p.br = (hi - lo).length() / 2 + 0.01
		N[nd["ten"]] = p
		p.ap()


# nhan ban mot vat (manh vo, bui, giot mau...): dung chung mesh, vi tri rieng
func nhan_ban(ten: String) -> NutP:
	var g: NutP = N[ten]
	var mi := MeshInstance3D.new()
	mi.mesh = g.mi.mesh
	add_child(mi)
	var p := NutP.new()
	p.mi = mi
	p.khu = self
	p.ten = ten + "#"
	p.zone = g.zone
	p.bc = g.bc
	p.br = g.br
	return p


func bo_ban(p: NutP) -> void:
	if p.mi != null:
		p.mi.queue_free()
		p.mi = null


static func ma_tran(R: Array) -> Basis:
	# ma tran 3x3 kieu numpy (theo hang) -> Basis Godot (theo cot)
	return Basis(Vector3(R[0][0], R[1][0], R[2][0]), Vector3(R[0][1], R[1][1], R[2][1]),
			Vector3(R[0][2], R[1][2], R[2][2]))


func vat_rieng() -> ShaderMaterial:
	var v := ShaderMaterial.new()
	v.shader = shader
	vats.append(v)
	return v


func ap_het() -> void:
	for k in N:
		N[k].ap()
