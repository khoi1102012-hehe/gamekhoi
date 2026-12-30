extends Node
# Autoload "Mang": che do 2 nguoi choi qua mang (chung Wi-Fi, hoac mang ao kieu Radmin VPN).
# - Chu phong (host) giu "su that" cua the gioi: quai vat chay o may chu, chuyen canh do chu quyet.
# - Moi may tu choi nhan vat cua minh, tu nhat do cua minh (do lay duoc 2 lan: moi nguoi mot lan).
# - Moi khung gui vi tri / tu the cua minh cho may kia de ve nhan vat ban (BanHinh).
# - Su kien (ban trung quai, quai chet, tom nguoi choi...) gui bang gui(ten, d); canh dang chay
#   nhan qua ham mang_su_kien(ten, d) neu co.

const CONG := 24518
const GUI_MOI := 1.0 / 20.0      # gui tu the 20 lan / giay

signal da_noi                    # hai may da noi voi nhau
signal mat_noi(ly_do: String)

var on := false                  # dang choi 2 nguoi (da noi)
var chu := false                 # minh la chu phong
var cho := false                 # dang cho ban vao phong / dang noi
var ban := {}                    # tu the moi nhat cua ban (pos, yaw, pitch, di, ngoi, khu, canh, chet, den)
var ban_moi := false
var _gui_t := 0.0
# chuyen canh cung nhau: ca hai deu xin vao canh X thi chu cho ca hai vao
var muon := ""                   # canh minh dang xin vao
var muon_s = null
var ban_muon := ""
var ban_s = null
var _lop: CanvasLayer
var _chu: Label
var _chu_het := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	multiplayer.peer_connected.connect(_khi_noi)
	multiplayer.peer_disconnected.connect(_khi_ban_thoat)
	multiplayer.connected_to_server.connect(func() -> void: pass)
	multiplayer.connection_failed.connect(_khi_noi_hong)
	multiplayer.server_disconnected.connect(_khi_chu_thoat)
	_lop = CanvasLayer.new()
	_lop.layer = 60
	add_child(_lop)
	_chu = Label.new()
	_chu.add_theme_font_size_override("font_size", 20)
	_chu.add_theme_color_override("font_color", Color(1, .86, .62))
	_chu.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	_chu.add_theme_constant_override("outline_size", 6)
	_chu.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_chu.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_chu.position.y = 54
	_chu.visible = false
	_lop.add_child(_chu)


func bao(chu_: String, lau := 3.0) -> void:
	_chu.text = chu_
	_chu.size.x = 0
	_chu.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_chu.position.y = 54
	_chu.visible = chu_ != ""
	_chu_het = Time.get_ticks_msec() / 1000.0 + lau


func _process(dt: float) -> void:
	if _chu.visible and Time.get_ticks_msec() / 1000.0 > _chu_het:
		_chu.visible = false
	if on and muon != "":
		bao("Đang chờ bạn kia cùng sang…", .3)


# ------------------------------------------------------------------ tao / vao phong
func tao_phong() -> String:
	thoat_phong()
	var p := ENetMultiplayerPeer.new()
	var e := p.create_server(CONG, 1)
	if e != OK:
		return "Không mở được phòng (cổng %d đang bận?)" % CONG
	multiplayer.multiplayer_peer = p
	chu = true
	cho = true
	return ""


func vao_phong(ip: String) -> String:
	thoat_phong()
	var p := ENetMultiplayerPeer.new()
	var e := p.create_client(ip.strip_edges(), CONG)
	if e != OK:
		return "Địa chỉ không đúng"
	multiplayer.multiplayer_peer = p
	chu = false
	cho = true
	return ""


func thoat_phong() -> void:
	if multiplayer.multiplayer_peer != null and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer):
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	on = false
	cho = false
	chu = false
	ban = {}
	muon = ""
	ban_muon = ""


# dia chi cua may minh de ban nhap vao (uu tien mang nha 192.168.x, mang ao Radmin 26.x)
func dia_chi() -> Array:
	var ds := []
	for a in IP.get_local_addresses():
		if a.contains(":") or a.begins_with("127.") or a.begins_with("169.254."):
			continue
		ds.append(a)
	ds.sort_custom(func(x: String, y: String) -> bool: return _hang(x) < _hang(y))
	return ds


func _hang(a: String) -> int:
	if a.begins_with("192.168."):
		return 0
	if a.begins_with("26."):
		return 1
	if a.begins_with("10."):
		return 2
	return 3


func _khi_noi(_id: int) -> void:
	print("[mang] da noi, chu=", chu)
	on = true
	cho = false
	bao("Đã nối với bạn!", 2.5)
	da_noi.emit()


func _khi_noi_hong() -> void:
	thoat_phong()
	mat_noi.emit("Không vào được phòng. Kiểm tra địa chỉ và chung mạng chưa.")


func _khi_ban_thoat(_id: int) -> void:
	var dang := on
	on = false
	ban = {}
	muon = ""
	if dang:
		bao("Bạn kia đã thoát. Bạn chơi tiếp một mình.", 5.0)
		mat_noi.emit("Bạn kia đã thoát")
	if chu:
		thoat_phong()


func _khi_chu_thoat() -> void:
	var dang := on
	thoat_phong()
	if dang:
		bao("Chủ phòng đã thoát. Bạn chơi tiếp một mình.", 5.0)
	mat_noi.emit("Chủ phòng đã thoát")


# ------------------------------------------------------------------ tu the
func gui_tu_the(dt: float, d: Dictionary) -> void:
	if not on:
		return
	_gui_t += dt
	if _gui_t < GUI_MOI:
		return
	_gui_t = 0.0
	_nhan_tu_the.rpc(d)


@rpc("any_peer", "unreliable_ordered")
func _nhan_tu_the(d: Dictionary) -> void:
	if ban.is_empty() or ban.get("canh", "") != d.get("canh", ""):
		print("[mang] ban o ", d.get("canh", ""), " / ", d.get("khu", ""))
	ban = d
	ban_moi = true


# ------------------------------------------------------------------ su kien
func gui(ten: String, d := {}) -> void:
	if on:
		_nhan_su_kien.rpc(ten, d)


@rpc("any_peer", "reliable")
func _nhan_su_kien(ten: String, d: Dictionary) -> void:
	var c := get_tree().current_scene
	if c != null and c.has_method("mang_su_kien"):
		c.mang_su_kien(ten, d)


# trang thai quai vat (chu gui moi khung, khong can chac den)
func gui_quai(d: Dictionary) -> void:
	if on and chu:
		_nhan_quai.rpc(d)


@rpc("authority", "unreliable_ordered")
func _nhan_quai(d: Dictionary) -> void:
	var c := get_tree().current_scene
	if c != null and c.has_method("mang_quai"):
		c.mang_quai(d)


# ------------------------------------------------------------------ chuyen canh cung nhau
# Luu.vao() goi xin_vao(): canh chi doi khi ca hai cung xin vao mot canh (hoac ban da chet / chua
# o canh nao). Chu phong quyet va bao may khach.
func xin_vao(stage: String, s) -> void:
	muon = stage
	muon_s = s
	_ban_xin.rpc(stage, s)
	_thu_di()


@rpc("any_peer", "reliable")
func _ban_xin(stage: String, s) -> void:
	ban_muon = stage
	ban_s = s
	_thu_di()


func _toi_chet() -> bool:
	var c := get_tree().current_scene
	return c != null and c.has_method("toi_da_chet") and c.toi_da_chet()


func _thu_di() -> void:
	if not chu:
		return
	if muon == "":
		# chu phong da chet (dang xem): ban qua cua thi ca hai cung qua
		if ban_muon != "" and _toi_chet():
			var st2 := ban_muon
			var s2 = ban_s
			_di.rpc(st2, s2)
			_di(st2, s2)
		return
	var ban_chet: bool = ban.get("chet", false)
	if ban_muon == muon or ban_chet:
		var st := muon
		var s = muon_s
		_di.rpc(st, s)
		_di(st, s)


# chu bat ca hai vao canh (choi moi, choi lai khi ca hai chet, sang cua sau)
func chu_vao(stage: String, s) -> void:
	if not chu:
		return
	_di.rpc(stage, s)
	_di(stage, s)


@rpc("authority", "call_remote", "reliable")
func _di(stage: String, s) -> void:
	muon = ""
	ban_muon = ""
	ban = {}
	Luu.vao_that(stage, s)


# ca hai chet: choi lai canh dang choi
func lam_lai_ca_hai() -> void:
	if chu:
		_lam_lai.rpc()
		_lam_lai()


@rpc("authority", "call_remote", "reliable")
func _lam_lai() -> void:
	muon = ""
	ban_muon = ""
	ban = {}
	Luu.lam_lai_that()
