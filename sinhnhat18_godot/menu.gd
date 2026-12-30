extends Canh
# Menu chinh: nen la canh vuc (nhu ban Python), tren la bang chon.

var vuc: Khu
var den: Array = []
var bang: BangChon


func bat_dau() -> void:
	an_hud = true
	vuc = Khu.new()
	add_child(vuc)
	vuc.nap("vuc", sh)
	khu = vuc
	N = vuc.N
	for l in vuc.D["lights"]:
		den.append(den_tu(l))
	var fc: Array = vuc.D["fog"][1]
	env.background_color = Color(fc[0] / 255.0, fc[1] / 255.0, fc[2] / 255.0) * 0.55
	for k in N:
		if N[k].vm:
			N[k].visible = false
	pos = Vector3(0.0, 0.0, 8.0)
	yaw = 0.12
	pitch = -0.06
	var lop := CanvasLayer.new()
	lop.layer = 10
	add_child(lop)
	bang = BangChon.new()
	lop.add_child(bang)
	bang.tac_gia = true
	_menu_chinh()
	# thu tu dong che do 2 nguoi: SN18_MANG=chu:<canh> hoac khach:<ip>
	match OS.get_environment("SN18_MENU_HAI"):    # (thu) chup man menu 2 nguoi
		"menu":
			_menu_hai()
		"tao":
			_tao_phong()
		"vao":
			_vao_phong()
	var tm := OS.get_environment("SN18_MANG")
	if tm != "":
		var p := tm.split(":")
		if p[0] == "chu":
			Mang.tao_phong()
			Mang.da_noi.connect(func() -> void:
				await get_tree().create_timer(1.0).timeout
				var s := {"stage": p[1]}
				if p.size() > 2:
					s["moc"] = p[2]
				Mang.chu_vao(p[1], s))
		else:
			Mang.vao_phong(p[1])


func _ready() -> void:
	super._ready()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _menu_chinh() -> void:
	var sv = Luu.doc().get("save")
	var co: bool = sv is Dictionary and Luu.co_canh(sv.get("stage", ""))
	bang.dat("SINH NHẬT THỨ 18", "một đêm sinh nhật không ai chúc mừng",
			["Tiếp tục", "Chơi mới", "Chơi 2 người", "Cài đặt", "Thoát"], [co, true, true, true, true], false)
	bang.chon = func(i: int) -> void:
		match i:
			0:
				var s = Luu.doc().get("save")
				if s == null or not Luu.co_canh(s.get("stage", "")):
					s = {"stage": "chasm"}
				Luu.vao(s["stage"], s)
			1:
				Luu.xoa_luu()
				Luu.vao("intro")
			2:
				_menu_hai()
			3:
				Luu.mo_cai_dat(bang, _menu_chinh)
			4:
				Luu.thoat()


func tam_dung() -> void:
	pass


func update(dt: float) -> void:
	total += dt
	yaw = 0.12 + 0.05 * sin(total * 0.13)


func frame() -> void:
	var p := 0.80 + 0.34 * sin(total * 1.55) + 0.10 * sin(total * 5.3 + 1.1)
	N["conggl"].dat_em(1.15 * p)
	den[3]["it"] = 1.45 * p
	var e := pos + Vector3(0, H["EYE_STAND"], 0)
	cam.position = e
	cam.basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	_dat_den(den, e, vuc.D["amb"], vuc.D["fog"])
	khu.ap_het()


# ------------------------------------------------------------------ choi 2 nguoi
var o_ip: Control = null
var _cho_vao := false


func _menu_hai() -> void:
	_bo_o_ip()
	Mang.thoat_phong()
	bang.dat("CHƠI 2 NGƯỜI", "hai máy chung Wi-Fi (hoặc chung mạng ảo Radmin VPN)",
			["Tạo phòng", "Vào phòng", "Quay lại"], [true, true, true], true)
	bang.chon = func(i: int) -> void:
		match i:
			0:
				_tao_phong()
			1:
				_vao_phong()
			_:
				_menu_chinh()


func _tao_phong() -> void:
	var loi := Mang.tao_phong()
	if loi != "":
		bang.dat("CHƠI 2 NGƯỜI", loi, ["Quay lại"], [true], true)
		bang.chon = func(_i: int) -> void: _menu_hai()
		return
	var dc: Array = Mang.dia_chi()
	var chu_dc := "   hoặc   ".join(dc.slice(0, 2)) if dc.size() > 0 else "(không thấy địa chỉ mạng)"
	bang.dat("ĐANG CHỜ BẠN VÀO…", "bạn kia chọn Vào phòng rồi gõ địa chỉ này:",
			["Huỷ"], [true], true)
	_bo_o_ip()
	var nhan := Label.new()
	nhan.text = chu_dc
	nhan.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nhan.add_theme_font_size_override("font_size", 34)
	nhan.add_theme_color_override("font_color", Color(1, .86, .62))
	_dat_o(nhan)
	o_ip = nhan
	bang.chon = func(_i: int) -> void: _menu_hai()
	if not Mang.da_noi.is_connected(_khi_noi):
		Mang.da_noi.connect(_khi_noi)


func _khi_noi() -> void:
	if Mang.chu:
		_menu_chu_phong()
	else:
		_bo_o_ip()
		bang.dat("ĐÃ VÀO PHÒNG", "chờ chủ phòng bắt đầu…", ["Thoát phòng"], [true], true)
		bang.chon = func(_i: int) -> void: _menu_hai()


func _menu_chu_phong() -> void:
	var sv = Luu.doc().get("save")
	var co: bool = sv is Dictionary and Luu.co_canh(sv.get("stage", "")) and sv.get("stage", "") != "intro"
	var ten := "Chơi tiếp (cửa %d)" % int(Luu.TEN_CUA.get(sv.get("stage", ""), 1)) if co else "Chơi tiếp"
	bang.dat("BẠN ĐÃ VÀO PHÒNG!", "chọn chỗ bắt đầu cho cả hai",
			["Chơi từ đầu", ten, "Huỷ phòng"], [true, co, true], true)
	bang.chon = func(i: int) -> void:
		match i:
			0:
				Mang.chu_vao("intro", {"stage": "intro"})
			1:
				var s = Luu.doc().get("save")
				Mang.chu_vao(s["stage"], s)
			_:
				_menu_hai()


func _vao_phong() -> void:
	bang.dat("VÀO PHÒNG", "gõ địa chỉ chủ phòng hiện trên máy bạn kia rồi bấm Enter",
			["Vào", "Quay lại"], [true, true], true)
	_bo_o_ip()
	var o := LineEdit.new()
	o.placeholder_text = "ví dụ 192.168.1.5"
	o.text = str(Luu.doc().get("ip_cu", ""))
	o.alignment = HORIZONTAL_ALIGNMENT_CENTER
	o.add_theme_font_size_override("font_size", 26)
	_dat_o(o)
	o.grab_focus()
	o.text_submitted.connect(func(_t: String) -> void: _noi_ip())
	o_ip = o
	bang.chon = func(i: int) -> void:
		if i == 0:
			_noi_ip()
		else:
			_menu_hai()


func _dat_o(o: Control) -> void:
	# o chu giua dong chu nho va cac muc chon cua bang
	bang.get_parent().add_child(o)
	var s := get_viewport().get_visible_rect().size
	o.size = Vector2(s.x * .40, s.y * .064)
	o.position = Vector2(s.x / 2 - o.size.x / 2, s.y * .282)


func _noi_ip() -> void:
	if not (o_ip is LineEdit) or o_ip.text.strip_edges() == "" or Mang.cho:
		return
	var ip: String = o_ip.text.strip_edges()
	var d := Luu.doc()
	d["ip_cu"] = ip
	Luu.ghi(d)
	var loi := Mang.vao_phong(ip)
	if loi != "":
		bang.phu = loi
		return
	bang.dat("ĐANG VÀO PHÒNG…", ip, ["Huỷ"], [true], true)
	bang.chon = func(_i: int) -> void: _menu_hai()
	if not Mang.da_noi.is_connected(_khi_noi):
		Mang.da_noi.connect(_khi_noi)
	if not Mang.mat_noi.is_connected(_khi_mat):
		Mang.mat_noi.connect(_khi_mat)


func _khi_mat(ly_do: String) -> void:
	if not is_inside_tree():
		return
	_bo_o_ip()
	bang.dat("CHƠI 2 NGƯỜI", ly_do, ["Quay lại"], [true], true)
	bang.chon = func(_i: int) -> void: _menu_hai()


func _bo_o_ip() -> void:
	if o_ip != null and is_instance_valid(o_ip):
		o_ip.queue_free()
	o_ip = null


func _exit_tree() -> void:
	if Mang.da_noi.is_connected(_khi_noi):
		Mang.da_noi.disconnect(_khi_noi)
	if Mang.mat_noi.is_connected(_khi_mat):
		Mang.mat_noi.disconnect(_khi_mat)
