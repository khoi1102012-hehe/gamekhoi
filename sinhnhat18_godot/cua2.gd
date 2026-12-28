extends Canh
# CUA 2: nghia trang, dau lau bi phong an (chep tu class Chapter2 cua sinhnhat18.py).
# Mo dau cong do hoa cong sat -> dau lau keu cuu -> dat dau len cot -> tim 8 khuc xuong
# -> xep xuong -> nghi le doc phep -> bo xuong song lai -> cung buoc qua cong trang.

var c2: Khu
var K: Dictionary
var boxes: Array = []
var door_box: Array
var bones: Array = []
var L := {}                       # den: lantern, skull_light, gate_light ...
var amb0: Array
var fog0: Array

var hL = null                     # tay trai: null / "den" / "sung"
var hR = null
var eye_h := 1.66
var step_cd := 0.0
var white := 0.0
var flash := 0.0
var shake := 0.0
var met := false
var carried: Array = []
var placed := 0
var dlg = null                    # {lines, i, then}
var mo_noi := {}
var ritual: Array = []
var ritual_i := 0
var rt := 0.0
var door_y := 0.0
var opening := false
var mo_rt := 21.0
var talk := 0.0
var talk_key = null
var dau := "dat"                  # dat / cam / be
var nghe_keu := false
var rune_sang := false
var dong: Array = []
var xep_i := 0
var xep_anim = null
var xep_tay := 0.0
var xep_nham := 0
var xep_nham_t := 0.0
var lui = null
var nhin_nguoi := false
var skel_root := Vector3.ZERO
var skel_k := 0.0
var skel_from := {}
var skull_from := Vector3.ZERO
var skull_k := 0.0
var walk_i := -1
var skel_gone := false
var skel_step := 0.0
var skel_yaw := 0.0
var xuong_di := false
var _het := false


func bat_dau() -> void:
	so_cua = 2
	area = "graveyard"
	c2 = Khu.new()
	add_child(c2)
	c2.nap("c2", sh)
	khu = c2
	N = c2.N
	am.nap_bang("c2")
	K = c2.D["hang"]
	boxes = c2.D["boxes"].duplicate(true)
	door_box = c2.D["door_box"]
	for b in c2.D["bones"]:
		var x: Dictionary = b.duplicate(true)
		x["node"] = N["bone_" + b["id"]]
		bones.append(x)
	for k in c2.D["lights"]:
		L[k] = den_tu(c2.D["lights"][k])
	amb0 = K["NG_AMB"]
	fog0 = K["NG_FOG"]
	var fc: Array = fog0[1]
	env.background_color = Color8(int(fc[0]), int(fc[1]), int(fc[2]))
	# do mang tu cua 1
	inv = {"torch": false, "batt": 0, "gun": false, "ammo": 0, "box": 0, "le": 0}
	torch_batt = 150.0
	var s = Luu.snap
	if s is Dictionary and s.get("inv") is Dictionary:
		var vi: Dictionary = s["inv"]
		for k in inv:
			if vi.has(k):
				inv[k] = vi[k]
		torch_batt = float(vi.get("torch_batt", 150.0))
	torch_on = bool(inv["torch"])
	hL = "den" if inv["torch"] else null
	hR = "sung" if inv["gun"] else null
	var sp: Array = K["NG_SPAWN"]
	pos = Vector3(sp[0], 0.0, sp[1])
	yaw = 0.0
	pitch = -0.06
	on_ground = true
	coyote = K["NG_COYOTE"]
	eye_h = K["NG_EYE_STAND"]
	phase = "INTRO"
	fade = 1.0
	objective = "Đến cánh cổng ở cuối nghĩa trang"
	skel_root = Vector3(0.0, 0.0, K["NG_ALTAR_C"][1] + 0.6)
	N["neck"].gone = true
	N["o_sang"].gone = true
	N["beam"].gone = true
	N["vmB"].visible = false
	for i in 40:
		N["khoi%d" % i].gone = true
	for i in 2:
		N["cuasat%d" % i].gone = true


func snapshot():
	var d := inv.duplicate()
	d["torch_batt"] = torch_batt
	return {"stage": "graveyard", "inv": d}


# ------------------------------------------------------------ tien ich
static func sm(x: float) -> float:
	x = clampf(x, 0, 1)
	return x * x * (3 - 2 * x)


static func lau_nhai(txt: String) -> float:
	return maxf(0.8, minf(5.2, 0.40 + txt.length() * 0.052))


static func quay(a: float) -> float:
	return fposmod(a + PI, TAU) - PI


func play(k: String, vol: float = 1.0) -> void:
	ev(k, vol)


func overlap(b: Array, x: float, z: float, r: float) -> bool:
	return x + r > b[0] and x - r < b[1] and z + r > b[2] and z - r < b[3]


func blocked2(x: float, z: float, y: float) -> bool:
	for b in boxes:
		if overlap(b, x, z, K["NG_BODY_R"]) and y < b[4] - K["NG_STEP"]:
			return true
	return false


func ground2(x: float, z: float, y: float) -> float:
	var gr := 0.0
	for b in boxes:
		if b[4] > gr and b[4] <= y + K["NG_STEP"] + .001 and overlap(b, x, z, K["NG_FOOT_R"]):
			gr = b[4]
	return gr


func say_timed(who: String, text: String, dur: float, delay: float = 0.0) -> void:
	sub = [who, text, total + delay + dur, total + delay]


func start_dialog(lines: Array, then = null) -> void:
	if lines.is_empty():
		if then != null:
			then.call()
		return
	dlg = {"lines": lines, "i": 0, "then": then}
	play("chime", .5)


func advance_dialog() -> void:
	if hud.go_dang_chay():
		hud.go_hien_het()
		return
	var d: Dictionary = dlg
	d["i"] += 1
	if d["i"] >= d["lines"].size():
		dlg = null
		talk = 0.0
		talk_key = null
		if d["then"] != null:
			d["then"].call()
	else:
		play("chime", .25)


func nhip_nhai() -> void:
	var who = null
	var txt := ""
	var key = null
	if dlg != null:
		who = dlg["lines"][dlg["i"]][0]
		txt = dlg["lines"][dlg["i"]][1]
		key = "dlg%d_%d" % [dlg.get_instance_id() if dlg is Object else hash(dlg["lines"]), dlg["i"]]
	elif sub != null:
		who = sub[0]
		txt = sub[1]
		key = "sub" + str(who) + txt
	if key != talk_key:
		talk_key = key
		talk = lau_nhai(txt) if (who != null and who != "") else 0.0


func co_phim(k: String) -> bool:
	var v = inp.get(k, false)
	if v is bool:
		return v
	if v is int or v is float:
		return v != 0
	return v != null


func toast(text: String, dur: float = 2.6) -> void:
	note = text
	note_t = total + dur


# ------------------------------------------------------------ khoi
func khoi_tick(tam: Vector3, rx: float, ry: float, dam: float, bay: float = 0.0) -> void:
	for i in 40:
		var nd: NutP = N["khoi%d" % i]
		if dam <= .01:
			nd.gone = true
			continue
		nd.gone = false
		var a := i * 2.39996 + total * (.45 + .02 * (i % 7))
		var r := .92 + .12 * sin(i * 1.7 + total * 1.3)
		nd.pos = Vector3(tam.x + cos(a) * rx * r * (1 + bay),
				tam.y + sin(a) * ry * r + bay * (1.2 + i % 5 * .3),
				tam.z - .25 + sin(a * 1.3 + i) * .25 * (1 + bay))
		nd.Rm = Basis(Vector3.UP, yaw) * (dam * (1.0 + .9 * bay) * (.75 + .3 * (i % 3)))


# ------------------------------------------------------------ mo dau
func mo_dau(dt: float) -> void:
	var tt := t
	fade = maxf(0.0, 1.0 - tt / 1.6)
	if inv["torch"]:
		torch_on = true
	var hoa := 6.2
	var Z1: float = K["NG_Z1"]
	if tt < 1.0:
		yaw = 0.0
		pitch = -.05
		pos.z = K["NG_MO_Z"]
	elif tt < 2.8:
		yaw = PI * sm((tt - 1.0) / 1.8)
		pitch = -.05 + .12 * sm((tt - 1.0) / 1.8)
	var tam := Vector3(0.0, 1.55, Z1 - .35)
	if tt < hoa:
		var dam := minf(1.0, .35 + maxf(0.0, tt - 3.6) / 2.0)
		khoi_tick(tam, 1.15, 1.55, dam)
		L["cong_do_light"]["it"] = .75 + .15 * sin(total * 9)
		N["cong_do_gl"].dat_em(1.2 + .4 * sin(total * 3))
	elif tt < hoa + 1.6:
		if not N["cong_do"].gone:
			N["cong_do"].gone = true
			N["cong_do_gl"].gone = true
			N["cong_do_long"].gone = true
			for i in 2:
				N["cuasat%d" % i].gone = false
			play("rumble", .8)
			flash = .35
		khoi_tick(tam, 1.15, 1.55, 1.0 - (tt - hoa) / 1.6, (tt - hoa) / 1.6)
		L["cong_do_light"]["it"] = maxf(0.0, .75 * (1 - (tt - hoa) / .6))
	else:
		khoi_tick(tam, 0, 0, 0)
		L["cong_do_light"]["it"] = 0.0
	if tt > 4.2 and not mo_noi.has("cam_on"):
		mo_noi["cam_on"] = true
		say_timed("Cổng", "Cảm ơn đã giúp ta được giải thoát.", 3.6)
	if 8.0 <= tt and tt < 9.6:
		var k := sm((tt - 8.0) / 1.6)
		yaw = PI * (1 - k)
		pitch = .07 * (1 - k) - .72 * k
	if tt > 9.8 and not mo_noi.has("mau"):
		mo_noi["mau"] = true
		say_timed("", "Máu à! Mũi tên này chỉ đi đâu vậy?", 2.8)
	if 12.6 <= tt and tt < 14.4:
		var k := sm((tt - 12.6) / 1.8)
		pos.z = K["NG_MO_Z"] - 2.0 * k
		pitch = -.72 * (1 - k) - .04 * k
		bob = 1.0
		step_t += dt
		var buoc := int((tt - 12.6) / .6)        # 3 buoc cho 2 m
		if buoc > int(mo_noi.get("buoc", -1)):
			mo_noi["buoc"] = buoc
			play("step", .5)
	if 14.4 <= tt and tt < 16.6:
		yaw = .62 * sin((tt - 14.4) / 2.2 * TAU)
		bob *= .9
	if tt > 14.7 and not mo_noi.has("nt"):
		mo_noi["nt"] = true
		say_timed("", "Nghĩa trang?", 2.4)
	if tt >= K["NG_MO_DAU"]:
		phase = "PLAY"
		yaw = 0.0
		objective = obj_text()


# ------------------------------------------------------------ do dac
const TEN_DO := {"den": "Đèn pin", "sung": "Súng", "dau_lau": "Đầu lâu", "xuong": "Xương"}


func thanh_do() -> void:
	slots = [{"id": "tay", "label": "Trống", "have": true}]
	slots.append({"id": "den", "label": "Đèn pin", "have": bool(inv["torch"])})
	slots.append({"id": "sung", "label": "Súng", "have": bool(inv["gun"])})
	slots.append({"id": "dau_lau", "label": "Đầu lâu", "have": dau == "cam"})
	slots.append({"id": "xuong", "label": "Xương", "have": not carried.is_empty(), "so": carried.size()})
	var idx := {}
	for i in slots.size():
		idx[slots[i]["id"]] = i
	hand = {"L": idx.get(hL if hL != null else "tay", 0), "R": idx.get(hR if hR != null else "tay", 0)}


func doi_do() -> void:
	thanh_do()
	var co := []
	for st in slots:
		if st["have"]:
			co.append(st["id"])
	if inp.get("slot"):
		var k: int = inp["slot"] - 1
		if k >= 0 and k < slots.size() and (slots[k]["have"] or k == 0):
			var m = slots[k]["id"]
			m = null if m == "tay" else m
			if m != hL:
				hR = m
		return
	var d := 1 if inp.get("scroll", 0) > 0 else -1
	var i: int = co.find(hR) if hR in co else 0
	for _j in co.size():
		i = (i + d + co.size()) % co.size()
		var m = null if co[i] == "tay" else co[i]
		if m != hL:
			hR = m
			return


func chon_o(i: int) -> void:
	thanh_do()
	if i >= slots.size() or not slots[i]["have"]:
		return
	if hand["R"] == i:
		if slots[i]["id"] == "den":
			if torch_batt < 30 and inv["batt"] > 0:
				inp["battery"] = true
			else:
				inp["torch"] = true
		elif slots[i]["id"] == "sung":
			inp["reload"] = true
		return
	inp["slot"] = i + 1


func co_sung() -> bool:
	return hL == "sung" or hR == "sung"


func co_den() -> bool:
	return hL == "den" or hR == "den"


func gun_hand():
	return "R" if co_sung() else null


func du_tru() -> int:
	return int(inv.get("le", 0)) + int(inv["box"]) * int(K["NG_BANG"])


func nap_dan() -> bool:
	if nap > 0 or not inv["gun"]:
		return false
	if inv["ammo"] >= K["NG_BANG"]:
		toast("Băng đạn đã đầy.")
		return false
	if du_tru() <= 0:
		toast("Không còn viên nào để nạp.")
		return false
	nap = K["NG_NAP_LAU"]
	nap_i = 0
	return true


func nap_xong() -> void:
	nap = 0.0
	var can: int = int(K["NG_BANG"]) - int(inv["ammo"])
	if not inv.has("le"):
		inv["le"] = 0
	while inv["le"] < can and inv["box"] > 0:
		inv["box"] -= 1
		inv["le"] += int(K["NG_BANG"])
	var lay: int = mini(can, inv["le"])
	inv["le"] -= lay
	inv["ammo"] += lay
	toast("Nạp xong. %d viên trong băng." % inv["ammo"])


func shoot() -> void:
	if nap > 0:
		return
	if inv["ammo"] <= 0:
		if du_tru() > 0:
			toast("Hết băng. Đang nạp…")
			nap_dan()
		else:
			toast("Hết đạn.")
		return
	inv["ammo"] -= 1
	recoil = 1.0
	muzzle = 0.075
	play("rumble", .35)
	flash = maxf(flash, .18)


# ------------------------------------------------------------ dau lau, xuong
func skull_dist() -> float:
	var s: Array = K["NG_SKULL_XZ"]
	return Vector2(pos.x - s[0], pos.z - s[1]).length()


func remaining() -> Array:
	return bones.filter(func(b): return b["state"] != "placed")


func meet_lines() -> Array:
	return c2.D["meet"]


func after_meet() -> void:
	met = true
	objective = obj_text()


func obj_text() -> String:
	if dau == "dat":
		return "Tìm người vừa kêu cứu" if nghe_keu else "Đi theo mũi tên máu"
	if dau == "cam":
		return "Đặt đầu lâu lên cột đá khắc chữ"
	if not met:
		return "Nói chuyện với đầu lâu"
	return "Tìm xương mang về cho đầu lâu: %d/%d" % [placed, bones.size()]


func hint_lines() -> Array:
	var S := "Đầu Lâu"
	var rem := remaining()
	if rem.is_empty():
		return []
	var field := rem.filter(func(b): return b["state"] == "field")
	if not field.is_empty():
		return [[S, "Ta còn thiếu %d phần. Ta cảm nhận được một phần %s." % [rem.size(), field[0]["hint"]]]]
	return [[S, "Ngươi đang cầm đủ rồi. Đặt chúng xuống trước mặt ta."]]


func deposit() -> void:
	var n := carried.size()
	var DG: Array = K["NG_DONG"]
	for b in carried:
		b["state"] = "placed"
		var nd: NutP = b["node"]
		var r := RandomNumberGenerator.new()
		r.seed = hash(b["id"] + "dong")
		var i := dong.size()
		nd.pos = Vector3(DG[0] + r.randf_range(-.16, .16), .02 + .032 * i, DG[1] + r.randf_range(-.16, .16))
		nd.yaw = r.randf_range(-3.1, 3.1)
		nd.pitch = r.randf_range(-.12, .12)
		nd.Rm = null
		nd.gone = false
		dong.append(b)
		placed += 1
	carried = []
	play("place", .9)
	L["flash_light"]["it"] = 3.2
	flash = 0.35
	objective = obj_text()
	var S := "Đầu Lâu"
	if placed >= bones.size():
		phase = "XEP"
		xep_i = 0
		objective = xep_muc()
		start_dialog([[S, "Đủ cả rồi. Giờ xếp từng khúc lại cho ta, đúng chỗ đất đang sáng."]])
		return
	start_dialog([[S, "Ahh… ta cảm thấy %d phần trở về. Còn %d phần nữa." % [n, remaining().size()]]]
			+ hint_lines())


func interact(pressed: bool) -> void:
	prompt = ""
	if dlg != null or not (phase in ["PLAY", "OPEN"]):
		return
	var px := pos.x
	var pz := pos.z
	if dau == "dat":
		var sk: NutP = N["skull"]
		if Vector2(px - sk.pos.x, pz - sk.pos.z).length() < 1.8:
			prompt = "[E]  Nhặt đầu lâu"
			if pressed:
				dau = "cam"
				play("chime", .7)
				objective = obj_text()
			return
	elif dau == "cam":
		if skull_dist() < 3.0:
			prompt = "[E]  Đặt đầu lâu lên cột đá"
			if pressed:
				dat_dau_len_be()
			return
	var best = null
	var bd := 1.8
	for b in bones:
		if b["state"] == "field":
			var d := Vector2(px - b["at"][0], pz - b["at"][1]).length()
			if d < bd:
				best = b
				bd = d
	if best != null:
		prompt = "[E]  Nhặt %s" % best["name"]
		if pressed:
			best["state"] = "held"
			best["node"].gone = true
			carried.append(best)
			play("chime", .7)
			flash = .25
			objective = obj_text() + "   (đang cầm %d)" % carried.size()
		return
	if skull_dist() < 4.6 and phase == "PLAY" and dau == "be":
		if not met:
			prompt = "[E]  Lại gần đầu lâu"
			if pressed:
				start_dialog(meet_lines(), after_meet)
		elif not carried.is_empty():
			prompt = "[E]  Đặt %d phần xương trước đầu lâu" % carried.size()
			if pressed:
				deposit()
		else:
			prompt = "[E]  Nói chuyện với đầu lâu"
			if pressed:
				start_dialog(hint_lines())


func dat_dau_len_be() -> void:
	var sk: NutP = N["skull"]
	var jw: NutP = N["jaw"]
	var S: Array = K["NG_SKULL_XZ"]
	var sp := Vector3(S[0], 1.86, S[1] + .05)
	sk.gone = false
	jw.gone = false
	sk.pos = sp
	sk.yaw = 0.0
	sk.pitch = 0.0
	jw.pos = Vector3(sp.x, sp.y - .064, sp.z)
	jw.yaw = 0.0
	jw.pitch = 0.0
	sk.Rm = null
	jw.Rm = null
	dau = "be"
	play("place", .9)
	flash = .3
	objective = obj_text()
	start_dialog(meet_lines(), after_meet)


# ------------------------------------------------------------ xep xuong
func xep_muc() -> String:
	return "Xếp xương vào chỗ đất sáng: %d/%d" % [xep_i, K["NG_XEP_THU"].size()]


func xuong(bid: String) -> Dictionary:
	for b in bones:
		if b["id"] == bid:
			return b
	return {}


func Rcam() -> Basis:
	return Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)


func tay_xuong(e: Vector3) -> void:
	var XT: Array = K["NG_XEP_THU"]
	if phase != "XEP" or xep_anim != null or xep_nham == 2 or xep_i >= XT.size():
		return
	var nd: NutP = xuong(XT[xep_i])["node"]
	var R := Rcam()
	nd.gone = false
	nd.pos = e + R * Vector3(.15, -.22, -.55)
	nd.Rm = (R * Basis(Vector3.UP, .9)) * .5


func ban_dat():
	var e := eye_pos()
	var f := forward()
	if f.y > -.04:
		return null
	var tt := -e.y / f.y
	if tt > 6.0:
		return null
	return Vector2(e.x + f.x * tt, e.z + f.z * tt)


func xep_bat_dau(b: Dictionary, p0: Vector3, y0: float, s0: float, dich: Array, xong_cb: Callable,
		x0: float = 0.0, dai0: float = 1.0, dai1: float = 1.0) -> void:
	# dai0/dai1: do dai khuc xuong (theo truc z) luc dau / luc dat xong (dat nham chi con nua khuc)
	var y1 := y0 + quay(0.0 - y0)
	xep_anim = {"b": b, "t": 0.0, "dur": 1.5, "p0": p0, "p1": Vector3(dich[0], .03, dich[1]),
			"y0": y0, "y1": y1, "s0": s0, "x0": x0, "xong": xong_cb, "dai0": dai0, "dai1": dai1}
	prompt = ""


func xep_tick(dt: float, click: bool) -> void:
	if phase != "XEP":
		return
	var o: NutP = N["o_sang"]
	var XT: Array = K["NG_XEP_THU"]
	if xep_anim != null:
		var A: Dictionary = xep_anim
		A["t"] += dt
		var k := minf(1.0, A["t"] / A["dur"])
		var e := sm(k)
		xep_tay = sin(PI * minf(1.0, k * 1.15))
		var nd: NutP = A["b"]["node"]
		var p: Vector3 = A["p0"] * (1 - e) + A["p1"] * e
		p.y += sin(PI * e) * .10
		nd.pos = p
		var dai: float = A["dai0"] * (1 - e) + A["dai1"] * e
		nd.Rm = (Basis(Vector3.UP, A["y0"] * (1 - e) + A["y1"] * e) * Basis(Vector3.RIGHT, A["x0"] * (1 - e))) \
				* (A["s0"] * (1 - e) + e) * Basis.from_scale(Vector3(1, 1, dai))
		if k >= 1.0:
			nd.Rm = null if A["dai1"] == 1.0 else Basis.from_scale(Vector3(1, 1, A["dai1"]))
			nd.yaw = 0.0
			nd.pitch = 0.0
			nd.pos = A["p1"]
			xep_anim = null
			xep_tay = 0.0
			play("place", .6)
			A["xong"].call()
		return
	if dlg != null or xep_i >= XT.size():
		return
	if xep_nham == 2 and total < xep_nham_t:
		o.gone = true
		return
	var bid: String = XT[xep_i]
	var b := xuong(bid)
	var so_: Array = K["NG_XEP_O"][bid]
	var kt: Array = K["NG_XEP_KT"][bid]
	var sx: float = so_[0]
	var sz: float = so_[1]
	var w: float = kt[0]
	var l: float = kt[1]
	o.gone = false
	o.pos = Vector3(sx, 0.0, sz)
	o.Rm = Basis.from_scale(Vector3(w + .06, 1.0, l + .06))
	o.dat_em(.32 + .12 * sin(total * 2.6))
	objective = xep_muc()
	var hit = ban_dat()
	var px := pos.x
	var pz := pos.z
	var cuoi := xep_i == XT.size() - 1
	var trung := false
	if hit == null:
		trung = false
	elif cuoi and xep_nham == 0:
		trung = Vector2(hit.x - px, hit.y - pz).length() < 4.0
	else:
		trung = Vector2(sx - px, sz - pz).length() < 3.6 \
				and pow((hit.x - sx) / (w + .3), 2) + pow((hit.y - sz) / (l + .3), 2) < 1.0
	prompt = ("[Chuột]  Đặt %s" % b["name"]) if trung else ""
	if dien_thoai and trung:
		prompt = "[Bắn]  Đặt %s" % b["name"]
	if not (trung and click):
		return
	var nd: NutP = b["node"]
	var p0 := nd.pos
	var y0 := yaw + .9
	var s0 := .5
	if xep_nham == 2:
		y0 = 0.0
		s0 = 1.0
	if cuoi and xep_nham == 0:
		xep_nham = 1
		var nham := func() -> void:
			xep_nham = 2
			xep_nham_t = total + 2.4
			say_timed("Đầu Lâu", "Ể. Đặt nhầm rồi kìa. Chân giữa?", 3.6)
		# chi cam nua khuc, sat xuong chau (Khoi: dai qua thi khong ao)
		var CG: Array = K["NG_CHAN_GIUA"]
		var l_x: float = K["NG_XEP_KT"][bid][1]
		var dich := [CG[0], float(K["NG_XEP_O"]["pelvis"][1]) + float(K["NG_XEP_KT"]["pelvis"][1]) * .5 + l_x * .25]
		xep_bat_dau(b, p0, y0, s0, dich, nham, pitch, 1.0, .5)
		return
	var dung := func() -> void:
		xep_i += 1
		xep_nham = 0 if cuoi else xep_nham
		if xep_i >= XT.size():
			bat_dau_lui()
	xep_bat_dau(b, p0, y0, s0, [sx, sz], dung, 0.0 if xep_nham == 2 else pitch, .5 if xep_nham == 2 else 1.0)


func bat_dau_lui() -> void:
	phase = "LUI"
	N["o_sang"].gone = true
	prompt = ""
	objective = ""
	var pts := []
	var S: Array = K["NG_SKULL_XZ"]
	if pos.z < S[1] + .9 and absf(pos.x) < 1.2:
		pts.append([1.6 if pos.x >= 0 else -1.6, pos.z])
	pts.append(K["NG_LUI_TOI"])
	lui = {"pts": pts, "i": 0}


func lui_tick(dt: float) -> void:
	if lui == null:
		return
	var px := pos.x
	var pz := pos.z
	if lui["i"] < lui["pts"].size():
		var tg: Array = lui["pts"][lui["i"]]
		var dx: float = tg[0] - px
		var dz: float = tg[1] - pz
		var d := Vector2(dx, dz).length()
		if d < .06:
			lui["i"] += 1
			return
		var dy := quay(atan2(-dx, -dz) - yaw)
		yaw += clampf(dy, -2.6 * dt, 2.6 * dt)
		pitch += (-.05 - pitch) * minf(1.0, dt * 4)
		if absf(dy) < .7:
			var st := minf(d, K["NG_SPD_WALK"] * dt)
			pos.x += dx / d * st
			pos.z += dz / d * st
			bob = 1.0
			step_t += dt
			step_cd -= dt
			if step_cd <= 0:
				step_cd = .55
				play("step", .5)
		return
	var e := eye_pos()
	var AC: Array = K["NG_ALTAR_C"]
	var tx: float = AC[0]
	var ty := .55
	var tz: float = AC[1] + .3
	var wy := atan2(-(tx - e.x), -(tz - e.z))
	var wp := atan2(ty - e.y, Vector2(tx - e.x, tz - e.z).length())
	var dy2 := quay(wy - yaw)
	yaw += clampf(dy2, -2.2 * dt, 2.2 * dt)
	pitch += clampf(wp - pitch, -1.2 * dt, 1.2 * dt)
	if absf(dy2) < .02 and absf(wp - pitch) < .02:
		lui = null
		start_ritual()


# ------------------------------------------------------------ nghi le
func start_ritual() -> void:
	var S := "Đầu Lâu"
	var X := "Bộ Xương"
	phase = "RITUAL"
	rt = 0.0
	ritual_i = 0
	objective = "Đứng yên nghe đầu lâu đọc phép"
	ritual = [
		[0.0, func() -> void: say_timed(S, "Đủ rồi… tám phần đã về đủ. Đứng yên, hãy nghe ta đọc phép.", 4.2)],
		[4.4, func() -> void:
			say_timed(S, "{CHU}", 3.8)
			glow(1.0)
			rune_sang = true],
		[8.4, func() -> void:
			say_timed(S, "Xương về với xương, tro về với tro… LÀNH LẠI!", 3.6)
			play("rumble", .9)
			glow(2.0)
			begin_assemble()],
		[12.6, func() -> void: begin_skull()],
		[14.6, func() -> void: nhin_nguoi = true],
		[15.4, func() -> void:
			say_timed(X, "Cảm ơn cậu rất nhiều.", 3.4)
			glow(1.4)],
		[19.2, func() -> void:
			opening = true
			mo_rt = rt
			play("rumble", .7)],
		[22.6, func() -> void:
			walk_i = 0
			finish_ritual()],
	]


func begin_assemble() -> void:
	skel_from = {}
	for b in bones:
		var nd: NutP = b["node"]
		skel_from[b["id"]] = [nd.pos, nd.yaw, nd.pitch]
	skel_k = 0.0001
	play("place", .9)


func begin_skull() -> void:
	skull_from = N["skull"].pos
	skull_k = 0.0001
	play("chime", .9)


func skel_at(off: Array) -> Vector3:
	return skel_root + Basis(Vector3.UP, skel_yaw) * Vector3(off[0], off[1], off[2])


func skel_pose(bid: String, k: float) -> Array:
	var sk: Array = K["NG_SKEL"][bid]
	var f: Array = skel_from[bid]
	var tgt := skel_at(sk[0])
	var lift := sin(minf(1.0, k) * PI) * 0.9
	var p: Vector3 = f[0] * (1 - k) + tgt * k
	p.y += lift
	return [p, f[1] * (1 - k) + (sk[1] + skel_yaw) * k, f[2] * (1 - k) + sk[2] * k]


func update_skeleton(dt: float) -> void:
	if skel_k <= 0:
		return
	if skel_k < 1.0:
		skel_k = minf(1.0, skel_k + dt / 3.4)
	var k := sm(skel_k)
	var WK: Array = K["NG_WALK"]
	if walk_i == WK.size() - 1 and not xuong_di \
			and Vector2(pos.x - skel_root.x, pos.z - skel_root.z).length() < 4.0:
		xuong_di = true
	var cho := walk_i == WK.size() - 1 and not xuong_di
	if walk_i >= 0 and not skel_gone and not cho:
		var tg: Array = WK[walk_i]
		var dx: float = tg[0] - skel_root.x
		var dz: float = tg[1] - skel_root.z
		var d := Vector2(dx, dz).length()
		if d < .12:
			walk_i += 1
			if walk_i >= WK.size():
				skel_gone = true
		else:
			var sp := 1.45 * dt
			skel_root.x += dx / d * sp
			skel_root.z += dz / d * sp
			skel_step += dt * 5.2
	if walk_i >= 0 and not skel_gone:
		var tg2: Array = WK[mini(walk_i, WK.size() - 1)]
		var want := atan2(tg2[0] - skel_root.x, tg2[1] - skel_root.z)
		skel_yaw += quay(want - skel_yaw) * minf(1.0, dt * 2.2)
	elif nhin_nguoi and not skel_gone:
		var want2 := atan2(pos.x - skel_root.x, pos.z - skel_root.z)
		skel_yaw += quay(want2 - skel_yaw) * minf(1.0, dt * 2.2)
	var swing := sin(skel_step) * (0.42 if walk_i >= 0 and not skel_gone else 0.0)
	for b in bones:
		var nd: NutP = b["node"]
		if skel_gone:
			nd.gone = true
			continue
		var ps := skel_pose(b["id"], k)
		nd.pos = ps[0]
		nd.yaw = ps[1]
		nd.Rm = null
		var extra := 0.0
		if b["id"] in ["legL", "armR"]:
			extra = swing
		elif b["id"] in ["legR", "armL"]:
			extra = -swing
		nd.pitch = ps[2] + extra * k
		if walk_i >= 0 and not skel_gone:
			nd.pos.y += absf(sin(skel_step)) * .035
	if skull_k > 0:
		skull_k = minf(1.0, skull_k + dt / 1.8)
		var kk := sm(skull_k)
		var sk: NutP = N["skull"]
		var jw: NutP = N["jaw"]
		var so: Array = K["NG_SKULL_ON"]
		var tgt := skel_root + Vector3(so[0], so[1], so[2])
		var p := skull_from * (1 - kk) + tgt * kk
		p.y += sin(kk * PI) * 0.7
		if skel_gone:
			sk.gone = true
			jw.gone = true
			N["neck"].gone = true
		else:
			sk.pos = p
			jw.pos = Vector3(p.x, p.y - .064, p.z)
			sk.yaw = skel_yaw
			jw.yaw = skel_yaw
			N["neck"].gone = not (kk > 0.25)
			N["neck"].pos = skel_at(K["NG_NECK_AT"])
			N["neck"].yaw = skel_yaw


func glow(k: float) -> void:
	L["flash_light"]["it"] = 2.6 * k
	flash = .4
	for b in bones:
		b["node"].dat_em(.7 * k)


func finish_ritual() -> void:
	phase = "OPEN"
	objective = "Cùng bộ xương bước qua cánh cổng trắng"


# ------------------------------------------------------------ cap nhat
func update(dt: float) -> void:
	dt = minf(dt, 0.05)
	events = []
	var click: bool = co_phim("shoot")
	total += dt
	t += dt
	talk = maxf(0.0, talk - dt)
	if not (phase in ["INTRO", "LUI"]):
		yaw -= inp["look"].x * K["NG_MOUSE_SENS"]
		pitch = clampf(pitch - inp["look"].y * K["NG_MOUSE_SENS"], -1.35, 1.35)
	if phase == "INTRO":
		mo_dau(dt)
	if phase == "LUI":
		lui_tick(dt)
	var dlg_truoc := dlg != null
	locked = dlg != null or phase in ["RITUAL", "END", "INTRO", "LUI"]
	if phase == "END":
		white = minf(1.0, white + dt * .5)
		if white >= 1.0 and not _het:
			_het = true
			var mang := inv.duplicate()
			mang["torch_batt"] = torch_batt
			het_cua("temple", mang)
		return
	if phase == "RITUAL":
		rt += dt
		while ritual_i < ritual.size() and rt >= ritual[ritual_i][0]:
			ritual[ritual_i][1].call()
			ritual_i += 1
		if rune_sang and not opening:
			var k := minf(1.0, (rt - 4.4) / 7.0)
			N["runes"].dat_em(1.6 + 2.6 * k)
			L["gate_light"]["it"] = .9 + 2.2 * k
		if opening:
			var k2 := minf(1.0, (rt - mo_rt) / 3.0)
			var tam := Vector3(0.0, 3.0, K["NG_Z0"] + 1.7)
			if k2 < .45:
				khoi_tick(tam, 3.0, 3.0, k2 / .45)
			else:
				if not N["door"].gone:
					N["door"].gone = true
					N["runes"].gone = true
					door_y = -6.5
					var j := -1
					for q in boxes.size():
						if boxes[q] == door_box:
							j = q
					if j >= 0:
						boxes.remove_at(j)
					flash = .4
					play("rumble", .8)
				var kk := (k2 - .45) / .55
				khoi_tick(tam, 3.0, 3.0, 1.0 - kk, kk)
				N["beam"].gone = false
				L["beam_light"]["it"] = 2.6 * kk
			shake = .015 * (1 - k2)
	nhip_nhai()
	update_skeleton(dt)
	if dlg != null:
		if inp.get("interact") or click:
			advance_dialog()
	# di chuyen
	var mv: Vector2 = inp["move"]
	if locked:
		mv = Vector2.ZERO
	crouch = co_phim("crouch") and not locked
	var run: bool = co_phim("sprint") and not crouch and mv.y > 0
	var spd: float = K["NG_SPD_CROUCH"] if crouch else (K["NG_SPD_RUN"] if run else K["NG_SPD_WALK"])
	var moving := mv != Vector2.ZERO
	if moving:
		mv = mv.normalized()
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		var rx := cos(yaw)
		var rz := -sin(yaw)
		var vx := (fx * mv.y + rx * mv.x) * spd * dt
		var vz := (fz * mv.y + rz * mv.x) * spd * dt
		if not blocked2(pos.x + vx, pos.z, pos.y):
			pos.x += vx
		if not blocked2(pos.x, pos.z + vz, pos.y):
			pos.z += vz
		bob = minf(1.0, bob + dt * 5)
		step_t += dt * (1.9 if run else (.55 if crouch else 1.0))
	else:
		bob *= .90
	var tgt_e: float = K["NG_EYE_CROUCH"] if crouch else K["NG_EYE_STAND"]
	eye_h += (tgt_e - eye_h) * minf(1.0, dt * 12)
	if inp.get("jump") and not locked:
		jump_buf = K["NG_JUMP_BUF"]
	jump_buf = maxf(0.0, jump_buf - dt)
	coyote = maxf(0.0, coyote - dt)
	if jump_buf > 0 and coyote > 0:
		vel_y = K["NG_JUMP_V"]
		on_ground = false
		coyote = 0.0
		jump_buf = 0.0
		play("jump", .5)
	vel_y -= K["NG_GRAV"] * dt
	pos.y += vel_y * dt
	var gr := ground2(pos.x, pos.z, pos.y)
	if pos.y <= gr + .001 and vel_y <= 0:
		if not on_ground and vel_y < -4.0:
			play("step", 1.0)
		pos.y = gr
		vel_y = 0.0
		on_ground = true
		coyote = K["NG_COYOTE"]
	else:
		on_ground = false
	if not (phase in ["INTRO", "LUI"]):      # canh dien tu dem buoc rieng (truoc day tru 2 lan -> tieng buoc dồn dap)
		step_cd -= dt
	if moving and on_ground and step_cd <= 0 and not crouch:
		step_cd = .33 if run else .55
		play("step", .8 if run else .5)
	# den pin, sung
	recoil = maxf(0.0, recoil - dt * 7.0)
	muzzle = maxf(0.0, muzzle - dt)
	if note != "" and total > note_t:
		note = ""
	if co_den():
		if inp.get("torch"):
			if torch_batt > 0:
				torch_on = not torch_on
			else:
				toast("Đèn hết pin. Nhấn R để thay.")
		if inp.get("battery"):
			if inv["batt"] > 0 and torch_batt < 30:
				inv["batt"] -= 1
				torch_batt = 210.0
				toast("Đã thay pin mới.")
			elif inv["batt"] <= 0:
				toast("Không còn viên pin nào.")
		if torch_on:
			torch_batt -= dt
			if torch_batt <= 0:
				torch_batt = 0.0
				torch_on = false
				toast("Đèn pin tắt ngóm.")
	if inp.get("hand_l") and not locked:
		if hL != null:
			hL = null
		else:
			hL = hR
			hR = null
	if inp.get("swap") and not locked:
		var tmp = hL
		hL = hR
		hR = tmp
	if not locked and (inp.get("scroll") or inp.get("slot")):
		doi_do()
	var NT: Array = K["NG_NAP_TIENG"]
	if nap > 0:
		nap = maxf(0.0, nap - dt)
		while nap_i < NT.size() and 1.0 - nap / K["NG_NAP_LAU"] >= NT[nap_i][0]:
			play(NT[nap_i][1], .85)
			nap_i += 1
		if nap <= 0:
			nap_xong()
	elif inp.get("reload") and not locked and phase != "XEP":
		if co_sung():
			nap_dan()
	if click and co_sung() and not locked and phase != "XEP":
		shoot()
	# dau lau keu cuu
	var sk: NutP = N["skull"]
	if dau == "dat" and not nghe_keu and phase == "PLAY" \
			and Vector2(pos.x - sk.pos.x, pos.z - sk.pos.z).length() < K["NG_KEU_XA"]:
		nghe_keu = true
		say_timed("???", "Hình như có người đến hả. Cứuu!!", 3.6)
		talk = 2.0
		objective = obj_text()
	if dau == "cam":
		sk.gone = true
		N["jaw"].gone = true
	interact(co_phim("interact") and dlg == null and not locked)
	xep_tick(dt, click and not dlg_truoc)
	if phase in ["PLAY", "OPEN"] and pos.z < K["NG_Z0"] - 3.2 and door_y < -4:
		phase = "END"
		objective = ""
	flash = maxf(0.0, flash - dt)
	L["flash_light"]["it"] = maxf(0.0, L["flash_light"]["it"] - dt * 4.0)
	var jaw: NutP = N["jaw"]
	var kt := minf(1.0, talk / 0.30) if talk > 0 else 0.0
	if dau == "be":
		jaw.pitch = 0.30 * kt * absf(sin(total * 13.0))
	if dau != "be" and skull_k <= 0:
		L["skull_light"]["pos"] = sk.pos + Vector3(0, .6, 0)
	L["skull_light"]["it"] = .8 + .25 * sin(total * 3.1) + (.5 if talk > 0 else 0.0)
	if not rune_sang:
		L["gate_light"]["it"] = (.8 + .2 * sin(total * 1.7)) if door_y > -1 else 0.0
	elif door_y < -1:
		L["gate_light"]["it"] = 0.0
	if sub != null and total > sub[2]:
		sub = null
	thanh_do()


# ------------------------------------------------------------ ve
func eye_pos() -> Vector3:
	var e := pos
	e.y += eye_h
	if on_ground:
		e.y += sin(step_t * 9.0) * .022 * bob
	return e


func forward() -> Vector3:
	var cp := cos(pitch)
	return Vector3(-sin(yaw) * cp, sin(pitch), -cos(yaw) * cp)


func sync_hands(e: Vector3) -> void:
	var R := Rcam()
	var b := bob
	var bx := sin(step_t * 9.0) * .013 * b
	var by := -absf(cos(step_t * 9.0)) * .011 * b + .042
	if not on_ground:
		by -= .02
	var base := e + R * Vector3(bx, by, 0.0)
	var NL: float = K["NG_NAP_LAU"]
	var nk := sin(PI * (1.0 - nap / NL)) if nap > 0 else 0.0
	var f_nap := (1.0 - nap / NL) if nap > 0 else 1.0
	var bang_hien := false
	var bang_dy := 0.0
	if nap > 0:
		if f_nap < 0.32:
			bang_hien = true
			bang_dy = -(f_nap / 0.32) * 0.075
		elif f_nap < 0.46:
			bang_hien = false
		elif f_nap < 0.82:
			bang_hien = true
			bang_dy = -0.075 * (1.0 - (f_nap - 0.46) / 0.36)
	var gun_base := e + R * Vector3(bx - nk * .030, by - recoil * .012 + nk * .100, recoil * .075 + nk * .055)
	var sd := -1.0 if hL == "sung" else 1.0
	for k in ["vmL", "vmR", "vmB", "vmTorch", "vmLens", "vmGun", "vmFlash", "vmBang"]:
		var nd: NutP = N[k]
		var g: bool = k in ["vmGun", "vmFlash", "vmBang"]
		if g:
			var dy := bang_dy if k == "vmBang" else 0.0
			nd.pos = gun_base + R * Vector3(-nk * .055 * sd, dy, 0.0)
		else:
			nd.pos = base
		nd.yaw = yaw + (nk * .030 if g else 0.0)
		nd.pitch = pitch
	var cd := co_den()
	var sang := cd and torch_on and torch_batt > 0
	var cs := co_sung()
	N["vmTorch"].visible = cd
	N["vmLens"].visible = sang
	N["vmL"].visible = not cd and not inv["torch"]
	N["vmB"].visible = false
	N["vmGun"].visible = cs
	N["vmBang"].visible = cs and bang_hien
	N["vmFlash"].visible = muzzle > 0 and nap <= 0
	N["vmR"].visible = not cs and cd
	if phase == "XEP":
		N["vmGun"].visible = false
		N["vmBang"].visible = false
		N["vmFlash"].visible = false
		N["vmR"].visible = true
		var k2 := xep_tay
		N["vmR"].pos = base + R * Vector3(-.03 * k2, -.10 * k2, -.26 * k2)
		N["vmR"].pitch = pitch - .5 * k2


func lights_ds(e: Vector3) -> Array:
	var out := []
	var f := forward()
	var right := Basis(Vector3.UP, yaw) * Vector3(1, 0, 0)
	if co_den():
		if torch_on and torch_batt > 0:
			var w := clampf(torch_batt / 25.0, .25, 1.0)
			var tl: Dictionary = L["torch_light"]
			tl["it"] = 1.18 * w * (1 + .05 * sin(total * 31) * (1.2 - w))
			tl["pos"] = e + f * 0.15
			tl["dir"] = f
			out.append(tl)
	else:
		var ln: Dictionary = L["lantern"]
		ln["pos"] = e + f * .45 - right * .22 + Vector3(0, -.18, 0)
		ln["it"] = 0.10 if inv["torch"] else 1.15 * (1 + .05 * sin(total * 9))
		out.append(ln)
	if muzzle > 0:
		var fg: Dictionary = L["flash_gun"]
		fg["pos"] = e + f * 0.6
		fg["it"] = 7.5 * (muzzle / 0.075)
		out.append(fg)
	if skel_k > 0 and not skel_gone:
		L["skull_light"]["pos"] = Vector3(skel_root.x, skel_root.y + 1.15, skel_root.z)
	var S: Array = K["NG_SKULL_XZ"]
	if absf(pos.x - S[0]) < 30 and absf(pos.z - S[1]) < 24:
		out.append(L["skull_light"])
	if L["gate_light"]["it"] > 0:
		out.append(L["gate_light"])
	if L["flash_light"]["it"] > 0.01:
		out.append(L["flash_light"])
	if L["beam_light"]["it"] > 0.01:
		out.append(L["beam_light"])
	if L["cong_do_light"]["it"] > 0.01:
		out.append(L["cong_do_light"])
	return out


func frame() -> void:
	var e := eye_pos()
	sync_hands(e)
	tay_xuong(e)
	var y := yaw
	var p := pitch
	if shake > 0:
		y += sin(total * 51) * shake
		p += sin(total * 43) * shake
	var amb := amb0
	if flash > 0:
		var k := flash * 40
		amb = [amb0[0] + k, amb0[1] + k, amb0[2] + k * 1.3]
	cam.position = e
	cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)
	_dat_den(lights_ds(e), e, amb, fog0, 1.8)
	khu.ap_het()


func hud_items() -> Array:
	var out := []
	out.append(["cross", co_sung()])
	if objective != "":
		out.append(["obj", objective])
	if prompt != "" and dlg == null:
		out.append(["prompt", prompt])
	var entry = null
	if dlg != null:
		entry = [dlg["lines"][dlg["i"]][0], dlg["lines"][dlg["i"]][1], true]
	elif sub != null and total >= sub[3]:
		entry = [sub[0], sub[1], false]
	if entry != null:
		var txt: String = entry[1]
		var go_chu := true
		if "{CHU}" in txt:
			var r := RandomNumberGenerator.new()
			r.seed = int(total * 13.0)
			var G: String = K["GLYPH_CONG"]
			var cum := []
			for _i in 4:
				var w := ""
				for _j in r.randi_range(3, 6):
					w += G[r.randi_range(0, G.length() - 1)]
				cum.append(w)
			txt = " ".join(cum)
			go_chu = false
		out.append(["sub", [entry[0], txt, entry[2], go_chu]])
	var bits := []
	if co_den():
		bits.append("Đèn %s · pin %d%% · dự phòng %d" % ["BẬT" if torch_on else "tắt",
				maxi(0, int(torch_batt / 210 * 100)), inv["batt"]])
	if co_sung():
		if nap > 0:
			var n := int(round((1.0 - nap / K["NG_NAP_LAU"]) * 10))
			bits.append("Nạp đạn  " + "█".repeat(n) + "·".repeat(10 - n))
		else:
			bits.append("Súng  %d/%d viên  (dự trữ %d)  ·  R nạp đạn" % [inv["ammo"], int(K["NG_BANG"]), du_tru()])
	if not bits.is_empty():
		out.append(["corner", bits])
	out.append(["hotbar"])
	if note != "":
		out.append(["note", note])
	if white > 0:
		out.append(["white", white])
	return out


# ------------------------------------------------------------ thu tu dong
# SN18_C2=tien_to : tu choi het cua 2, chup anh tung doan.
var _tb := 0
var _tt := 0.0
var _bi := 0
var _tb_cu := -1


func thu_tu_dong() -> void:
	var S := OS.get_environment("SN18_C2")
	if S == "":
		return
	_tt += get_process_delta_time()
	var chup := func(ten: String) -> void:
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[c2] chup ", ten, " phase=", phase, " fps=", Engine.get_frames_per_second(), " obj=", objective)
	var den := func(x: float, z: float, nhin_x: float, nhin_z: float) -> void:
		pos = Vector3(x, ground2(x, z, 5.0), z)
		vel_y = 0.0
		yaw = atan2(-(nhin_x - x), -(nhin_z - z))
		pitch = -0.25
	if dlg != null and fmod(_tt, 0.5) < get_process_delta_time():
		bam_phim("interact")
		return
	if _tb != _tb_cu:
		_tb_cu = _tb
		print("[c2] buoc ", _tb, " dau=", dau, " met=", met, " phase=", phase, " placed=", placed, " dlg=", dlg != null)
	match _tb:
		0:
			if phase == "INTRO" and t > 5.0 and not fired.has("a"):
				fired["a"] = true
				chup.call("1_cong_do")
			if phase == "INTRO" and t > 10.5 and not fired.has("b"):
				fired["b"] = true
				chup.call("2_mui_ten")
			if phase == "PLAY":
				_tb = 1
		1:
			var DD: Array = K["NG_DAU_DAT"]
			den.call(DD[0] + 1.2, DD[1] + 1.0, DD[0], DD[1])
			pitch = -0.6
			_tb = 2
			_tt = 0
		2:
			if _tt > 1.0:
				chup.call("3_dau_lau")
				bam_phim("interact")
				_tb = 3
				_tt = 0
		3:
			if _tt > 0.5:
				var SX: Array = K["NG_SKULL_XZ"]
				den.call(SX[0], SX[1] + 2.2, SX[0], SX[1])
				bam_phim("interact")
				_tb = 4
				_tt = 0
		4:
			if dau == "be" and dlg == null and met and _tt > 1.0:
				_tb = 5
				_bi = 0
		5:
			if _bi < bones.size():
				var b: Dictionary = bones[_bi]
				den.call(b["at"][0] + 0.8, b["at"][1] + 0.8, b["at"][0], b["at"][1])
				_tb = 6
				_tt = 0
			else:
				var SX: Array = K["NG_SKULL_XZ"]
				den.call(SX[0] + 0.5, SX[1] + 2.4, SX[0], SX[1])
				_tb = 7
				_tt = 0
		6:
			if _tt > 0.4:
				if _bi == 2:
					chup.call("4_xuong")
				bam_phim("interact")
				_bi += 1
				_tb = 5
		7:
			if _tt > 0.5:
				bam_phim("interact")
				_tb = 8
				_tt = 0
		8:
			if phase == "XEP" and dlg == null and _tt > 1.0:
				_tb = 9
				_tt = 0
		9:
			if phase != "XEP":
				_tb = 10
				return
			if xep_anim != null or _tt < 0.4:
				return
			var XT: Array = K["NG_XEP_THU"]
			if xep_i >= XT.size():
				return
			var bid: String = XT[xep_i]
			var o: Array = K["NG_XEP_O"][bid]
			if xep_nham == 2 and total < xep_nham_t:
				if not fired.has("nham") and total > xep_nham_t - 1.2:
					fired["nham"] = true
					var cg: Array = K["NG_CHAN_GIUA"]
					pos = Vector3(cg[0] + .3, 0, cg[1] + 1.5)
					yaw = atan2(-(cg[0] - pos.x), -(cg[1] - .2 - pos.z))
					pitch = -.75
				elif fired.has("nham") and not fired.has("nham_chup") and total > xep_nham_t - .6:
					fired["nham_chup"] = true
					chup.call("5b_dat_nham")
				return
			pos = Vector3(o[0] + 1.6, 0, o[1] + 1.6)
			var e := Vector3(pos.x, eye_h, pos.z)
			var tg := Vector3(o[0], 0, o[1])
			yaw = atan2(-(tg.x - e.x), -(tg.z - e.z))
			pitch = atan2(tg.y - e.y, Vector2(tg.x - e.x, tg.z - e.z).length())
			if xep_i == 3 and not fired.has("x"):
				fired["x"] = true
				chup.call("5_xep")
			bam_phim("shoot")
			_tt = 0
		10:
			if phase == "RITUAL" and rt > 5.0 and not fired.has("r1"):
				fired["r1"] = true
				chup.call("6_doc_phep")
			if phase == "RITUAL" and rt > 13.5 and not fired.has("r2"):
				fired["r2"] = true
				chup.call("7_bo_xuong")
			if phase == "OPEN":
				_tb = 11
				_tt = 0
		11:
			if _tt > 1.5 and not fired.has("o"):
				fired["o"] = true
				pos = Vector3(skel_root.x + 1.5, 0, skel_root.z + 2.5)
				yaw = atan2(-(skel_root.x - pos.x), -(skel_root.z - pos.z))
				pitch = -0.05
			if _tt > 4.0 and not fired.has("o2"):
				fired["o2"] = true
				chup.call("8_cong_trang")
			if _tt > 8.0:
				pos = Vector3(0.3, 0, K["NG_Z0"] - 3.6)
				_tb = 12
		12:
			if phase == "END" and white > 0.5 and not fired.has("e"):
				fired["e"] = true
				chup.call("9_trang")
