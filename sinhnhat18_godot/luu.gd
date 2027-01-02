extends Node
# Autoload "Luu": luu game ra file, chuyen giua cac canh, menu tam dung, cai dat.
# Giong ban Python: luu o dau moi cua (va luc tam dung neu canh co snapshot()).
# Chet thi lam lai tu dau cua dang choi (Luu.snap).

const FILE := "user://luu.json"
const CANH := {
	"intro": "res://mo_dau.tscn",
	"chasm": "res://chinh.tscn",
	"house": "res://chinh.tscn",
	"graveyard": "res://cua2.tscn",
	"temple": "res://cua3.tscn",
	"pet": "res://cua4.tscn",
	"quy": "res://cua5.tscn",
}
const TEN_CUA := {"chasm": 1, "house": 1, "graveyard": 2, "temple": 3, "pet": 4, "quy": 5}

var snap = null                 # tien trinh luc vao canh dang choi
var da_chet := false            # vua chet/choi lai trong cua nay: bo qua doan mo dau dai
var opt := {"am": 0.8, "nhay": 1.0, "fps": false}
var _menu: Control = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var d := doc()
	if d.has("opt"):
		for k in d["opt"]:
			if opt.has(k):
				opt[k] = d["opt"][k]
	ap_am()


# SN18_CHUP=anh.png:giay[:anh2.png:giay2...] : chup man hinh luc do roi thoat (de thu tu dong)
var _chup_t := 0.0


func _process(dt: float) -> void:
	var c := OS.get_environment("SN18_CHUP")
	if c == "":
		return
	_chup_t += dt
	var p := c.split(":")
	var het := true
	for i in range(0, p.size() - 1, 2):
		var lan := float(p[i + 1])
		if _chup_t >= lan and not _da_chup.has(i):
			_da_chup[i] = true
			get_viewport().get_texture().get_image().save_png(p[i])
			print("[chup] ", p[i])
		if not _da_chup.has(i):
			het = false
	if het:
		get_tree().quit()


var _da_chup := {}


func doc() -> Dictionary:
	if not FileAccess.file_exists(FILE):
		return {}
	var x = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return x if x is Dictionary else {}


func ghi(d: Dictionary) -> void:
	var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(d))


func co_ban_luu() -> bool:
	return doc().get("save") != null


func luu(s) -> void:
	var d := doc()
	d["save"] = s
	d["opt"] = opt
	ghi(d)


func xoa_luu() -> void:
	var d := doc()
	d.erase("save")
	ghi(d)


func luu_cai_dat() -> void:
	var d := doc()
	d["opt"] = opt
	ghi(d)
	ap_am()


func ap_am() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(0.0001, float(opt["am"]))))


func co_canh(stage: String) -> bool:
	return CANH.has(stage) and ResourceLoader.exists(CANH[stage])


# vao mot canh (mot cua). s = tien trinh mang theo (do dac...).
func vao(stage: String, s = null) -> void:
	if Mang.on:                       # 2 nguoi: cho ban cung sang roi moi doi canh
		Mang.xin_vao(stage, s if s != null else {"stage": stage})
		return
	vao_that(stage, s)


func vao_that(stage: String, s = null) -> void:
	da_chet = false
	snap = s if s != null else {"stage": stage}
	if stage != "intro" and not Mang.on:   # choi 2 nguoi khong ghi de ban luu choi mot minh
		luu(snap)
	_dong_menu()
	get_tree().paused = false
	get_tree().change_scene_to_file.call_deferred(CANH[stage])


func ve_menu() -> void:
	da_chet = false
	Mang.thoat_phong()
	_dong_menu()
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().change_scene_to_file.call_deferred("res://menu.tscn")


func lam_lai() -> void:
	if Mang.on:                       # 2 nguoi: chu phong cho ca hai choi lai
		if Mang.chu:
			Mang.lam_lai_ca_hai()
		return
	lam_lai_that()


func lam_lai_that() -> void:
	print("[luu] choi lai canh")
	da_chet = true
	_dong_menu()
	get_tree().paused = false
	if snap != null and snap.get("stage", "") != "intro" and not Mang.on:
		luu(snap)
	get_tree().reload_current_scene.call_deferred()


func thoat() -> void:
	luu_cai_dat()
	get_tree().quit()


# ------------------------------------------------------------------ tam dung
func tam_dung(canh) -> void:
	if _menu != null:
		return
	if canh != null and canh.has_method("snapshot") and not Mang.on:
		var s = canh.snapshot()
		if s != null:
			luu(s)
	get_tree().paused = not Mang.on   # 2 nguoi: game van chay (ban kia van dang choi)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var lop := CanvasLayer.new()
	lop.layer = 50
	lop.process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().current_scene.add_child(lop)
	var b := BangChon.new()
	b.nen_toi = true
	lop.add_child(b)
	_menu = b
	_menu_tam_dung(b, canh)


func _menu_tam_dung(b: BangChon, canh) -> void:
	b.dat("TẠM DỪNG", "", ["Tiếp tục chơi", "Cài đặt", "Về menu chính", "Thoát game"],
			[true, true, true, true], true)
	b.chon = func(i: int) -> void:
		match i:
			-1, 0:
				_dong_menu()
				get_tree().paused = false
				if canh != null and not canh.dien_thoai:
					Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
			1:
				mo_cai_dat(b, func() -> void: _menu_tam_dung(b, canh))
			2:
				ve_menu()
			3:
				thoat()


func _dong_menu() -> void:
	if _menu != null and is_instance_valid(_menu):
		_menu.get_parent().queue_free()
	_menu = null


# ------------------------------------------------------------------ cai dat
func _hang_cai_dat() -> Array:
	return ["Âm lượng:  %d%%" % int(round(float(opt["am"]) * 100)),
			"Độ nhạy nhìn:  %.1f" % float(opt["nhay"]),
			"Hiện FPS:  %s" % ("bật" if opt["fps"] else "tắt"),
			"Quay lại"]


func mo_cai_dat(b: BangChon, xong: Callable) -> void:
	b.dat("CÀI ĐẶT", "chạm vào một dòng để đổi" if OS.has_feature("mobile")
			else "bấm vào dòng, hoặc ← → để chỉnh", _hang_cai_dat(), [true, true, true, true], true)
	b.chinh = func(i: int, d: int) -> void:
		match i:
			0:
				var v := float(opt["am"]) + 0.1 * d
				if v > 1.001:
					v = 0.0
				elif v < -0.001:
					v = 1.0
				opt["am"] = snappedf(v, 0.1)
			1:
				var v := float(opt["nhay"]) + 0.1 * d
				if v > 2.501:
					v = 0.3
				elif v < 0.299:
					v = 2.5
				opt["nhay"] = snappedf(v, 0.1)
			2:
				opt["fps"] = not opt["fps"]
		luu_cai_dat()
		b.muc = _hang_cai_dat()
	b.chon = func(i: int) -> void:
		if i < 0 or i == 3:
			b.chinh = Callable()
			xong.call()
		else:
			b.chinh.call(i, 1)
