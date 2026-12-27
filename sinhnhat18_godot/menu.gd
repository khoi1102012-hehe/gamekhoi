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


func _ready() -> void:
	super._ready()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _menu_chinh() -> void:
	var sv = Luu.doc().get("save")
	var co: bool = sv is Dictionary and Luu.co_canh(sv.get("stage", ""))
	bang.dat("SINH NHẬT THỨ 18", "một đêm sinh nhật không ai chúc mừng",
			["Tiếp tục", "Chơi mới", "Cài đặt", "Thoát"], [co, true, true, true], false)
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
				Luu.mo_cai_dat(bang, _menu_chinh)
			3:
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
