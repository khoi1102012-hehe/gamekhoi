class_name Cua3Goc
extends Canh
# CUA 3 (den) - phan nen: du lieu, di chuyen, do cam tay, den, ve HUD.
# Chep tu class Chapter3 cua sinhnhat18.py. Cac canh (keo, phong, xac, nhat ki,
# go chu, ban, chia khoa, dom lua, ki uc, tinh day, da cong) o cua3.gd.

const TEN_DO := {"den": "Đèn pin", "sung": "Súng", "thanh": "Thánh giá", "cuon": "Cuộn giấy",
		"giay": "Tờ giấy", "bua": "Lá bùa", "khoa_den": "Chìa khoá cổng", "shotgun": "Shotgun"}
const VM_BEN := ["vmTorch", "vmLens", "vmGun", "vmFlash", "vmBang", "vmSg", "vmSgChop"]

var c3: Khu
var K: Dictionary                 # moi hang so cua ban Python (hang.json)
var W: Dictionary                 # du lieu DnWorld (boxes, blockers, lamps, phong ...)
var L := {}                       # den theo ten
var nav: Quai.Luoi
var lord: DnMu
var phong: Array = []

var hL = null
var hR = null
var eye_h := 1.66
var step_cd := 0.0
var white := 0.0
var choang := 0.0
var flash := 0.0
var shake := 0.0
var dread := 0.0
var deaths := 0
var chet_han := false
var chet_t := 0.0
var dlg = null
var talk := 0.0
var talk_key = null
var zone := "tien"
var skel := {}
var sk_skull: NutP
var sk_jaw: NutP
var sk_neck: NutP
var skel_root := Vector3.ZERO
var skel_theo := true
var skel_yaw := 0.0
var skel_step := 0.0
var skel_walk := false
var skel_gone := false
var doc_bang = null
var mo_cong := false
var door_y := 0.0
var lord_chet := false
var vms: Array = []
var _am_cang := -1.0


func bat_dau() -> void:
	so_cua = 3
	area = "temple"
	K = JSON.parse_string(FileAccess.get_file_as_string("res://du_lieu/hang.json"))
	c3 = Khu.new()
	c3.dung_visible = true
	add_child(c3)
	c3.nap("c3", sh)
	khu = c3
	N = c3.N
	am.nap_bang("c3")
	for k in c3.D["lights"]:
		L[k] = den_tu(c3.D["lights"][k])
	W = giai(c3.D["W"])
	phong = W["phong"]
	# (Khoi) ghe cua con mu: khoi chan cu chi phu phan giua -> mep be va hai cot hai ben di xuyen duoc
	solid(-2.7, 2.7, -39.4, -33.6, 3.0)
	solid(3.45, 4.55, -38.35, -34.65, 9.0)
	solid(-4.55, -3.45, -38.35, -34.65, 9.0)
	nav = Quai.Luoi.new([K["DN_X0"], K["DN_X1"], K["DN_Z0"], K["DN_Z1"]], W["blockers"], 0.40, 0.46)
	lord = DnMu.new(N, nav, k2("DN_MU_HOME"), K)
	lord.state = "dung"
	for k in ["vmHand", "vmCross", "vmCrossG", "vmCuon"]:
		vms.append(N[k])
	for k in VM_BEN:
		vms.append(N["vm_ben." + k + "R"])
		vms.append(N["vm_ben." + k + "L"])
		N[k].visible = false
	for nd in vms:
		nd.vm = true
	for bid in ["legL", "legR", "armL", "armR", "pelvis", "spine", "ribs", "vai"]:
		skel[bid] = N["skel." + bid]
	sk_skull = N["sk_skull"]
	sk_jaw = N["sk_jaw"]
	sk_neck = N["sk_neck"]
	inv = {"torch": false, "batt": 0, "gun": false, "ammo": 0, "box": 0, "le": 0, "cross": false,
			"cuon": false, "giay_quy": false, "bua": false, "khoa_den": false, "sg": false,
			"sg_nap": 0, "sg_du": 0}
	torch_batt = 150.0
	var s = Luu.snap
	var vi: Dictionary = {}
	if s is Dictionary and s.get("inv") is Dictionary:
		vi = s["inv"]
	for k in inv:
		if vi.has(k):
			inv[k] = vi[k]
	torch_batt = float(vi.get("torch_batt", 150.0))
	torch_on = false
	hL = "den" if inv["torch"] else null
	hR = "sung" if inv["gun"] else null
	var cs := k2("DN_CAU_SPAWN")
	pos = Vector3(cs.x, 0, cs.y)
	yaw = 0.0
	pitch = -0.04
	on_ground = true
	coyote = K["DN_COYOTE"]
	eye_h = K["DN_EYE_STAND"]
	phase = "CAU"
	fade = 1.0
	skel_root = Vector3(-1.0, 0.0, cs.y - 1.0)
	khoi_init()
	sync_skeleton(0.0)
	if s is Dictionary:
		deaths = int(s.get("deaths", 0))
		if s.get("moc"):
			ve_moc(s)
	objective = obj_text()


# ------------------------------------------------------------ du lieu
func giai(v):
	# {"_n": ten} -> NutP, {"_l": ten} -> den
	if v is Dictionary:
		if v.size() == 1 and v.has("_n"):
			return N.get(v["_n"])
		if v.size() == 1 and v.has("_l"):
			return L.get(v["_l"])
		var o := {}
		for k in v:
			o[k] = giai(v[k])
		return o
	if v is Array:
		var a := []
		for x in v:
			a.append(giai(x))
		return a
	return v


func k2(ten: String) -> Vector2:
	return Vector2(K[ten][0], K[ten][1])


func k3(ten: String) -> Vector3:
	return Vector3(K[ten][0], K[ten][1], K[ten][2])


static func a3(a) -> Vector3:
	return Vector3(a[0], a[1], a[2])


static func sm(x: float) -> float:
	x = clampf(x, 0, 1)
	return x * x * (3 - 2 * x)


static func quay(a: float) -> float:
	return fposmod(a + PI, TAU) - PI


static func rot_y(a: float) -> Basis:
	return Basis(Vector3.UP, a)


static func rot_x(a: float) -> Basis:
	return Basis(Vector3.RIGHT, a)


static func rot_z(a: float) -> Basis:
	return Basis(Vector3.BACK, a)


static func huong_toi(f: Vector3) -> Basis:
	# xoay truc -z cua vat ve huong f
	f = f / maxf(f.length(), 1e-6)
	var z := -f
	var up := Vector3.UP if absf(f.y) < .95 else Vector3.RIGHT
	var x := up.cross(z)
	x = x / maxf(x.length(), 1e-6)
	var y := z.cross(x)
	return Basis(x, y, z)


static func lau_nhai(txt: String) -> float:
	return maxf(0.8, minf(5.2, 0.40 + txt.length() * 0.052))


func play(k: String, vol: float = 1.0) -> void:
	ev(k, vol)


func co_phim(k: String) -> bool:
	var v = inp.get(k, false)
	if v is bool:
		return v
	if v is int or v is float:
		return v != 0
	return v != null


func set_lamp(Lp: Dictionary, base: float) -> void:
	for t in W["lamps"]:
		if is_same(t[0], Lp):
			t[1] = base


# ------------------------------------------------------------ va cham
func overlap(b: Array, x: float, z: float, r: float) -> bool:
	return x + r > b[0] and x - r < b[1] and z + r > b[2] and z - r < b[3]


func blocked3(x: float, z: float, y: float) -> bool:
	for b in W["boxes"]:
		if overlap(b, x, z, K["DN_BODY_R"]) and y < b[4] - K["DN_STEP"]:
			return true
	return false


func ground3(x: float, z: float, y: float) -> float:
	var gr := 0.0
	for b in W["boxes"]:
		if b[4] > gr and b[4] <= y + K["DN_STEP"] + .001 and overlap(b, x, z, K["DN_FOOT_R"]):
			gr = b[4]
	return gr


func solid(x0: float, x1: float, z0: float, z1: float, top: float, cho_nav := true) -> Array:
	var b := [minf(x0, x1), maxf(x0, x1), minf(z0, z1), maxf(z0, z1), top]
	W["boxes"].append(b)
	if cho_nav:
		W["blockers"].append([b[0], b[1], b[2], b[3], 0.0, top])
	return b


func bo_hop(b) -> void:
	if b == null:
		return
	var i: int = W["boxes"].find(b)
	if i >= 0:
		W["boxes"].remove_at(i)
	for j in W["blockers"].size():
		var bl: Array = W["blockers"][j]
		if is_equal_approx(bl[0], b[0]) and is_equal_approx(bl[1], b[1]) and is_equal_approx(bl[2], b[2]) \
				and is_equal_approx(bl[3], b[3]) and is_equal_approx(bl[5], b[4]):
			W["blockers"].remove_at(j)
			break


func lam_nav() -> void:
	nav = Quai.Luoi.new([K["DN_X0"], K["DN_X1"], K["DN_Z0"], K["DN_Z1"]], W["blockers"], 0.40, 0.46)
	lord.nav = nav
	lord.path = null


func thay_xuyen(eye: Vector3, xz: Vector2) -> bool:
	var x0 := eye.x
	var z0 := eye.z
	var n := maxi(2, int(Vector2(xz.x - x0, xz.y - z0).length() / .3))
	for i in range(1, n):
		var tt := float(i) / n
		var x := x0 + (xz.x - x0) * tt
		var z := z0 + (xz.y - z0) * tt
		for b in W["boxes"]:
			if b[4] > 2.0 and b[0] < x and x < b[1] and b[2] < z and z < b[3]:
				return false
	return true


# ------------------------------------------------------------ thoai
func say(text: String, dur: float = -1.0, who: String = "") -> void:
	sub = [who, text, total + dur, total]


func noi(who: String, text: String, dur: float, delay: float = 0.0) -> void:
	sub = [who, text, total + delay + dur, total + delay]


func start_dialog(lines: Array, then = null) -> void:
	if lines.is_empty():
		if then != null:
			then.call()
		return
	dlg = {"lines": lines, "i": 0, "then": then, "id": randi()}
	play("chime", .5)


func nhip_nhai() -> void:
	var who = null
	var txt := ""
	var key = null
	if dlg != null:
		who = dlg["lines"][dlg["i"]][0]
		txt = dlg["lines"][dlg["i"]][1]
		key = "dlg%d_%d" % [dlg["id"], dlg["i"]]
	elif sub != null and total >= sub[3]:
		who = sub[0]
		txt = sub[1]
		key = "sub" + str(who) + txt
	if key != talk_key:
		talk_key = key
		talk = lau_nhai(txt) if (who != null and who != "") else 0.0


func advance_dialog() -> void:
	if hud.go_dang_chay():
		hud.go_hien_het()
		return
	var d: Dictionary = dlg
	d["i"] += 1
	if d["i"] >= d["lines"].size():
		dlg = null
		talk = 0.0
		if d["then"] != null:
			d["then"].call()


func toast(text: String, dur: float = 2.6) -> void:
	note = text
	note_t = total + dur


# ------------------------------------------------------------ do dac
func co(k: String) -> bool:
	return hL == k or hR == k


func thanh_do() -> void:
	slots = [{"id": "tay", "label": "Trống", "have": true}]
	for pr in [["den", inv["torch"]], ["sung", inv["gun"]], ["shotgun", inv["sg"]], ["thanh", inv["cross"]],
			["giay", inv["giay_quy"]], ["bua", inv["bua"]], ["khoa_den", inv["khoa_den"]]]:
		slots.append({"id": pr[0], "label": TEN_DO.get(pr[0], pr[0]), "have": bool(pr[1])})
	var idx := {}
	for i in slots.size():
		idx[slots[i]["id"]] = i
	hand = {"L": idx.get(hL if hL != null else "tay", 0), "R": idx.get(hR if hR != null else "tay", 0)}


func ds_do() -> Array:
	var out := [null]
	for pr in [["den", "torch"], ["sung", "gun"], ["shotgun", "sg"], ["thanh", "cross"], ["cuon", "cuon"]]:
		if inv[pr[1]]:
			out.append(pr[0])
	return out


func doi_tay(tay: String, d: int = 0, slot: int = 0) -> void:
	var ds := ds_do()
	var cur = hL if tay == "L" else hR
	var k = null
	if slot:
		if slot - 1 >= ds.size():
			return
		k = ds[slot - 1]
	else:
		var i: int = ds.find(cur) if cur in ds else 0
		k = ds[posmod(i + d, ds.size())]
		if k != null and ((hL == k and tay == "R") or (hR == k and tay == "L")):
			k = ds[posmod(i + 2 * d, ds.size())]
	var other = hR if tay == "L" else hL
	if k != null and k == other:
		if tay == "L":
			hR = null
		else:
			hL = null
	if tay == "L":
		hL = k
	else:
		hR = k


func chon_o(i: int) -> void:
	# dien thoai: cham o tren thanh do
	thanh_do()
	if i >= slots.size() or not slots[i]["have"]:
		return
	var id: String = slots[i]["id"]
	if hand["R"] == i:
		if id == "den":
			if torch_batt < 30 and inv["batt"] > 0:
				inp["battery"] = true
			else:
				inp["torch"] = true
		elif id == "sung" or id == "shotgun":
			inp["reload"] = true
		return
	var ds := ds_do()
	var j := ds.find(null if id == "tay" else id)
	if j >= 0:
		inp["slot"] = j + 1


func du_tru() -> int:
	return int(inv["le"]) + int(inv["box"]) * int(K["DN_BANG"])


func gun_hand():
	return "R" if (co("sung") or co("shotgun")) else null


# ------------------------------------------------------------ bo xuong
func skel_at(off) -> Vector3:
	return skel_root + rot_y(skel_yaw) * a3(off)


func sync_skeleton(dt: float) -> void:
	if skel_gone:
		return
	if skel_walk and not skel_theo:
		var tg := k2("DN_CONG_XUONG")
		var dx := tg.x - skel_root.x
		var dz := tg.y - skel_root.z
		var d := Vector2(dx, dz).length()
		if d > .35:
			skel_root.x += dx / d * 2.0 * dt
			skel_root.z += dz / d * 2.0 * dt
			skel_step += dt * 3.8
			skel_yaw += quay(atan2(dx, dz) - skel_yaw) * minf(1.0, dt * 3.0)
		else:
			skel_walk = false
	var sw := sin(skel_step) * (.42 if skel_walk else 0.0)
	for bid in skel:
		var nd: NutP = skel[bid]
		var sk: Array = K["NG_SKEL"][bid]
		nd.Rm = null
		nd.pos = skel_at(sk[0])
		if skel_walk:
			nd.pos.y += absf(sin(skel_step)) * .045
		nd.yaw = sk[1] + skel_yaw
		var extra := 0.0
		if bid in ["legL", "armR"]:
			extra = sw
		elif bid in ["legR", "armL"]:
			extra = -sw
		nd.pitch = sk[2] + extra
	var p := skel_at(K["NG_SKULL_ON"])
	sk_skull.Rm = null
	sk_jaw.Rm = null
	sk_neck.Rm = null
	sk_skull.pos = p
	sk_jaw.pos = Vector3(p.x, p.y - .064, p.z)
	sk_skull.yaw = skel_yaw
	sk_jaw.yaw = skel_yaw
	var kt := minf(1.0, talk / 0.30) if talk > 0 else 0.0
	sk_jaw.pitch = .26 * kt * absf(sin(total * 12.0))
	sk_neck.pos = skel_at(K["NG_NECK_AT"])
	sk_neck.yaw = skel_yaw
	L["holy_light"]["pos"] = Vector3(skel_root.x, 1.30, skel_root.z)


func skel_nodes() -> Array:
	return skel.values() + [sk_skull, sk_jaw, sk_neck]


# ------------------------------------------------------------ khoi / bui
var khoi: Array = []


func khoi_init() -> void:
	for i in 30:
		khoi.append(N["khoi.%d" % i])


# ------------------------------------------------------------ nhin, quay dau
func look(rel: Vector2) -> void:
	yaw -= rel.x * K["DN_MOUSE_SENS"]
	pitch = clampf(pitch - rel.y * K["DN_MOUSE_SENS"], -1.35, 1.35)


func ngoanh(at: Vector3, dt: float, tocd := 1.5) -> void:
	var dx := at.x - pos.x
	var dz := at.z - pos.z
	var dy := at.y - (pos.y + eye_h)
	var d := Vector2(dx, dz).length()
	if d < .05:
		return
	var wy := atan2(-dx, -dz)
	var wp := atan2(dy, d)
	var k := minf(1.0, dt * tocd)
	yaw += quay(wy - yaw) * k
	pitch += (wp - pitch) * k


func eye_pos() -> Vector3:
	var e := pos
	e.y += eye_h
	if on_ground:
		e.y += sin(step_t * 9.0) * .022 * bob
	return e


func forward() -> Vector3:
	var cp := cos(pitch)
	return Vector3(-sin(yaw) * cp, sin(pitch), -cos(yaw) * cp)


func Rcam() -> Basis:
	return rot_y(yaw) * rot_x(pitch)


# ------------------------------------------------------------ di chuyen chung
func di_chuyen(dt: float, locked: bool) -> void:
	var mv: Vector2 = inp["move"]
	if locked:
		mv = Vector2.ZERO
	crouch = co_phim("crouch") and not locked
	var run := co_phim("sprint") and not crouch and mv.y > 0
	var spd: float = K["DN_SPD_CROUCH"] if crouch else (K["DN_SPD_RUN"] if run else K["DN_SPD_WALK"])
	var moving := mv != Vector2.ZERO
	if moving:
		mv = mv.normalized()
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		var rx := cos(yaw)
		var rz := -sin(yaw)
		var vx := (fx * mv.y + rx * mv.x) * spd * dt
		var vz := (fz * mv.y + rz * mv.x) * spd * dt
		if not blocked3(pos.x + vx, pos.z, pos.y):
			pos.x += vx
		if not blocked3(pos.x, pos.z + vz, pos.y):
			pos.z += vz
		bob = minf(1.0, bob + dt * 5)
		step_t += dt * (1.9 if run else (.55 if crouch else 1.0))
	else:
		bob *= .90
	var tgt: float = K["DN_EYE_CROUCH"] if crouch else K["DN_EYE_STAND"]
	eye_h += (tgt - eye_h) * minf(1.0, dt * 12)
	if co_phim("jump") and not locked:
		jump_buf = K["DN_JUMP_BUF"]
	jump_buf = maxf(0.0, jump_buf - dt)
	coyote = maxf(0.0, coyote - dt)
	if jump_buf > 0 and coyote > 0:
		vel_y = K["DN_JUMP_V"]
		on_ground = false
		coyote = 0.0
		jump_buf = 0.0
		play("jump", .5)
	vel_y -= K["DN_GRAV"] * dt
	pos.y += vel_y * dt
	var gr := ground3(pos.x, pos.z, pos.y)
	if pos.y <= gr + .001 and vel_y <= 0:
		if not on_ground and vel_y < -4.0:
			play("step", 1.0)
		pos.y = gr
		vel_y = 0.0
		on_ground = true
		coyote = K["DN_COYOTE"]
	else:
		on_ground = false
	step_cd -= dt
	if moving and on_ground and step_cd <= 0 and not crouch:
		step_cd = .33 if run else .55
		play("step", .8 if run else .5)


# ------------------------------------------------------------ ve
func nap_bang_f(f: float) -> Array:
	# [hien, dy] (nap_bang ben Python)
	if f < 0.32:
		return [true, -(f / 0.32) * 0.075]
	if f < 0.46:
		return [false, 0.0]
	if f < 0.82:
		return [true, -0.075 * (1.0 - (f - 0.46) / 0.36)]
	return [false, 0.0]


func vm(k: String, ben_trai: bool) -> NutP:
	return N["vm_ben." + k + ("L" if ben_trai else "R")]


# viet lai o cua3.gd
func ve_moc(_snap: Dictionary) -> void:
	pass


func obj_text() -> String:
	return ""
