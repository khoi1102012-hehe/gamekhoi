class_name BanHinh
extends Node3D
# Nhan vat cua nguoi choi kia (che do 2 nguoi): nguoi kieu anime tu file ban.bin (xuat tu Python),
# di / ngoi / chet theo tu the may kia gui sang. Chu phong la "ban.0", khach la "ban.1".

var khu_ban: Khu
var ng: KiUc.KuNguoi
var _pos := Vector3.ZERO
var _yaw := 0.0
var _co := false                 # da nhan duoc tu the lan nao chua
var _di := 0.0
var _nga := 0.0


func tao(sh: Shader) -> void:
	khu_ban = Khu.new()
	add_child(khu_ban)
	khu_ban.nap("ban", sh)
	khu_ban.dung_visible = true            # an / hien theo co visible cua nguoi
	var k := 1 if Mang.chu else 0          # hinh cua NGUOI KIA
	for ten in khu_ban.N:
		if not ten.begins_with("ban.%d." % k):
			khu_ban.N[ten].gone = true
			khu_ban.N[ten].ap()
	ng = KiUc.KuNguoi.new(khu_ban.N, "ban.%d." % k, khu_ban.D["nguoi"][k])
	ng.visible = false
	ng.sync()
	khu_ban.ap_het()


func vats() -> Array:
	return khu_ban.vats if khu_ban != null else []


# canh_ten / khu_ten: canh va khu (vuc / nha...) minh dang o; chi ve ban khi cung cho
func cap_nhat(dt: float, canh_ten: String, khu_ten: String, dang_xem := false) -> void:
	var b: Dictionary = Mang.ban
	var cung: bool = Mang.on and not b.is_empty() and b.get("canh", "") == canh_ten \
			and b.get("khu", "") == khu_ten and not dang_xem
	if cung:
		var c := get_viewport().get_camera_3d()
		if c != null and c.global_position.distance_to(Vector3(b["x"], float(b["y"]) + 1.0, b["z"])) < .55:
			cung = false                   # camera nam trong nguoi ban: an di cho khoi che
	ng.visible = cung
	if not cung:
		_co = false
		ng.sync()
		khu_ban.ap_het()
		return
	var p := Vector3(b["x"], b["y"], b["z"])
	if not _co or p.distance_to(_pos) > 3.0:
		_pos = p
		_yaw = b["yaw"]
		_co = true
	var cu := _pos
	_pos = _pos.lerp(p, minf(1.0, dt * 12.0))
	var dy := fposmod(float(b["yaw"]) - _yaw + PI, TAU) - PI
	_yaw += dy * minf(1.0, dt * 12.0)
	var toc := Vector2(_pos.x - cu.x, _pos.z - cu.z).length() / maxf(dt, .001)
	_di = move_toward(_di, clampf(toc / 2.2, 0.0, 1.6), dt * 6.0)
	ng.pos = _pos
	ng.yaw = _yaw                          # cung kieu goc voi camera (nhin theo -z khi yaw = 0)
	ng.ngoi = 0.0
	ng.quy = .55 if b.get("ngoi", false) else 0.0
	ng.dau_x = -float(b.get("pitch", 0.0)) * .6
	var chet: bool = b.get("chet", false)
	_nga = move_toward(_nga, 1.45 if chet else 0.0, dt * 3.0)
	ng.nga = _nga
	if _di > .05:
		ng.buoc_di(dt, _di)
	else:
		ng.buoc_di(dt, 0.0)
	ng.sync()
	khu_ban.ap_het()


# mat cua ban (de xem ban choi khi minh da chet)
func mat() -> Vector3:
	return _pos + Vector3(0, 1.6, 0)
