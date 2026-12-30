extends Canh
# Canh mo dau: tiec sinh nhat (chep tu class Game cua sinhnhat18.py).
# Thoi nen -> uoc -> nhin dong ho -> ban ve -> tat den -> len giuong -> ngu -> chu mau.

var md: Khu
var K: Dictionary                 # hang so cua canh nay
var home: Array
var paths := [null, null, null]
var pers := []
var pst := []
var lamp: Dictionary
var cand: Dictionary
var moon: Dictionary
var moon2: Dictionary
var lamp_on := 1.0
var cand_on := 1.0
var door_yaw := 0.0
var shake := 0.0
var dread := 0.0
var msg_i := -1
var msg_chars := 0
var lie_from := []
var last_dt := 1.0 / 60.0
var _xong_md := false


func bat_dau() -> void:
	so_cua = 0
	nut_hien = ["dung", "dung2"]
	md = Khu.new()
	add_child(md)
	md.nap("md", sh)
	khu = md
	N = md.N
	K = md.D["hang"]
	home = md.D["home"]
	lamp = den_tu(md.D["lamp"])
	cand = den_tu(md.D["cand"])
	moon = den_tu(md.D["moon"])
	moon2 = den_tu(md.D["moon2"])
	for i in 3:
		var d := {}
		for k in ["b", "bs", "h", "m0", "m1", "legL", "legR", "armL", "armR"]:
			d[k] = N["p%d%s" % [i, k]]
		pers.append(d)
		var h: Array = home[i]
		pst.append({"pos": Vector3(h[0], 0, h[1]), "yaw": h[2], "base": h[2], "hyaw": 0.0,
				"hpitch": 0.0, "dead": false, "stand": 0.0, "walk": 0.0})
	pos = Vector3(0.0, K["EYE_H"], 3.2)
	yaw = 0.0
	pitch = -0.04
	phase = "FADE_IN"
	slots = []
	env.background_color = Color8(8, 8, 13)


func hud_items() -> Array:
	var out := []
	if objective != "":
		out.append(["obj", objective])
	if prompt != "":
		out.append(["prompt", prompt])
	if sub != null:
		out.append(["sub", [sub[0], sub[1]]])
	if phase == "MESSAGE":
		out.append(["vien_quy", [dread, t, shake]])
	elif dread > 0.01:
		out.append(["dread", dread])
	if phase == "MESSAGE" and msg_i >= 0 and msg_chars > 0:
		out.append(["msg_mau", [K["MSG_NGU"][msg_i], msg_chars]])
	return out


# ------------------------------------------------------------ tien ich
func noi(sp: String, tx: String, dur: float = -1.0) -> void:
	if dur < 0:
		dur = maxf(2.4, minf(6.0, 1.1 + tx.length() * 0.062))
	say(tx, dur, sp)


func run_lines(lines: Array, tag: String) -> void:
	for i in lines.size():
		var key := tag + str(i)
		if t >= lines[i][0] and not fired.has(key):
			fired[key] = true
			noi(lines[i][1], lines[i][2])


func near(tg: Array, r: float = 1.75) -> bool:
	var dx: float = pos.x - tg[0]
	var dz: float = pos.z - tg[1]
	return dx * dx + dz * dz < r * r


static func _smooth(x: float) -> float:
	x = clampf(x, 0, 1)
	return x * x * (3 - 2 * x)


func can_stand(x: float, z: float) -> bool:
	var P: float = K["PAD"]
	var R: Array = K["LR_ROOMS"]
	var ok := false
	for r in R:
		if r[0] + P <= x and x <= r[1] - P and r[2] + P <= z and z <= r[3] - P:
			ok = true
			break
	if not ok:
		for r in R.slice(2):
			if r[0] - .25 <= x and x <= r[1] + .25 and r[2] + .18 <= z and z <= r[3] - .18:
				ok = true
	if not ok:
		return false
	for b in K["BLOCK"]:
		if b[0] - P < x and x < b[1] + P and b[2] - P < z and z < b[3] + P:
			return false
	return true


# ------------------------------------------------------------ cap nhat
func update(dt: float) -> void:
	dt = minf(dt, 0.06)
	last_dt = dt
	t += dt
	total += dt
	events = []
	if sub != null and total > sub[2]:
		sub = null
	if not locked:
		yaw -= inp["look"].x * H["MOUSE_SENS"]
		pitch = clampf(pitch - inp["look"].y * H["MOUSE_SENS"], -1.35, 1.35)
		walk(dt, inp["move"])
	call("ph_" + phase.to_lower(), dt)
	cand["it"] = 0.85 * cand_on
	lamp["it"] = 2.45 * lamp_on
	N["lamp"].dat_em(1.5 * lamp_on + 0.02, true)
	N["door"].yaw = door_yaw
	# (truoc day dung trong phong ngu thi an het phong khach cho nhe may -> nhin ra cua thay trong tron)
	var in_br := false
	N["bedroom"].gone = not (pos.x < -1.6)
	for k in ["decor", "clock", "party", "candles", "door"]:
		N[k].gone = in_br
	N["flames"].gone = in_br or cand_on <= 0.5
	sync_people(in_br)


func walk(dt: float, mv: Vector2) -> void:
	if mv == Vector2.ZERO:
		bob *= 0.90
		return
	mv = mv.normalized()
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	var rx := cos(yaw)
	var rz := -sin(yaw)
	var vx: float = (fx * mv.y + rx * mv.x) * K["SPEED"] * dt
	var vz: float = (fz * mv.y + rz * mv.x) * K["SPEED"] * dt
	if can_stand(pos.x + vx, pos.z):
		pos.x += vx
	if can_stand(pos.x, pos.z + vz):
		pos.z += vz
	bob = minf(1.0, bob + dt * 5)


func sync_people(in_br: bool) -> void:
	var spk = sub[0] if sub != null else null
	var talker: int = K["SPEAKER_IDX"].get(spk, -1) if spk != null else -1
	var HIP: Array = K["HIP"]
	var SHO: Array = K["SHO"]
	for i in 3:
		var d: Dictionary = pers[i]
		var st: Dictionary = pst[i]
		var alive: bool = (not st["dead"]) and (not in_br)
		var k_up: float = st["stand"]
		var up := k_up >= 0.5
		var ny: float = K["NECK_SIT"] + (K["NECK_Y"] - K["NECK_SIT"]) * k_up
		var sway := 0.05 * sin(total * 0.8 + i * 2.1)
		var nod := 0.012 * sin(total * 1.3 + i)
		var moving: bool = paths[i] != null
		if moving:
			st["walk"] += last_dt * 7.4
		var amp := 0.46 if moving else 0.0
		var swg: float = sin(st["walk"]) * amp
		var Rb := Basis(Vector3.UP, st["yaw"])
		var limb := {"legL": [-1, HIP, 1.0], "legR": [1, HIP, -1.0],
				"armL": [-1, SHO, -0.8], "armR": [1, SHO, 0.8]}
		for k in d:
			var n: NutP = d[k]
			if k == "b":
				n.gone = not (alive and up)
				n.pos = st["pos"]
				n.yaw = st["yaw"]
				n.pitch = 0.0
			elif k == "bs":
				n.gone = not (alive and not up)
				n.pos = st["pos"]
				n.yaw = st["yaw"]
				n.pitch = 0.0
			elif limb.has(k):
				var L: Array = limb[k]
				var pv: Array = L[1]
				n.gone = not (alive and up)
				n.pos = st["pos"] + Rb * Vector3(L[0] * pv[0], pv[1], pv[2])
				n.yaw = st["yaw"]
				n.pitch = swg * L[2]
			else:
				n.gone = not alive
				n.pos = st["pos"] + Vector3(0, ny, 0)
				n.yaw = st["yaw"] + st["hyaw"] + sway
				n.pitch = st["hpitch"] + nod
		var openm := (i == talker) and sin(total * 17.0) > -0.15
		d["m0"].gone = not (alive and not openm)
		d["m1"].gone = not (alive and openm)


func aim_person(i: int, pt: Array, k: float, body_share: float = 0.62) -> void:
	var st: Dictionary = pst[i]
	if k <= 0.001:
		st["yaw"] = st["base"]
		st["hyaw"] = 0.0
		st["hpitch"] = 0.0
		return
	var p: Vector3 = st["pos"]
	var dx: float = pt[0] - p.x
	var dz: float = pt[2] - p.z
	var want := atan2(-dx, -dz)
	var delta := fposmod(want - st["base"] + PI, TAU) - PI
	st["yaw"] = st["base"] + delta * body_share * k
	st["hyaw"] = delta * (1 - body_share) * k
	var eh: float = K["EYE_Y"] - (K["NECK_Y"] - K["NECK_SIT"]) * (1.0 - st["stand"])
	var dy: float = pt[1] - (p.y + eh)
	st["hpitch"] = atan2(dy, maxf(0.3, Vector2(dx, dz).length())) * k


func step_person(i: int, dt: float) -> void:
	var p = paths[i]
	if p == null or p.is_empty():
		return
	var st: Dictionary = pst[i]
	var tg: Array = p[0]
	var cur: Vector3 = st["pos"]
	var d := Vector3(tg[0] - cur.x, 0, tg[1] - cur.z)
	var dist := d.length()
	if dist < 0.12:
		p.pop_front()
		if p.is_empty():
			paths[i] = null
		return
	d /= dist
	st["stand"] = 1.0
	cur += d * (1.55 * dt)
	cur.y = absf(sin(total * 7 + i)) * 0.035
	st["pos"] = cur
	st["yaw"] = atan2(-d.x, -d.z)
	st["base"] = st["yaw"]
	st["hyaw"] = 0.0
	st["hpitch"] = 0.0


# ------------------------------------------------------------ cac man
func ph_fade_in(_dt: float) -> void:
	fade = maxf(0.0, 1.0 - t / 2.6)
	locked = true
	if t > 1.0 and not fired.has("intro0"):
		fired["intro0"] = true
		noi("", "Sinh nhật thứ 18 của mày.", 4.0)
	if t > 3.2:
		locked = false
		goto_("PARTY")


func ph_party(_dt: float) -> void:
	run_lines(K["PARTY_LINES"], "party")
	objective = "Thổi nến"
	if t > 5.0 and near(K["CAKE"], 1.95):
		prompt = "[E]  Thổi nến"
		if inp.get("interact"):
			cand_on = 0.0
			ev("blow")
			prompt = ""
			goto_("WISH")
	else:
		prompt = ""


func ph_wish(_dt: float) -> void:
	objective = ""
	lamp_on = 0.30 if t < 2.2 else 1.0
	run_lines(K["WISH_LINES"], "wish")
	if t > 12.4:
		goto_("CLOCK")


func ph_clock(_dt: float) -> void:
	run_lines(K["CLOCK_LINES"], "clock")
	var k := 0.0
	if t < 1.0:
		k = 0.0
	elif t < 2.4:
		k = _smooth((t - 1.0) / 1.4)
	elif t < 5.4:
		k = 1.0
	else:
		k = 1.0 - _smooth((t - 5.4) / 1.4)
	var CP: Array = K["CLOCK_PT"]
	aim_person(2, CP, k * 0.88, 0.52)
	if 2.6 < t and t < 5.4:
		aim_person(1, CP, _smooth((t - 2.6) / 1.2) * 0.75, 0.35)
	elif 5.4 <= t and t < 6.8:
		aim_person(1, CP, (1 - _smooth((t - 5.4) / 1.4)) * 0.75, 0.35)
	if t > 13.2:
		for i in 3:
			var h: Array = home[i]
			paths[i] = [[h[0] * 0.5, 2.2 + i * 0.5], [0.0, 4.4], [0.0, 6.6]]
		ev("door")
		goto_("LEAVE")


func ph_leave(dt: float) -> void:
	run_lines(K["LEAVE_LINES"], "leave")
	for i in 3:
		pst[i]["stand"] = minf(1.0, pst[i]["stand"] + dt / 0.75)
	if t < 7.0:
		door_yaw = -1.45 * minf(1.0, t / 1.1)
	else:
		door_yaw = -1.45 * maxf(0.0, 1.0 - (t - 7.0) / 0.5)
	if t > 7.4 and not fired.has("leave_shut"):
		fired["leave_shut"] = true
		ev("shut")
	for i in 3:
		step_person(i, dt)
	if t > 10.8:
		for i in 3:
			pst[i]["dead"] = true
		goto_("ALONE")


func ph_alone(_dt: float) -> void:
	run_lines(K["ALONE_LINES"], "alone")
	objective = "Tắt đèn"
	if near(K["SWITCH"], 1.45):
		prompt = "[E]  Tắt đèn"
		if inp.get("interact"):
			lamp_on = 0.0
			ev("switch")
			prompt = ""
			objective = ""
			goto_("DARK")
	else:
		prompt = ""


func ph_dark(_dt: float) -> void:
	objective = "Về phòng ngủ"
	if t > 1.5 and not fired.has("dark0"):
		fired["dark0"] = true
		ev("ambience")
	if near(K["BED"], 1.7):
		objective = ""
		prompt = "[E]  Lên giường"
		if inp.get("interact"):
			prompt = ""
			lie_from = [pos, yaw, pitch]
			goto_("LIE")
	else:
		prompt = ""


func ph_lie(_dt: float) -> void:
	locked = true
	if t > 2.6 and not fired.has("lie_noi"):
		fired["lie_noi"] = true
		noi("", "Sinh nhật 18 này… không khác gì mỗi năm.", 4.2)
	var k := minf(1.0, t / 2.4)
	k = k * k * (3 - 2 * k)
	var p0: Vector3 = lie_from[0]
	var y0: float = lie_from[1]
	var pi0: float = lie_from[2]
	var tgt := Vector3(-7.5, 0.80, -2.45)
	pos = p0 * (1 - k) + tgt * k
	var ty := PI * 0.98
	var dy := fposmod(ty - y0 + PI, TAU) - PI
	yaw = y0 + dy * k
	pitch = pi0 * (1 - k) + 1.02 * k
	if t > 7.5:
		ev("heart")
		goto_("SLEEP")


func ph_sleep(_dt: float) -> void:
	if t < 1.1:
		eyelid = 0.75 * maxf(0.0, sin(t * 5.4))
	elif t < 2.0:
		eyelid = 0.1
	elif t < 2.9:
		eyelid = 0.9 * maxf(0.0, sin((t - 2.0) * 3.5))
	else:
		eyelid = minf(1.0, (t - 2.9) / 2.3)
	if eyelid >= 1.0:
		goto_("MESSAGE")


func ph_message(dt: float) -> void:
	eyelid = 1.0
	var L: Array = K["MSG_LICH"]
	var M: Array = K["MSG_NGU"]
	var TOC: Array = K["MSG_TOC"]
	msg_i = -1
	msg_chars = 0
	var dang := false
	for i in L.size():
		if L[i][0] <= t and t < L[i][2]:
			msg_i = i
			msg_chars = mini(M[i].length(), int((t - L[i][0]) / TOC[i]) + 1)
			dread = minf(1.0, 0.45 + (t - L[i][0]) / 3.0)
			dang = true
			break
	if not dang:
		dread = maxf(0.0, dread - dt * 2.2)
	for i in L.size():
		if t > L[i][0] and not fired.has("m_go%d" % i):
			fired["m_go%d" % i] = true
			ev("whisper")
		if t > L[i][1] and not fired.has("m_xong%d" % i):
			fired["m_xong%d" % i] = true
			if i == M.size() - 1:
				ev("stinger")
				shake = 1.0
			else:
				ev("heart")
				shake = 0.55
	shake = maxf(0.0, shake - dt * 1.4)
	if t > L[L.size() - 1][2] and not _xong_md:          # chu vua tat la sang cua 1 luon
		_xong_md = true
		Luu.vao("chasm")


# ------------------------------------------------------------ ve
func frame() -> void:
	var e := pos
	if not locked:
		e.y += sin(total * 8.5) * 0.022 * bob
		e.y += sin(total * 1.6) * 0.008
	var y := yaw
	var p := pitch
	if shake > 0:
		y += sin(total * 61) * 0.02 * shake
		p += sin(total * 47) * 0.02 * shake
	var L := []
	if lamp["it"] > 0.01:
		L.append(lamp)
	if cand["it"] > 0.01:
		L.append(cand)
	L.append(moon)
	L.append(moon2)
	var warm := Vector3(30, 25, 21) * lamp_on
	var cold := Vector3(7, 8, 14)
	var amb := warm.max(cold)
	var fogd := 0.052 if lamp_on > 0.5 else 0.085
	cam.position = e
	cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)
	_dat_den(L, e, [amb.x, amb.y, amb.z], [fogd, [8, 8, 13]], 2.0 if lamp_on < 0.5 else 1.0)
	khu.ap_het()


# ------------------------------------------------------------ thu tu dong
# SN18_MD=thu_muc : tu choi het canh mo dau, chup anh tung doan.
var _tb := 0
var _tt := 0.0


func thu_tu_dong() -> void:
	var S := OS.get_environment("SN18_MD")
	if S == "":
		return
	_tt += get_process_delta_time()
	var chup := func(ten: String) -> void:
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[md] chup ", ten, " phase=", phase, " fps=", Engine.get_frames_per_second())
	match _tb:
		0:
			if phase == "PARTY" and t > 1.5:
				chup.call("1_tiec")
				_tb = 1
				if OS.get_environment("SN18_MD_PK") != "":   # dung trong phong ngu nhin ra phong khach
					pos = Vector3(-5.6, K["EYE_H"], -0.6)
					yaw = -PI / 2
					pitch = -0.08
					_tb = 20
		20:
			if t > 2.2:
				chup.call("1b_tu_phong_ngu")
				pos = Vector3(0.0, K["EYE_H"], 3.2)
				yaw = 0.0
				_tb = 1
		1:
			if t > 5.2:
				pos = Vector3(0.0, K["EYE_H"], 0.6)
				yaw = 0.0
				pitch = -0.25
				bam_phim("interact")
				_tb = 2
		2:
			if phase == "WISH" and t > 1.0:
				chup.call("2_thoi_nen")
				_tb = 3
		3:
			if phase == "CLOCK" and t > 3.0:
				chup.call("3_dong_ho")
				_tb = 4
		4:
			if phase == "LEAVE" and t > 2.5:
				yaw = PI
				pitch = 0.0
				chup.call("4_ra_ve")
				_tb = 5
		5:
			if phase == "ALONE":
				pos = Vector3(-3.2, K["EYE_H"], 0.95)
				yaw = PI / 2
				pitch = 0.0
				bam_phim("interact")
				_tb = 6
		6:
			if phase == "DARK" and t > 0.5:
				chup.call("5_tat_den")
				pos = Vector3(-6.6, K["EYE_H"], -0.6)
				bam_phim("interact")
				_tb = 7
		7:
			if phase == "LIE" and t > 3.0:
				chup.call("6_giuong")
				_tb = 8
		8:
			if phase == "MESSAGE" and t > 1.2:
				chup.call("7a_vien")
				_tb = 9
		9:
			if t > 3.6:
				chup.call("7b_chu")
				_tb = 10
		10:
			if t > 5.2:
				chup.call("7c_bop")
				_tb = 11
		11:
			if t > 7.6:
				chup.call("7d_nut")
				_tb = 12


# che do 2 nguoi: canh phim, khong ve nhan vat ban
func hien_ban() -> bool:
	return false
