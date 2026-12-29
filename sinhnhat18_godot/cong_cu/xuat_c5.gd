extends SceneTree
# Xuat hinh Chua Quy + canh tay ra file .bin (x y z r g b em) de xem 3D.
# Chay: godot --headless --script res://cong_cu/xuat_c5.gd -- <thu_muc>


func _ghi(f: FileAccess, m: ArrayMesh, T := Transform3D.IDENTITY) -> int:
	var a: Array = m.surface_get_arrays(0)
	var vx: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var co: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	for i in vx.size():
		var v := T * vx[i]
		for x in [v.x, v.y, v.z, co[i].r, co[i].g, co[i].b, uv[i].x]:
			f.store_float(x)
	return vx.size()


func _init() -> void:
	var dir: String = OS.get_cmdline_user_args()[0]
	var vat := ShaderMaterial.new()
	for d in [["mat", 0.0, 0.0], ["mat_cuoi", 1.0, 0.0], ["mat_nham", 0.0, 1.0]]:
		var f := FileAccess.open("%s/%s.bin" % [dir, d[0]], FileAccess.WRITE)
		print(d[0], " dinh=", _ghi(f, ChuaQuyHinh.cq_mat(vat, d[1], d[2])))
		f.close()
	var f := FileAccess.open("%s/canh_tay.bin" % dir, FileAccess.WRITE)
	var n := _ghi(f, ChuaQuyHinh.cq_tay(vat), Transform3D(Basis.from_scale(Vector3(1, 1, 2.5)), Vector3.ZERO))
	n += _ghi(f, ChuaQuyHinh.cq_ban_tay(vat), Transform3D(Basis.IDENTITY, Vector3(0, 0, 2.5)))
	print("canh_tay dinh=", n)
	f.close()
	var g := FileAccess.open("%s/ban_tay.bin" % dir, FileAccess.WRITE)
	_ghi(g, ChuaQuyHinh.cq_ban_tay(vat))
	g.close()
	quit()
