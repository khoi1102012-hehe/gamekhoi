extends Canh
# Sinh nhat thu 18 - ban Godot: CUA 1 day du.
# Moi vat the xuat thang tu ban Python (cong_cu/xuat_nha.py) nen y het ban cu.
# Logic chep tu class Chapter cua sinhnhat18.py: cung ten ham, cung con so.

var vuc: Khu
var nha: Khu


# nguoi choi
var stand_k := 0.0
var cui := 0.0
var khoa_xac := false
var rung_cam := 0.0
var nhin_tay := 0.0
var lat_tay := 0.0
var respawn_pt := Vector3.ZERO

# do dac
var safe_open := false
var safe_t := 0.0
var gate_open := false
var cong_i := 0
var cong_t := 0.0
var mat_k := 0.0
var nem_t := -1.0
var nem_reg := {}
var nem_keu := {}
var den_dat = null
var doc_mo := false
var doc_id = null
var noise_cd := 0.0
var zm_prev := Vector2.ZERO
var bao_dong := 0.0
var bao_coi := 0.0

# the gioi
var tuong: Array = []
var items: Array = []
var cont: Array = []
var cua: Array = []
var cua2 = null
var noisy: Array = []
var do_trong := {}
var in_safe: Array = []
var da_nhat := {}
var lights_vuc: Array = []
var moon: Dictionary
var torch: Dictionary
var flash: Dictionary
var cong_den: Dictionary
var den_bao: Dictionary
var den_ngu: Array = []
var safe_pt: Vector3
var gate_pt: Vector3
var mon: Quai = null
var mon_wake := 14.0
var xac = null
var blood: Array = []
var giot: Array = []
var vung: Array = []
var mau_cd := 0.0

# ------------------------------------------------------------------ bat dau
# ---- chai thuy tinh nem (chi ban Godot)
var chai_bay := []          # chai dang bay: {n, p, v}
var chai_manh := []         # manh vo da nam tren san (NutP)
var chai_tay: NutP = null   # chai cam tren tay
var chai_cd := 0.0          # vua nem xong: tay trong mot chut


func bat_dau() -> void:
	inv["chai"] = 0
	slots.append({"id": "chai", "label": "Chai thủy tinh", "have": false, "so": 0})
	# cong o san: chi noi gon mot cau (Khoi bo doan noi dua dai)
	H["CONG_THOAI"] = [["Cổng", "Ta cần trái tim của hắn."]]
	vuc = Khu.new()
	add_child(vuc)
	vuc.nap("vuc", sh)
	load_chasm()
	if OS.get_environment("SN18_NAP") != "":
		Luu.snap = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SN18_NAP")))
	var sn = Luu.snap
	if sn is Dictionary and sn.get("stage", "") == "house" and sn.has("pos"):
		restore(sn)
	elif Luu.da_chet:
		# chet roi lam lai: khong nam, khong ngo tay nua, dung day di luon
		phase = "JUMP"
		t = 0.0
		stand_k = 1.0
		yaw = 0.0
		pitch = -0.1
		eyelid = 0.0
		fade = 0.0
		locked = false


func thu_tu_dong() -> void:
	if OS.get_environment("SN18_THU") != "":
		_thu()
	if OS.get_environment("SN18_MANG_NHA") != "":
		_thu_mang_nha()
	if OS.get_environment("SN18_CHET") != "":
		_thu_chet()
	if OS.get_environment("SN18_HOI") != "":
		_thu_hoi()
	if OS.get_environment("SN18_CHAI") != "":
		_thu_chai()
	if OS.get_environment("SN18_DO_NEM") != "":
		_do_nem()
	if OS.get_environment("SN18_QUAY_CHAI") != "":
		_quay_chai()


# SN18_MANG_NHA=x,z,yaw[,di] : (thu 2 nguoi) vao thang nha, dung o (x, z), di toi/lui neu di=1
var _mn_t := 0.0
var _thu_khong_san := false     # (thu) quai bo qua chu phong, chi san ban
func _thu_mang_nha() -> void:
	var p := OS.get_environment("SN18_MANG_NHA").split(",")
	if _mn_t == 0.0:
		load_house()
		phase = "HOUSE"
		t = 2.0
		locked = false
		fade = 0.0
		inv["torch"] = true
		torch_batt = 150.0
		torch_on = true
		equip("den")
		mon_wake = 999.0
		pos = Vector3(float(p[0]), 0, float(p[1]))
		yaw = float(p[2])
		_thu_khong_san = p.size() > 4 and p[4] == "q2"
		if p.size() > 4 and p[4].begins_with("q"):
			mon.state = "hunt"
			mon.pos = Vector3(-14.0, 0, 0.3)
			mon.alert = 9.0
		if p.size() > 5 and p[5] == "b":
			inv["gun"] = true
			inv["ammo"] = 99
			equip("sung")
	var cu_t := _mn_t
	_mn_t += get_process_delta_time()
	# (thu) tu ban vao quai khi no lai gan
	if p.size() > 5 and p[5] == "b" and mon != null and mon.state != "dead" and dead_t <= 0:
		var dx := mon.pos.x - pos.x
		var dz := mon.pos.z - pos.z
		if Vector2(dx, dz).length() < 14.0:
			yaw = atan2(-dx, -dz)
			if int(cu_t / .3) != int(_mn_t / .3):
				shoot()
	if mon != null and mon.state == "dead" and not fired.has("thu_xac"):
		fired["thu_xac"] = true
		print("[mang] quai chet, xac=", xac != null, " chu=", Mang.chu)
	if p.size() > 3 and p[3] == "h" and cu_t < 3.0 and _mn_t >= 3.0:
		print("[mang] thu het cua")
		het_cua("graveyard", {})
	if p.size() > 3 and p[3] == "1":
		go["move"] = Vector2(0, 1 if fmod(_mn_t, 4.0) < 2.0 else -1)


# ------------------------------------------------------------------ khu vuc
func _doi_khu(k: Khu) -> void:
	for x in [vuc, nha]:
		if x != null:
			x.visible = x == k
	khu = k
	N = k.N


func load_chasm() -> void:
	_doi_khu(vuc)
	area = "chasm"
	var D := vuc.D
	platforms = D["platforms"]
	blockers = []
	tuong = []
	items = []
	cont = []
	cua = []
	cua2 = null
	noisy = []
	pos = v3(D["spawn"])
	respawn_pt = Vector3(0.0, 0.05, 10.5)
	vel_y = 0.0
	lights_vuc = []
	for l in D["lights"]:
		lights_vuc.append(den_tu(l))
	var fc: Array = D["fog"][1]
	env.background_color = Color(fc[0] / 255.0, fc[1] / 255.0, fc[2] / 255.0) * 0.55


func load_house() -> void:
	if nha == null:
		nha = Khu.new()
		add_child(nha)
		nha.nap("nha", sh)
	_doi_khu(nha)
	area = "house"
	var D := nha.D
	platforms = D["platforms"]
	blockers = D["blockers"].duplicate(true)
	items = D["items"].duplicate(true)
	for it in items:
		it["pos"] = v3(it["pos"])
	tao_chai()
	noisy = D["noisy"].duplicate(true)
	cont = D["containers"].duplicate(true)
	in_safe = D["in_safe"].duplicate(true)
	for it in in_safe:
		it["pos"] = v3(it["pos"])
	do_trong = {}
	for it in D["trong_tu"]:
		var x: Dictionary = it.duplicate(true)
		x["pos"] = v3(x["pos"])
		do_trong[x["id"]] = x
	cua = D["cua"].duplicate(true)
	cua2 = null
	for c in cua:
		if c["id"] == D["cua2_id"]:
			cua2 = c
	loc_tuong()
	den_ngu = []
	for l in D["den_ngu"]:
		den_ngu.append(den_tu(l))
	safe_pt = v3(D["safe_pt"])
	gate_pt = v3(D["gate_pt"])
	moon = den_tu(D["moon"])
	torch = den_tu(D["torch"])
	flash = den_tu(D["flash"])
	cong_den = den_tu(D["cong_den"])
	den_bao = den_tu(D["den_bao"])
	den_bao["it"] = 0.0
	bao_dong = 0.0
	bao_coi = 0.0
	canh_bao_t = 0.0
	pos = v3(D["spawn"])
	respawn_pt = pos
	vel_y = 0.0
	yaw = PI / 2
	pitch = -0.08
	# mau
	blood = []
	for i in 20:
		blood.append({"bit": N["mau%d" % i], "splat": N["vung%d" % i], "live": false,
				"p": Vector3.ZERO, "v": Vector3.ZERO, "san": 0.0})
	giot = []
	vung = []
	mau_cd = 0.0
	mon = Quai.new(H, N, D["mon"]["tents"], Vector2(-16.0, -3.6))
	var HS: Dictionary = H["HOUSE"]
	mon.navs[1] = Quai.Luoi.new([HS["x0"], HS["x1"] + 2.5, HS["z0"], HS["z1"]], D["nav_blk2"])
	lam_nav()
	mon_wake = 14.0
	if Mang.on:                       # 2 nguoi: thang mu nhanh hon, chiu duoc nhieu dan hon
		mon.nhanh = H.get("MANG_NHANH", 1.3)
		mon.hp = 9
	xac = null
	cui = 0.0
	khoa_xac = false
	rung_cam = 0.0
	var fc: Array = D["fog"][1]
	env.background_color = Color(fc[0] / 255.0, fc[1] / 255.0, fc[2] / 255.0) * 0.55


# ------------------------------------------------------------------ chai thuy tinh nem
func tao_chai() -> void:
	if not nha.N.has("it_chai0"):
		var vat: Material = nha.vats[0]
		var mc := ChaiNem.mesh_chai(vat)
		var mm := ChaiNem.mesh_manh(vat)
		for ten in ["it_chai0", "it_chai1", "it_chai2", "it_chai3", "chai_tay", "chai_manh"]:
			var mi := MeshInstance3D.new()
			mi.mesh = mm if ten == "chai_manh" else mc
			mi.name = ten
			nha.add_child(mi)
			var p := NutP.new()
			p.mi = mi
			p.khu = nha
			p.ten = ten
			p.bc = Vector3(0, .15, 0)
			p.br = .2
			p.gone = ten == "chai_manh" or ten == "chai_tay"
			nha.N[ten] = p
			p.ap()
	chai_tay = N["chai_tay"]
	for i in ChaiNem.CHO.size():
		var c: Array = ChaiNem.CHO[i]
		var nd: NutP = N["it_chai%d" % i]
		nd.pos = Vector3(c[0], c[1], c[2])
		nd.yaw = c[3]
		nd.Rm = null
		nd.gone = false
		items.append({"id": "chai%d" % i, "kind": "chai", "pos": nd.pos, "label": "chai thủy tinh"})
	for m in chai_manh:
		nha.bo_ban(m)
	chai_manh = []
	for b in chai_bay:
		nha.bo_ban(b["n"])
	chai_bay = []


func cap_chai() -> void:
	for st in slots:
		if st["id"] == "chai":
			st["so"] = int(inv.get("chai", 0))
	co_do("chai", int(inv.get("chai", 0)) > 0)


func chai_hand():
	if int(inv.get("chai", 0)) <= 0:
		return null
	for h in ["R", "L"]:
		if holding(h) == "chai":
			return h
	return null


func nhan_nut_ban() -> String:
	var ch = chai_hand()
	if ch == "R" or (ch != null and gun_hand() == null):
		return "Ném"
	return "Bắn"


func nem_chai() -> void:
	if chai_cd > 0 or zoom != null:
		return
	var R := Rcam()
	var e := eye_pos()
	var n := nha.nhan_ban("it_chai0")
	var hc = chai_hand()
	var sc := 1.0 if hc == "R" else -1.0
	var p0 := e + R * Vector3(sc * .18, -.12, -.35)
	var huong := (R * Vector3(0, 0, -1)).normalized()
	var v := huong * ChaiNem.TOC + Vector3(0, 2.4, 0)
	chai_bay.append({"n": n, "p": p0, "v": v, "xoay": 0.0})
	inv["chai"] -= 1
	cap_chai()
	chai_cd = .45
	ev("blow", .35)


func _chai_dam(x: float, z: float, y: float) -> Array:
	# tra ve khoi chan ma chai dam vao (rong neu khong dam)
	for b in blockers:
		if x > b[0] - .04 and x < b[1] + .04 and z > b[2] - .04 and z < b[3] + .04 and y > b[4] and y < b[5]:
			return b
	return []


func chai_tick(dt: float) -> void:
	for b in chai_bay.duplicate():
		var p: Vector3 = b["p"]
		var v: Vector3 = b["v"]
		var vo := false
		var cham := p
		var buoc := 3
		for _k in buoc:
			var h := dt / buoc
			v.y -= ChaiNem.G * h
			var q := p + v * h
			var san = ground_at(q.x, q.z, p.y + .05, .05)
			var tr = tran_at(q.x, q.z, p.y)
			var kb := _chai_dam(q.x, q.z, q.y)
			if not kb.is_empty() or (tr != null and q.y > tr - .05):
				vo = true
				if not kb.is_empty() and p.y >= kb[5] - .03:
					cham = Vector3(q.x, kb[5], q.z)  # roi trung mat ban / ke: vo tren do
					b["tren"] = kb[5]
				else:
					var lui := Vector3(v.x, 0, v.z).normalized() * .18
					cham = p - lui                   # dap tuong / tran: vo tai cho, manh roi xuong san (lui ra khoi tuong)
				break
			if san != null and q.y <= san:
				vo = true
				cham = Vector3(q.x, san, q.z)
				break
			if q.y < -3.0:
				vo = true
				cham = q
				break
			p = q
		b["p"] = p
		b["v"] = v
		b["xoay"] += dt * 11.0
		var n: NutP = b["n"]
		n.Rm = Basis(Vector3.UP, b["xoay"] * .3) * Basis(Vector3.RIGHT, b["xoay"])
		n.pos = p
		n.ap()
		if vo:
			chai_bay.erase(b)
			nha.bo_ban(n)
			vo_chai(cham, b.get("tren"))


func vo_chai(at: Vector3, tren = null) -> void:
	var san = ground_at(at.x, at.z, at.y + .05, .05)
	var y: float = san if san != null else at.y
	if tren != null:
		y = tren
	var d := Vector2(at.x - pos.x, at.z - pos.z).length()
	ev("glass", clampf(1.15 - d / 22.0, .25, 1.0))
	if mon != null and dead_t <= 0:            # quai da lao vao nguoi thi chai vo cung vo ich
		var tang := 1 if y > H["FLOOR2_Y"] - .5 else 0
		nghe(Vector2(at.x, at.z), ChaiNem.TIENG, tang)
	if y > -2.0:
		var m := nha.nhan_ban("chai_manh")
		m.pos = Vector3(at.x, y, at.z)
		m.yaw = randf() * TAU
		m.ap()
		chai_manh.append(m)
		if chai_manh.size() > 6:
			nha.bo_ban(chai_manh.pop_front())


# ------------------------------------------------------------------ luu / nap giua cua (giong ban Python)
static func _ds3(v: Vector3) -> Array:
	return [v.x, v.y, v.z]


func snapshot():
	if area != "house":
		return {"stage": "chasm"}
	var cu_ds := []
	for c in cua:
		cu_ds.append([c["open"], c["khoa"]])
	var ct_ds := []
	for c in cont:
		ct_ds.append(c["open"])
	var gl := []
	for g in noisy:
		gl.append(g.get("done", false))
	var xs = null
	if xac != null:
		var vet := []
		for v in mon.vet:
			vet.append(_ds3(v))
		xs = {"p": _ds3(xac["p"]), "yaw": xac["yaw"], "nen": xac["nen"],
				"lat": 1.0 if xac["lat"] > 0 else 0.0, "xong": xac["xong"], "vet": vet}
	return {"stage": "house", "pos": _ds3(pos), "yaw": yaw, "pitch": pitch,
			"inv": inv.duplicate(), "hand": hand.duplicate(),
			"have": slots.map(func(sl): return sl["have"]),
			"taken": da_nhat.keys(), "safe_open": safe_open, "gate_open": gate_open,
			"cua": cu_ds, "cont": ct_ds, "glass": gl, "torch_on": torch_on, "torch_batt": torch_batt,
			"mon_hp": mon.hp if mon != null else 6,
			"mon_dead": mon != null and mon.state == "dead", "xac": xs}


func restore(sn: Dictionary) -> void:
	load_house()
	phase = "HOUSE"
	t = 2.0
	fade = 0.0
	locked = false
	cong_i = H["CONG_THOAI"].size()
	pos = v3(sn["pos"])
	respawn_pt = pos
	yaw = sn["yaw"]
	pitch = sn["pitch"]
	for k in sn.get("inv", {}):
		inv[k] = sn["inv"][k]
	for k in sn.get("hand", {}):
		hand[k] = int(sn["hand"][k])
	var hv: Array = sn.get("have", [])
	for i in mini(slots.size(), hv.size()):
		slots[i]["have"] = hv[i]
	da_nhat = {}
	for iid in sn.get("taken", []):
		da_nhat[iid] = true
	var ds_cua: Array = sn.get("cua", [])
	for i in mini(cua.size(), ds_cua.size()):
		var cu: Dictionary = cua[i]
		cu["khoa"] = ds_cua[i][1]
		if ds_cua[i][0]:
			cu["open"] = true
			cu["k"] = .999                   # house_tick dat not goc cua mo
			var j := blockers.find(cu["blk"])
			if j >= 0:
				blockers.remove_at(j)
	for it in items.duplicate():
		if da_nhat.has(it["id"]):
			items.erase(it)
			if N.has("it_" + it["id"]):
				N["it_" + it["id"]].gone = true
	if inv.get("torch", false):
		da_nhat["den_nem"] = true
	if not (da_nhat.has("den_nem") and da_nhat.has("giay_nem")):
		bat_dau_nem()
		events.clear()
		nem_tick(99.0)                         # coi nhu da roi xuong tu lau
	for nm in ["it_den_nem", "it_giay_nem"]:
		if da_nhat.has(nm.substr(3)):
			N[nm].gone = true
	if cua2 != null and not cua2["khoa"]:
		N["o_khoa_so"].gone = true
		lam_nav()
	safe_open = sn.get("safe_open", false)
	if safe_open:
		safe_t = .999
		for it in in_safe:
			if not da_nhat.has(it["id"]):
				N["it_" + it["id"]].gone = false
				items.append(it)
	gate_open = sn.get("gate_open", false)
	mat_k = 0.0
	cong_mat_tick()
	if gate_open:
		N["gate_gl"].dat_em(2.2)
		mo_loi_cong()
	var ds_ct: Array = sn.get("cont", [])
	for i in mini(cont.size(), ds_ct.size()):
		if not ds_ct[i]:
			continue
		var ct: Dictionary = cont[i]
		ct["open"] = true
		ct["k"] = .999
		if ct.get("content") != null:
			N[ct["content"]].gone = false
		for iid in ct.get("chua", []):
			if do_trong.has(iid):
				var it = do_trong[iid]
				do_trong.erase(iid)
				if not da_nhat.has(iid):
					N["it_" + iid].gone = false
					items.append(it)
	var gl: Array = sn.get("glass", [])
	for i in mini(noisy.size(), gl.size()):
		if gl[i]:
			noisy[i]["done"] = true
			if N.has(noisy[i].get("node", "")):
				N[noisy[i]["node"]].gone = true
	loc_tuong()
	torch_on = sn.get("torch_on", false)
	torch_batt = float(sn.get("torch_batt", torch_batt))
	if mon != null:
		mon.hp = int(sn.get("mon_hp", 6))
		if sn.get("mon_dead", false):
			mon.state = "dead"
			var xs = sn.get("xac")
			if xs is Dictionary:
				mon.vet = []
				for v in xs.get("vet", []):
					mon.vet.append(v3(v))
				xac = {"p": v3(xs["p"]), "yaw": xs["yaw"], "nga": 9.0, "lat": xs["lat"], "dung": 2.0,
						"vung": 1.0 if xs["xong"] else 0.0, "p0": {}, "b0": 0.0, "h0": 0.0, "lat_on": false,
						"moi": -1.0, "xong": xs["xong"], "keu": true, "nen": xs.get("nen", 0.0)}
				N["lo_tim"].gone = not xs["xong"]
				xac_pose()
			else:
				mon.hide()
	mon_wake = 6.0
	cap_chai()


func lam_nav() -> void:
	var blk: Array = nha.D["nav_blk"].duplicate()
	var khoa: bool = cua2 != null and cua2["khoa"]
	if khoa:
		blk.append(cua2["blk"])
	var Y: Dictionary = H["YARD_R"]
	mon.navs[0] = Quai.Luoi.new([Y["x0"], Y["x1"], Y["z0"], Y["z1"]], blk)
	mon.cau_mo = not khoa
	mon.path = null


# ------------------------------------------------------------------ tien ich
func tang_minh() -> int:
	return 1 if pos.y > 1.6 else 0


# ------------------------------------------------------------------ vat ly
func ground_at(x: float, z: float, y = null, r: float = -1.0):
	if r < 0:
		r = H["FOOT_R"]
	var best = null
	var rr := r * r
	for pl in platforms:
		var x0: float = pl[0]
		var x1: float = pl[1]
		var z0: float = pl[2]
		var z1: float = pl[3]
		var top: float = pl[4]
		var cx := clampf(x, x0, x1)
		var cz := clampf(z, z0, z1)
		var dx := x - cx
		var dz := z - cz
		if dx * dx + dz * dz > rr:
			continue
		if pl.size() > 5 and pl[5] != null:
			var dd: Array = pl[5]
			var a0 := x0 if int(dd[0]) == 0 else z0
			var a1 := x1 if int(dd[0]) == 0 else z1
			var c := cx if int(dd[0]) == 0 else cz
			var k := clampf((c - a0) / maxf(1e-6, a1 - a0), 0.0, 1.0)
			top = dd[1] + (dd[2] - dd[1]) * k
		if y != null and top > y:
			continue
		if best == null or top > best:
			best = top
	return best


func tran_at(x: float, z: float, y: float):
	var hs: Dictionary = H["HOUSE"]
	if not (hs["x0"] <= x and x <= hs["x1"] and hs["z0"] <= z and z <= hs["z1"]):
		return null
	var tran: float = H["ROOF_Y"]
	for pl in platforms:
		if pl.size() > 5 and pl[5] != null:
			continue
		if pl[0] <= x and x <= pl[1] and pl[2] <= z and z <= pl[3] and pl[4] > y + .5:
			tran = minf(tran, pl[4] - (H["FLOOR2_Y"] - H["WALL_H"]))
	return tran


func blocked(x: float, z: float, y: float) -> bool:
	var top := y + (1.15 if crouch else 1.70)
	var br: float = H["BODY_R"]
	for b in blockers:
		if x + br > b[0] and x - br < b[1] and z + br > b[2] and z - br < b[3] \
				and top > b[4] and y < b[5] - 0.02:
			return true
	return false


func noise(loud: float, pt = null) -> void:
	if crouch:
		loud *= 0.35
	if pt == null:
		nghe(Vector2(pos.x, pos.z), loud, tang_minh())
	else:
		nghe(pt, loud, 0)


# quai nghe tieng: o may khach thi gui sang chu phong (quai that chay o may chu)
func nghe(pt: Vector2, loud: float, tang_: int) -> void:
	if Mang.on and not Mang.chu:
		Mang.gui("nghe", {"x": pt.x, "z": pt.y, "l": loud, "t": tang_})
		return
	if mon != null:
		mon.hear(pt, loud, tang_)


func eye_pos() -> Vector3:
	var h: float = (H["EYE_CROUCH"] if crouch else H["EYE_STAND"]) - .95 * cui
	if phase == "NAM" or phase == "WAKE":
		h = 0.22 + (H["EYE_STAND"] - 0.22) * stand_k
	var e := pos
	e.y += h
	if not locked and on_ground:
		e.y += sin(step_t * 9.0) * .022 * bob
	return e


func forward() -> Vector3:
	var cp := cos(pitch)
	return Vector3(-sin(yaw) * cp, sin(pitch), -cos(yaw) * cp)


func Rcam() -> Basis:
	return Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)


func move(dt: float) -> void:
	crouch = bool(inp.get("crouch", false))
	var mv: Vector2 = inp.get("move", Vector2.ZERO)
	var mx := mv.x
	var mz := mv.y
	var run: bool = inp.get("sprint", false) and not crouch and mz > 0
	var spd: float = H["SPD_CROUCH"] if crouch else (H["SPD_RUN"] if run else H["SPD_WALK"])
	var moving := mx != 0 or mz != 0
	if moving:
		var n := sqrt(mx * mx + mz * mz)
		if n > 1.0:
			mx /= n
			mz /= n
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		var rx := cos(yaw)
		var rz := -sin(yaw)
		var vx := (fx * mz + rx * mx) * spd * dt
		var vz := (fz * mz + rz * mx) * spd * dt
		if not blocked(pos.x + vx, pos.z, pos.y):
			pos.x += vx
		if not blocked(pos.x, pos.z + vz, pos.y):
			pos.z += vz
		bob = minf(1.0, bob + dt * 5)
		step_t += dt * (1.9 if run else (1.0 if not crouch else .55))
	else:
		bob *= .90
	if inp.get("jump", false):
		jump_buf = H["JUMP_BUF"]
	jump_buf = maxf(0.0, jump_buf - dt)
	coyote = maxf(0.0, coyote - dt)
	if jump_buf > 0 and coyote > 0:
		vel_y = H["JUMP_V"]
		on_ground = false
		coyote = 0.0
		jump_buf = 0.0
		noise(9.0)
	vel_y -= H["GRAV"] * dt
	pos.y += vel_y * dt
	if area == "house" and vel_y > 0:
		var tr = tran_at(pos.x, pos.z, pos.y)
		var cao := (1.15 if crouch else 1.70) + .10
		if tr != null and pos.y + cao > tr:
			pos.y = tr - cao
			vel_y = 0.0
	var yf = pos.y + 0.45 if area == "house" else null
	var g = ground_at(pos.x, pos.z, yf)
	if g != null and pos.y <= g + .001 and vel_y <= 0:
		if not on_ground and vel_y < -4.0:
			ev("land")
			noise(9.0)
		pos.y = g
		vel_y = 0.0
		on_ground = true
		coyote = H["COYOTE"]
	else:
		on_ground = false
	if moving and on_ground and noise_cd <= 0:
		if crouch:
			pass
		elif run:
			noise_cd = .30
			noise(12.0)
		else:
			noise_cd = .55
			noise(6.0)
	if moving and on_ground:
		for g2 in noisy:
			if g2["done"]:
				continue
			if pow(pos.x - g2["x"], 2) + pow(pos.z - g2["z"], 2) < pow(g2["r"], 2):
				g2["done"] = true
				if N.has(g2["node"]):
					N[g2["node"]].gone = true
				ev("glass")
				noise(16.0)
				toast("Mảnh kính vỡ dưới chân. Nó nghe thấy rồi.")
				break
	if pos.y < H["DEATH_Y"]:
		die("Mày rơi xuống vực.")


# ------------------------------------------------------------------ chet
func die(reason: String, hu: bool = false) -> void:
	if dead_t > 0:
		return
	red = 1.0
	if hu:
		scare_t = 1e-6
		_hu_u = null
		dead_t = H["HU_LAO"] + 3.6
		locked = true
		ev("scream")
		say(reason, 3.0)
	else:
		dead_t = 2.1
		ev("die")
		say(reason, 2.4)


var _hu_u = null
var _hu_xa := 0.0
var _hu_d0 := 0.0


func scare_tick(dt: float) -> void:
	scare_t += dt
	var s := scare_t
	locked = true
	if mon == null:
		return
	var e := eye_pos()
	var m := mon
	var HL: float = H["HU_LUI"]
	var HD: float = H["HU_DUNG"]
	var HLAO: float = H["HU_LAO"]
	if _hu_u == null:
		var ux := m.pos.x - e.x
		var uz := m.pos.z - e.z
		var d := Vector2(ux, uz).length()
		if d < .05:
			var f0 := forward()
			ux = f0.x
			uz = f0.z
			d = 1.0
		var r := hu_cho_dung(ux / d, uz / d)
		_hu_u = r[0]
		_hu_xa = r[1]
		_hu_d0 = minf(d, .85)
	var u: Vector2 = _hu_u
	var HU_GAN := minf(1.5, _hu_xa - .3)
	if s < HLAO:
		var dist: float
		if s < HL:
			var k := s / HL
			k = 1 - pow(1 - k, 3)
			dist = _hu_d0 + (_hu_xa - _hu_d0) * k
			m.moving = false
		elif s < HD:
			dist = _hu_xa
			m.moving = false
		else:
			var k := (s - HD) / (HLAO - HD)
			dist = _hu_xa + (HU_GAN - _hu_xa) * k
			m.moving = true
			m.walk += dt * 5.0
		m.step_t += dt
		var mx := e.x + u.x * dist
		var mz := e.z + u.y * dist
		var gy = ground_at(mx, mz, pos.y + .9)
		if gy == null:
			gy = pos.y
		m.pos = Vector3(mx, gy, mz)
		var want := atan2(-u.x, -u.y)
		yaw += wrapf(want - yaw, -PI, PI) * minf(1.0, dt * (14 if s < HL else 6))
		var hy: float = m.pos.y + H["MON_NECK"] + .05
		var want_p := atan2(hy - e.y, dist)
		pitch += (want_p - pitch) * minf(1.0, dt * 8)
		m.yaw = want + PI
		m.state = "hunt"
		m.flinch = 0.0
		for nd in [m.b, m.h] + m.limbs.values():
			nd.gone = false
			nd.visible = true
		for tt in m.tents:
			tt[0].gone = false
			tt[0].visible = true
		m.sync()
		red = 0.0
		return
	s -= HLAO
	var want2 := atan2(-u.x, -u.y)
	yaw += wrapf(want2 - yaw, -PI, PI) * minf(1.0, dt * 30)
	pitch += (-0.16 - pitch) * minf(1.0, dt * 24)
	var k2 := minf(1.0, s / 0.22)
	k2 = k2 * k2 * (3 - 2 * k2)
	var f := forward()
	var run := sin(s * 44) * .022 * (1 - minf(1.0, s / 1.4))
	var hp := e + f * (1.35 - 0.71 * k2)
	hp.y = e.y - 0.28 + run
	hp.x += run * .7
	m.h.Rm = null
	m.h.pos = hp
	m.h.yaw = yaw + PI
	m.h.pitch = .30
	m.h.gone = false
	m.h.visible = true
	var bp := e + f * (1.5 - 0.15 * k2)
	bp.y = pos.y
	m.b.Rm = null
	m.b.pos = bp
	m.b.yaw = yaw + PI
	for nd in m.limbs.values():
		nd.gone = true
	for tt in m.tents:
		tt[0].gone = true
	red = 0.30 if (int(s * 19) % 2 == 0) else 0.06


func hu_cho_dung(ux: float, uz: float) -> Array:
	var XMAX: float = H["HU_XA_MAX"]
	var tot := [xa_(ux, uz, XMAX), ux, uz]
	if tot[0] < XMAX - .4:
		var a0 := atan2(uz, ux)
		for i in range(1, 12):
			for sg in [1, -1]:
				var a: float = a0 + sg * i * PI / 12
				var vx := cos(a)
				var vz := sin(a)
				var dd := xa_(vx, vz, XMAX) - i * .04
				if dd > tot[0] + .05:
					tot = [dd, vx, vz]
	return [Vector2(tot[1], tot[2]), maxf(1.2, minf(XMAX - .35, tot[0]))]


func xa_(vx: float, vz: float, XMAX: float) -> float:
	var d := 0.0
	var gy := pos.y
	while d < XMAX:
		var x := pos.x + vx * (d + .1)
		var z := pos.z + vz * (d + .1)
		if blocked(x, z, gy):
			break
		var g = ground_at(x, z, gy + .45)
		if g == null or absf(g - gy) > .45:
			break
		gy = g
		d += .1
	return d - .35


# ------------------------------------------------------------------ cap nhat
func update(dt: float) -> void:
	dt = minf(dt, .06)
	t += dt
	total += dt
	events = []
	if sub != null and total > sub[2]:
		sub = null
	if note != "" and total > note_t:
		note = ""
	red = maxf(0.0, red - dt * (0.5 if dead_t > 0 else 1.6))
	noise_cd = maxf(0.0, noise_cd - dt)
	if dead_t > 0:
		dead_t -= dt
		if scare_t > 0 and scare_t < H["HU_LAO"] + 1.55:
			scare_tick(dt)
		if dead_t <= 0:
			xong = "chet"
			red = 0.5
		return
	if not locked and zoom == null and not khoa_xac:
		yaw -= inp["look"].x * H["MOUSE_SENS"]
		pitch = clampf(pitch - inp["look"].y * H["MOUSE_SENS"], -1.35, 1.35)
		move(dt)
	call("ph_" + phase.to_lower(), dt)
	if area == "house":
		house_tick(dt)
	else:
		chasm_tick(dt)


func chasm_tick(_dt: float) -> void:
	var p := 0.80 + 0.34 * sin(total * 1.55) + 0.10 * sin(total * 5.3 + 1.1)
	N["conggl"].dat_em(1.15 * p)
	lights_vuc[3]["it"] = 1.45 * p


# ------------------------------------------------------------------ cac man
func ph_nam(_dt: float) -> void:
	locked = true
	fade = maxf(0.0, 1.0 - t / 3.4)
	if not fired.has("n_land"):
		fired["n_land"] = true
		ev("land")
	if t < 2.9:
		stand_k = 0.0
		yaw = 1.18
		pitch = -0.30 + sin(t * 1.45) * .04
		eyelid = maxf(0.0, .66 * (1.0 - t / 3.6))
	else:
		var k := minf(1.0, (t - 2.9) / 2.2)
		k = k * k * (3 - 2 * k)
		stand_k = 0.42 * k
		yaw = 1.18 * (1 - k)
		pitch = -0.30 + 0.22 * k
		eyelid = 0.0
	if t > 4.0 and not fired.has("n1"):
		fired["n1"] = true
		ev("heart")
	if t > 5.4:
		red = .4
		goto_("WAKE")


func _em(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return u * u * (3 - 2 * u)


func ph_wake(dt: float) -> void:
	locked = true
	var k := minf(1.0, t / 2.6)
	k = k * k * (3 - 2 * k)
	stand_k = 0.42 + 0.58 * k
	yaw *= (1 - minf(1.0, dt * 1.2))
	if t > 3.0 and not fired.has("w0"):
		fired["w0"] = true
		say("Cái giấc mơ quái quỷ gì thế này?", 3.2)
	nhin_tay = _em((t - 3.9) / 1.0) * (1.0 - _em((t - 8.1) / .9))
	lat_tay = _em((t - 5.6) / .7) * (1.0 - _em((t - 7.0) / .6))
	pitch = -0.08 - 0.09 * k - .26 * nhin_tay
	if t > 9.3:
		nhin_tay = 0.0
		locked = false
		goto_("JUMP")


func dat_tay_tran(e: Vector3) -> void:
	if area != "chasm":
		return
	var k := nhin_tay if phase == "WAKE" else 0.0
	N["vm_tay_tran_L"].visible = false          # chi gio mot ban tay (tay phai), khong run
	for tag in ["R"]:
		var nd: NutP = N["vm_tay_tran_" + tag]
		var sd := -1.0 if tag == "L" else 1.0
		nd.visible = k > .01
		if not nd.visible:
			continue
		var R := Rcam()
		# giua man hinh, dung thang, lat quanh truc co tay (Khoi che lech + xau)
		var o := Vector3(sd * .035, -.62 + .47 * k, -.42)
		var lat := PI * lat_tay * sd
		var L := Basis(Vector3.RIGHT, -.45 + .30 * k) * Basis(Vector3.UP, lat - sd * .22)
		nd.Rm = (R * L) * Basis.from_scale(Vector3(.86, .86, .86))
		nd.pos = e + R * o


func ph_jump(_dt: float) -> void:
	objective = "Đi qua cầu, bước vào cánh cổng"
	prompt = ""
	if vao_cong_vuc():
		if not Luu.da_chet:
			ev("warp")
		goto_("PORTAL")


func vao_cong_vuc() -> bool:
	var G: Array = H["GATE_PT"]
	return absf(pos.x - G[0]) < H["GATE_W"] + .25 and pos.z < G[2] + .6 \
			and -2.0 < pos.y and pos.y < H["GATE_H"] + 1.0


func ph_portal(_dt: float) -> void:
	locked = true
	fade = minf(1.0, t / 1.4)
	if t > 1.5 and area == "chasm":
		load_house()
		pos = Vector3(gate_pt.x - 4.2, 0.0, gate_pt.z)
		respawn_pt = pos
		yaw = PI / 2
		pitch = -0.06
		vel_y = 0.0
		phase = "CONG"
		t = 0.0
		fade = 1.0


func ph_cong(dt: float) -> void:
	locked = true
	if Luu.da_chet:                 # da nghe cong noi roi: khong noi lai
		cong_i = H["CONG_THOAI"].size()
	fade = maxf(0.0, 1.0 - t / 2.2)
	if t > 1.3:
		var k := minf(1.0, (t - 1.3) / 1.9)
		k = k * k * (3 - 2 * k)
		yaw = PI / 2 - PI * k
		if nem_t < 0:
			pitch = -0.06
	cong_mat_tick()
	if t < 3.0:
		return
	var CT: Array = H["CONG_THOAI"]
	if cong_i < CT.size():
		mat_k = minf(1.0, mat_k + dt / 0.9)
		if mat_k < 1.0:
			return
		if sub == null:
			var who: String = CT[cong_i][0]
			if who != "":
				ev("warp" if cong_i == 0 else "whisper")
			say(CT[cong_i][1], 999.0, who)
			cong_t = total
		else:
			var cho := total - cong_t
			prompt = "▶   Bấm  E  để nói tiếp"
			if inp.get("interact", false) and cho > 0.40 and hud.go_dang_chay():
				hud.go_hien_het()
			elif (inp.get("interact", false) and cho > 0.40) or cho > 9.0:
				sub = null
				cong_i += 1
	else:
		prompt = ""
		if nem_t < 0:
			bat_dau_nem()
		var dn: Vector3 = N["it_den_nem"].pos
		var e := eye_pos()
		var dx := dn.x - e.x
		var dz := dn.z - e.z
		var muc_p := atan2(dn.y - e.y, maxf(.3, Vector2(dx, dz).length()))
		var muc_y := atan2(-dx, -dz)
		var w := minf(1.0, dt * 3.2)
		pitch += (muc_p - pitch) * w
		yaw += wrapf(muc_y - yaw, -PI, PI) * w
		mat_k = maxf(0.0, mat_k - dt / 1.1)
		if mat_k <= 0.0 and nem_t > H["NEM_DEN_T"] + 2.2:
			mat_k = 0.0
			cong_mat_tick()
			phase = "HOUSE"
			t = 2.0
			locked = false
			mon_wake = H["MON_WAKE"]
			if not Mang.on and OS.get_environment("SN18_NAP") == "":
				# diem luu: chet trong nha thi hoi sinh ngay o san, khong phai di lai tu vuc
				Luu.snap = snapshot()
				Luu.luu(Luu.snap)


func bat_dau_nem() -> void:
	nem_t = 0.0
	nem_reg = {}
	nem_keu = {}
	for nm in ["it_den_nem", "it_giay_nem"]:
		N[nm].gone = false
	if not da_nhat.has("den_nem"):
		den_dat = {"pos": Vector3.ZERO, "col": Vector3(255, 246, 216), "it": 1.15, "r": 7.0,
				"dir": Vector3(-1, 0, 0), "cos_in": cos(deg_to_rad(15)), "cos_out": cos(deg_to_rad(33))}
	if not Luu.da_chet:
		ev("warp")


func nem_tick(dt: float) -> void:
	if nem_t < 0:
		return
	nem_t += dt
	var tt := nem_t
	var CM: Array = H["CONG_MAT_P"]
	var o := Vector3(CM[0] - .15, CM[1] - .10, CM[2])
	for row in [["den_nem", H["DEN_NEM_TOI"], H["NEM_DEN_T"], .95, "Đèn pin", "torch"],
			["giay_nem", H["GIAY_NEM_TOI"], H["NEM_GIAY_T"], .70, "Mảnh giấy", "note"]]:
		var iid: String = row[0]
		if da_nhat.has(iid):
			continue
		var nd: NutP = N["it_" + iid]
		var toi: Array = row[1]
		var T: float = row[2]
		var cao: float = row[3]
		var kind: String = row[5]
		var dich := Vector3(toi[0], 0.0, toi[1])
		var huong := atan2(dich.x - o.x, dich.z - o.z)
		if tt < T:
			var u := tt / T
			var p := o + (dich - o) * u
			p.y = o.y * (1 - u) + .05 * u + cao * u * (1 - u) * 2
			nd.pos = p
			if kind == "torch":
				nd.yaw = huong + .4
				nd.pitch = PI / 2 + 4 * PI * u
			else:
				nd.yaw = huong + 7.0 * tt
				nd.pitch = .5 * sin(tt * 17.0) * (1 - u)
		else:
			var t2 := tt - T
			if kind == "torch":
				nd.yaw = huong + .4 + 13.0 * (1 - exp(-1.05 * t2))
				nd.pitch = PI / 2
				var tr := .40 * (1 - exp(-3.0 * t2))
				nd.pos = Vector3(dich.x + sin(huong) * tr, .05, dich.z + cos(huong) * tr)
			else:
				nd.yaw = huong + 7.0 * T
				nd.pitch = 0.0
				nd.pos = Vector3(dich.x, 0.0, dich.z)
			if not nem_keu.has(iid):
				nem_keu[iid] = true
				ev("switch" if kind == "torch" else "pickup")
			if not nem_reg.has(iid):
				nem_reg[iid] = true
				items.append({"id": iid, "kind": kind, "label": row[4], "slot": "giay", "pos": nd.pos})
			for it in items:
				if it["id"] == iid:
					it["pos"] = nd.pos
		if kind == "torch" and den_dat != null:
			var R := nd.R()
			den_dat["pos"] = nd.pos + R * Vector3(0.0, .34, 0.0)
			den_dat["dir"] = (R * Vector3.UP).normalized()
			den_dat["it"] = 1.15 * (1.0 + .04 * sin(total * 29))


func cong_mat_tick() -> void:
	for nm in ["cong_mat", "cong_nguoi", "cong_mi1", "cong_mi2"]:
		if N.has(nm):
			N[nm].gone = true
	cong_den["it"] = 1.6 * mat_k * (0.85 + 0.15 * sin(total * 7))
	N["gate_gl"].dat_em(1.15 + 1.2 * mat_k)


func ph_house(_dt: float) -> void:
	fade = maxf(0.0, 1.0 - t / 1.6)
	locked = t < 1.0
	if t > 4.0 and not locked:
		nhac_phim("ron_ren", "[Shift] đi rón rén — bước nhẹ, đỡ gây tiếng động")
	var GZ: Array = H["GATE_Z"]
	if gate_open and pos.x > gate_pt.x - .45 and GZ[0] - .2 <= pos.z and pos.z <= GZ[1] + .2:
		goto_("NEM")


func ph_nem(_dt: float) -> void:
	locked = true
	fade = minf(1.0, t / 1.8)
	if t > 0.2 and not fired.has("nem0"):
		fired["nem0"] = true
		ev("warp")
	if t > 2.4 and area == "house":
		load_chasm()
		pos = Vector3(0.0, 0.05, 10.5)
		respawn_pt = pos
		yaw = 0.0
		pitch = -0.05
		vel_y = 0.0
		on_ground = true
		mon = null
		goto_("DUONG")
		fade = 1.0


func ph_duong(_dt: float) -> void:
	fade = maxf(0.0, 1.0 - t / 2.0)
	locked = t < 1.2
	objective = "Đi tới cánh cổng"
	if vao_cong_vuc():
		ev("warp")
		goto_("SANG2")


func ph_sang2(_dt: float) -> void:
	locked = true
	fade = minf(1.0, t / 1.6)
	if t > 2.2 and xong == "":
		var mang := inv.duplicate()
		mang["torch_batt"] = torch_batt
		het_cua("graveyard", mang)


# ------------------------------------------------------------------ can nha
func house_tick(dt: float) -> void:
	nem_tick(dt)
	chai_tick(dt)
	bao_dong_tick(dt)
	if not khoa_xac:
		var muc := .40 if (zoom != null and zoom["kind"] == "ket") else 0.0
		cui += clampf(muc - cui, -dt / .35, dt / .5)
	if zoom != null:
		zoom_tick(dt)
		inp = {"look": Vector2.ZERO, "move": Vector2.ZERO}
		prompt = ""
		note = ""
	if not gate_open:
		var p := 0.80 + 0.34 * sin(total * 1.55) + 0.10 * sin(total * 5.3 + 1.1)
		N["gate_gl"].dat_em(1.15 * p)
	var gi = giay_hand()
	var gid = holding(gi) if gi != null else null
	if gid != doc_id:
		doc_mo = false
		doc_k = 0.0
		doc_id = gid
	doc_k += clampf((1.0 if doc_mo else 0.0) - doc_k, -dt / .28, dt / .28)
	if phase == "CONG":
		mon_wake = H["MON_WAKE"]
		return
	# den pin
	if torch_hand() != null:
		if inp.get("torch", false):
			if torch_batt > 0:
				torch_on = not torch_on
				ev("switch")
			else:
				toast("Đèn hết pin. Nhấn R để thay.")
		if inp.get("battery", false) and not nap_uu_tien():
			if inv["batt"] > 0 and torch_batt < 30:
				inv["batt"] -= 1
				torch_batt = 210.0
				toast("Đã thay pin mới.")
				ev("switch")
			elif inv["batt"] <= 0:
				toast("Không còn viên pin nào.")
		if torch_on:
			torch_batt -= dt
			if 0 < torch_batt and torch_batt < 25 and inv["batt"] > 0:
				nhac_phim("pin_yeu", "Đèn sắp hết pin — bấm [G] để thay")
			if torch_batt <= 0:
				torch_batt = 0.0
				torch_on = false
				toast("Đèn pin tắt ngóm.")
	var sc: int = inp.get("scroll", 0)
	if sc != 0:
		cycle_hand("R", -1 if sc > 0 else 1)
	if inp.get("hand_l", false):
		cycle_hand("L", 1)
	if inp.get("swap", false):
		swap_hands()
	var sl: int = inp.get("slot", 0)
	if sl > 0:
		var k := sl - 1
		if k < slots.size() and (slots[k]["have"] or k == 0):
			if k == 0 or hand["L"] != k:
				hand["R"] = k
	# sung
	recoil = maxf(0.0, recoil - dt * 7.0)
	muzzle = maxf(0.0, muzzle - dt)
	var gh = gun_hand()
	var NT: Array = H["NAP_TIENG"]
	if nap > 0:
		nap = maxf(0.0, nap - dt)
		while nap_i < NT.size() and 1.0 - nap / H["NAP_LAU"] >= NT[nap_i][0]:
			ev(NT[nap_i][1], .85)
			nap_i += 1
		if nap <= 0:
			nap_xong()
	elif inp.get("reload", false) and gh != null and dead_t <= 0:
		nap_dan()
	gi = giay_hand()
	var ch = chai_hand()
	chai_cd = maxf(0.0, chai_cd - dt)
	if inp.get("shoot", false) and ch != null and (ch == "R" or (gh == null and gi == null)) and dead_t <= 0:
		nem_chai()
	elif inp.get("shoot", false) and gi != null and (gi == "R" or gh == null):
		doc_mo = not doc_mo
	elif inp.get("shoot", false) and gh != null and dead_t <= 0:
		shoot()
	# cua, tu
	for cu in cua:
		if cu["k"] < 1.0:
			cu["k"] = minf(1.0, cu["k"] + dt / 0.55)
			var kk: float = cu["k"] * cu["k"] * (3 - 2 * cu["k"])
			N[cu["node"]].yaw = cu["yaw"] * (kk if cu["open"] else 1 - kk)
	for ct in cont:
		if ct["open"] and ct["k"] < 1.0:
			ct["k"] = minf(1.0, ct["k"] + dt / 0.85)
			var kk: float = ct["k"] * ct["k"] * (3 - 2 * ct["k"])
			var nd: NutP = N[ct["door"]]
			if ct.get("truot") != null:
				nd.pos.x = ct["x"] + ct["truot"][0] * kk
				nd.pos.z = ct["z"] + ct["truot"][1] * kk
			elif absf(ct["yaw"]) > 0.01:
				nd.yaw = ct.get("yaw0", 0.0) + ct["yaw"] * kk
			else:
				nd.pitch = 1.30 * kk
	if safe_open and safe_t < 1.0:
		safe_t = minf(1.0, safe_t + dt / 1.15)
		var k2 := safe_t * safe_t * (3 - 2 * safe_t)
		N[nha.D["safe_door"]].yaw = nha.D["safe_yaw"] - 1.50 * k2
	update_blood(dt)
	vet_tick()
	if xac != null:
		xac_tick(dt)
	# quai
	if mon != null:
		if Mang.on and not Mang.chu:
			mon_khach(dt)
		else:
			mon_wake -= dt
			if mon_wake <= 0 and mon.state == "sleep":
				mon.state = "wander"
				ev("growl", 0.9)
			mon_ai(dt, true)
		if not fired.has("gan_quai") and mon.state != "dead":
			if Vector2(mon.pos.x - pos.x, mon.pos.z - pos.z).length() < H["GAN_QUAI_LAN_DAU"]:
				fired["gan_quai"] = true
				say("Cảm giác như có bước chân và tiếng thở của ai đó.", 4.0)
		if mon.state != "sleep" and mon.state != "dead":
			var mf := Vector2(-sin(mon.yaw), -cos(mon.yaw))
			for cu in cua:
				if cu["open"] or cu["khoa"] or absf(cu["y"] - mon.pos.y) > 1.5:
					continue
				var dx: float = cu["x"] - mon.pos.x
				var dz: float = cu["z"] - mon.pos.z
				var d := sqrt(dx * dx + dz * dz)
				if d > 0.95 or d < 1e-4:
					continue
				if (dx * mf.x + dz * mf.y) / d > 0.55:
					mo_cua(cu, true)
			var d2 := Vector2(pos.x - mon.pos.x, pos.z - mon.pos.z).length()
			if absf(pos.y - mon.pos.y) > 1.2:
				d2 = 99.0
			if d2 < 0.85 and not _thu_khong_san:
				die("Nó tóm được mày.", true)
				if Mang.on and not Mang.chu:
					Mang.gui("bi_tom")
			near_mon = d2
		else:
			near_mon = 99.0
	if zoom == null:
		interact()
	set_objective()


func nap_uu_tien() -> bool:
	return inp.get("reload", false) and inv["gun"] and gun_hand() != null and nap <= 0 \
			and inv["ammo"] < H["BANG_DAN"] and du_tru() > 0


func du_tru() -> int:
	return inv["le"] + inv["box"] * int(H["BANG_DAN"])


func nap_dan() -> bool:
	if nap > 0 or not inv["gun"]:
		return false
	if inv["ammo"] >= H["BANG_DAN"]:
		toast("Băng đạn đã đầy.")
		return false
	if du_tru() <= 0:
		toast("Không còn viên nào để nạp.")
		return false
	nap = H["NAP_LAU"]
	nap_i = 0
	noise(12.0)
	return true


func nap_xong() -> void:
	nap = 0.0
	var BD: int = int(H["BANG_DAN"])
	var can: int = BD - inv["ammo"]
	while inv["le"] < can and inv["box"] > 0:
		inv["box"] -= 1
		inv["le"] += BD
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
			ev("locked", .5)
		return
	inv["ammo"] -= 1
	ev("shot")
	noise(30.0)
	recoil = 1.0
	muzzle = 0.075
	var m := mon
	if m != null and m.state != "sleep" and m.state != "dead" and absf(m.pos.y - pos.y) < 1.4:
		var dx := m.pos.x - pos.x
		var dz := m.pos.z - pos.z
		var d := sqrt(dx * dx + dz * dz)
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		if d < 15 and (dx * fx + dz * fz) / maxf(d, .01) > 0.930:
			spray_blood(Vector3(m.pos.x, m.pos.y + 1.15, m.pos.z), 20)
			red = maxf(red, .22)
			ev("growl", 1.0)
			if Mang.on and not Mang.chu:     # quai that o may chu: bao trung dan, chu tinh mau
				m.flinch = 1.0
				Mang.gui("ban_trung")
				return
			var r := m.shot()
			if r == "kill":
				tao_xac(m)


func tao_xac(m: Quai) -> void:
	ev("stinger")
	m.sync()
	var p0 := {}
	for k in m.limbs:
		p0[k] = m.limbs[k].pitch
	xac = {"p": m.pos, "yaw": m.yaw, "nga": 0.0, "lat": 0.0, "dung": 0.0, "vung": 0.0,
			"p0": p0, "b0": m.b.pitch, "h0": m.h.pitch, "lat_on": false, "moi": -1.0,
			"xong": false, "keu": false, "nen": H["FLOOR2_Y"] if m.tang == 1 else 0.0}
	if Mang.on and Mang.chu:
		var vs := []
		for v in m.vet:
			vs.append([v.x, v.y, v.z])
		Mang.gui("quai_chet", {"x": m.pos.x, "y": m.pos.y, "z": m.pos.z, "yaw": m.yaw, "tang": m.tang,
				"vet": vs})


# ------------------------------------------------------------------ 2 nguoi: thang mu
var _mq = null                    # trang thai quai moi nhat tu chu phong (may khach)
var _mq_gui := 0.0
var _mq_hien := false


func den_bat() -> bool:
	return torch_on and torch_batt > 0 and inv.get("torch", false)


# chu phong: quai san nguoi gan nhat (minh hoac ban). ca_minh = minh con song de bi san
func mon_ai(dt: float, ca_minh: bool) -> void:
	ca_minh = ca_minh and not _thu_khong_san
	var pl := Vector2(pos.x, pos.z)
	var pt := tang_minh()
	var b: Dictionary = Mang.ban
	var ban_ok: bool = Mang.on and not b.is_empty() and b.get("canh", "") == ten_canh() \
			and b.get("khu", "") == "house" and not b.get("chet", false)
	if ban_ok:
		var bp := Vector2(b["x"], b["z"])
		var bt := 1 if float(b["y"]) > 1.6 else 0
		var dm := 1e9
		if ca_minh:
			dm = (pl - mon.xz()).length() + (0.0 if pt == mon.tang else 8.0)
		var db := (bp - mon.xz()).length() + (0.0 if bt == mon.tang else 8.0)
		if db < dm:
			pl = bp
			pt = bt
	elif not ca_minh:
		pl = Vector2(1e4, 1e4)
		pt = -1
	var n0 := events.size()
	mon.update(dt, pl, events, pt)
	mon.sync()
	if Mang.on:
		for i in range(n0, events.size()):
			if events[i][0] == "growl":
				Mang.gui("gru")
		_mq_gui -= dt
		if _mq_gui <= 0:
			_mq_gui = 1.0 / 20.0
			Mang.gui_quai({"x": mon.pos.x, "y": mon.pos.y, "z": mon.pos.z, "yaw": mon.yaw,
					"st": mon.state, "mv": mon.moving, "tg": mon.tang, "fl": mon.flinch})


# may khach: quai chi la hinh, di theo vi tri chu phong gui sang
func mon_khach(dt: float) -> void:
	if mon.state == "dead" or _mq == null:
		mon.flinch = maxf(0.0, mon.flinch - dt * 2.6)
		if mon.state != "dead":
			mon.sync()
		return
	var d: Dictionary = _mq
	var p := Vector3(d["x"], d["y"], d["z"])
	if mon.pos.distance_to(p) > 2.5:
		mon.pos = p
	else:
		mon.pos = mon.pos.lerp(p, minf(1.0, dt * 12.0))
	mon.yaw += wrapf(float(d["yaw"]) - mon.yaw, -PI, PI) * minf(1.0, dt * 12.0)
	mon.state = d["st"]
	mon.moving = d["mv"]
	mon.tang = d["tg"]
	mon.flinch = maxf(float(d["fl"]), mon.flinch - dt * 2.6)
	if mon.moving:
		mon.walk += dt * (6.6 if mon.state == "hunt" else 3.2)
	mon.step_t += dt * (1.6 if mon.state == "hunt" else 0.7)
	mon.sync()


func mang_quai(d: Dictionary) -> void:
	_mq = d


# minh da chet (dang xem ban choi): chu phong van chay quai san ban; khach van ve quai theo chu
func mang_chet_tick(dt: float) -> void:
	if xong != "xem":
		return
	torch_on = Mang.ban.get("den", false)          # dang xem: nhin bang den pin cua ban
	torch_batt = maxf(torch_batt, 30.0)
	if mon == null or area != "house":
		return
	if not _mq_hien:
		_mq_hien = true
		for nd in [mon.b, mon.h] + mon.limbs.values():
			nd.gone = mon.state == "dead"
			nd.visible = true
		mon.h.Rm = null
	if mon.state == "dead":
		return
	if Mang.chu:
		mon_ai(minf(dt, .06), false)
	else:
		mon_khach(minf(dt, .06))


func mang_su_kien(ten: String, d: Dictionary) -> void:
	match ten:
		"nghe":
			if Mang.chu and mon != null:
				mon.hear(Vector2(d["x"], d["z"]), d["l"], d["t"])
		"thuc":
			if Mang.chu and mon != null and mon.state == "sleep":
				mon.state = "wander"
		"bi_tom":
			if Mang.chu and mon != null and mon.state != "dead":
				mon.stun = 3.0                # vua tom duoc nguoi kia: dung lai mot chut
		"ban_trung":
			if Mang.chu and mon != null and mon.state != "dead" and mon.state != "sleep":
				var r := mon.shot()
				if area == "house" and Vector2(mon.pos.x - pos.x, mon.pos.z - pos.z).length() < 16:
					spray_blood(Vector3(mon.pos.x, mon.pos.y + 1.15, mon.pos.z), 12)
				if r == "kill":
					tao_xac(mon)
		"quai_chet":
			if not Mang.chu and mon != null and xac == null:
				mon.state = "dead"
				mon.pos = Vector3(d["x"], d["y"], d["z"])
				mon.yaw = d["yaw"]
				mon.tang = d["tang"]
				mon.vet = []
				for v in d["vet"]:
					mon.vet.append(Vector3(v[0], v[1], v[2]))
				for nd in [mon.b, mon.h] + mon.limbs.values():
					nd.gone = false
					nd.visible = true
				tao_xac(mon)
		"gru":
			if mon != null and area == "house":
				var dd := Vector2(mon.pos.x - pos.x, mon.pos.z - pos.z).length()
				am.play("growl", clampf(1.25 - dd / 16.0, 0.12, 1.0))


# ------------------------------------------------------------------ do dac
func holding(h) -> String:
	return slots[hand[h]]["id"]


func gun_hand():
	for h in ["R", "L"]:
		if holding(h) == "sung" and inv["gun"]:
			return h
	return null


func giay_hand():
	for h in ["R", "L"]:
		if H["GIAY_DOC"].has(holding(h)):
			return h
	return null


func torch_hand():
	for h in ["L", "R"]:
		if holding(h) == "den" and inv["torch"]:
			return h
	return null


func co(slot_id: String) -> bool:
	for st in slots:
		if st["id"] == slot_id and st["have"]:
			return true
	return false


func co_do(slot_id: String, c: bool = true) -> void:
	for i in slots.size():
		if slots[i]["id"] == slot_id:
			slots[i]["have"] = c
			if not c:
				for h in ["L", "R"]:
					if hand[h] == i:
						hand[h] = 0


func equip(slot_id: String) -> void:
	var idx := 0
	for i in slots.size():
		if slots[i]["id"] == slot_id:
			idx = i
	slots[idx]["have"] = true
	if hand["R"] == idx or hand["L"] == idx:
		return
	var cu: int = hand["R"]
	hand["R"] = idx
	if cu != 0:
		hand["L"] = cu


func cycle_hand(h: String, d: int) -> void:
	var n := slots.size()
	var other := "R" if h == "L" else "L"
	var i: int = hand[h]
	for _k in n:
		i = (i + d + n) % n
		var s: Dictionary = slots[i]
		if not (s["have"] or s["id"] == "tay"):
			continue
		if i != 0 and hand[other] == i:
			continue
		break
	hand[h] = i


func swap_hands() -> void:
	var a: int = hand["L"]
	hand["L"] = hand["R"]
	hand["R"] = a


func chon_o(i: int) -> void:
	# dien thoai: cham o = cam len tay phai; cham lai o dang cam: den bat/tat (yeu thi thay pin),
	# sung thi nap dan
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


# ------------------------------------------------------------------ tuong tac
func loc_tuong() -> void:
	tuong = []
	for b in blockers:
		if b[5] - b[4] >= 1.2:
			tuong.append(b)


func thay_duoc(x0: float, z0: float, x1: float, z1: float, y: float) -> bool:
	var tu := []
	for tt in tuong:
		if tt[0] < x1 and x1 < tt[1] and tt[2] < z1 and z1 < tt[3]:
			continue
		if tt[0] < x0 and x0 < tt[1] and tt[2] < z0 and z0 < tt[3]:
			continue
		if tt[4] < y + 1.3 and tt[5] > y + 0.3:
			tu.append(tt)
	if tu.is_empty():
		return true
	var n := maxi(2, int(Vector2(x1 - x0, z1 - z0).length() / 0.18))
	for i in range(1, n):
		var k := float(i) / n
		var x := x0 + (x1 - x0) * k
		var z := z0 + (z1 - z0) * k
		for tt in tu:
			if tt[0] < x and x < tt[1] and tt[2] < z and z < tt[3]:
				return false
	return true


func _nhin(e: Vector3, fw: Vector3, diem: Vector3, r: float, tam: float):
	var v := diem - e
	var d := v.length()
	var doc := v.dot(fw)
	if d > tam or doc <= .05 or absf(v.y) > 2.2:
		return null
	var lech := sqrt(maxf(0.0, d * d - doc * doc))
	var cho := r + .06 * doc
	if lech > cho:
		return null
	if not thay_duoc(pos.x, pos.z, diem.x, diem.z, pos.y):
		return null
	return lech / cho + d * .05


func interact() -> void:
	prompt = ""
	if khoa_xac:
		return
	var pressed: bool = inp.get("interact", false)
	var e := eye_pos()
	var fw := forward()
	var cands := []
	for it in items:
		var p: Vector3 = it["pos"]
		_them(cands, "item", it, _nhin(e, fw, p + Vector3(0, .05, 0), .22, 2.3))
	for ct in cont:
		if not ct["open"]:
			var w: float = ct.get("w", .8)
			var h: float = ct.get("h", 1.0)
			var cy: float = ct.get("y", 0.0) + minf(h, 1.7) * .5
			_them(cands, "cont", ct, _nhin(e, fw, Vector3(ct["x"], cy, ct["z"]), minf(.55, maxf(w, h) * .5), 2.4))
	for cu in cua:
		_them(cands, "cua", cu, _nhin(e, fw, Vector3(cu["x"], cu["y"] + 1.0, cu["z"]), .50, 2.3))
	if not safe_open:
		_them(cands, "safe", null, _nhin(e, fw, Vector3(safe_pt.x, .45, safe_pt.z), .45, 2.3))
	if not gate_open:
		_them(cands, "gate", null, _nhin(e, fw, Vector3(gate_pt.x, 1.2, gate_pt.z), .85, 3.2))
	if xac != null and xac["nga"] >= 1.0 and not xac["xong"] and not khoa_xac:
		_them(cands, "xac", null, _nhin(e, fw, xac_diem(Vector3(0, .9, 0)), .75, 2.8))
	if cands.is_empty():
		if giay_hand() != null:
			if not doc_mo:
				prompt = "[E]  Giơ mảnh giấy lên đọc"
			if pressed:
				doc_mo = not doc_mo
		return
	cands.sort_custom(func(a, b): return a[0] < b[0])
	var kind: String = cands[0][1]
	var obj = cands[0][2]
	if kind == "xac":
		if xac["lat"] <= 0:
			prompt = "[E]  Lật xác lên"
			if pressed:
				xac["lat_on"] = true
				khoa_xac = true
				ev("growl", .25)
		else:
			prompt = "[E]  Moi tim"
			if pressed:
				xac["moi"] = 0.0
				khoa_xac = true
		return
	if kind == "item":
		prompt = "[E]  Nhặt " + obj["label"]
		if pressed:
			pickup(obj)
	elif kind == "cont":
		prompt = "[E]  Mở " + obj["label"]
		if pressed:
			open_container(obj)
	elif kind == "cua":
		if obj["khoa"]:
			prompt = "[E]  Ổ khoá số"
			if pressed:
				mo_zoom("khoa_so", obj)
		else:
			prompt = ("[E]  Đóng " if obj["open"] else "[E]  Mở ") + obj["nhan"]
			if pressed:
				mo_cua(obj, not obj["open"])
	elif kind == "safe":
		prompt = "[E]  Két sắt"
		if pressed:
			mo_zoom("ket", null)
	elif kind == "gate":
		if co("tim"):
			prompt = "[E]  Đưa trái tim cho cổng"
			if pressed:
				gate_open = true
				co_do("tim", false)
				ev("gate")
				N["gate_gl"].dat_em(2.2)
				mo_loi_cong()
				say("Cảm ơn vì đã giúp ta.", 4.0, "Cổng")
		else:
			prompt = "[E]  Cổng — nó đang đợi cái thứ nó đòi"
			if pressed:
				ev("locked")
				toast("Nó không mở. Nó đòi trái tim.")


func _them(cands: Array, kind: String, obj, sc) -> void:
	if sc != null:
		cands.append([sc, kind, obj])


func pickup(it: Dictionary) -> void:
	items.erase(it)
	da_nhat[it["id"]] = true
	N["it_" + it["id"]].gone = true
	ev("pickup")
	var k: String = it["kind"]
	if k == "torch":
		inv["torch"] = true
		torch_batt = 150.0
		torch_on = true
		den_dat = null
		equip("den")
		nhac_phim("den", "Đèn pin. Vẫn còn sáng.     [F] bật / tắt đèn")
	elif k == "note":
		equip(it.get("slot", "giay"))
		toast("Mảnh giấy nhàu nát.")
	elif k == "khoaket":
		co_do("khoa_ket")
		toast("Chìa khoá két.")
	elif k == "gun":
		inv["gun"] = true
		inv["ammo"] = 15
		equip("sung")
		toast("Khẩu súng, 15 viên. Đèn dồn sang tay trái. C để đảo tay.")
	elif k == "ammo":
		inv["box"] += 1
		toast("Hộp đạn dự phòng  (%d)" % inv["box"])
	elif k == "chai":
		inv["chai"] += 1
		cap_chai()
		if holding("R") in ["tay", "den"] and holding("L") in ["tay", "den"]:
			equip("chai")                        # chai len tay phai, den don sang tay trai
		nhac_phim("chai", "Chai thủy tinh  (%d).  Cầm trên tay, bấm chuột để ném — vỡ ở đâu, nó mò tới đó." % inv["chai"])
	elif k == "battery":
		inv["batt"] += 1
		toast("Viên pin  (đang có %d)" % inv["batt"])
		nhac_phim("pin", "Viên pin  (đang có %d)     [G] thay pin khi đèn yếu" % inv["batt"])
	else:
		toast(it["label"])


func mo_cua(cu: Dictionary, m: bool) -> void:
	if cu["open"] == m:
		return
	cu["open"] = m
	cu["k"] = 0.0
	noise(5.0)
	var i := blockers.find(cu["blk"])
	if m and i >= 0:
		blockers.remove_at(i)
	elif not m and i < 0:
		blockers.append(cu["blk"])
	loc_tuong()


func open_container(ct: Dictionary) -> void:
	ct["open"] = true
	ct["k"] = 0.0
	if ct.get("content") != null:
		N[ct["content"]].gone = false
		ev("stinger")
		red = 0.34
	ev("safe")
	noise(6.0)
	for iid in ct.get("chua", []):
		if not do_trong.has(iid):
			continue
		var it = do_trong[iid]
		do_trong.erase(iid)
		N["it_" + iid].gone = false
		items.append(it)
	if ct.get("gives") == "battery":
		inv["batt"] += 1
		toast("Có một viên pin trong đó  (đang có %d)" % inv["batt"])


func mo_loi_cong() -> void:
	var Y: Dictionary = H["YARD_R"]
	var GZ: Array = H["GATE_Z"]
	for b in blockers.duplicate():
		if absf(b[0] - (Y["x1"] - .15)) < .01 and absf(b[2] - GZ[0]) < .01:
			blockers.erase(b)
	loc_tuong()


func set_objective() -> void:
	var mo2: bool = cua2 != null and not cua2["khoa"]
	var chet: bool = mon != null and mon.state == "dead"
	if gate_open:
		objective = "Bước vào cánh cổng"
	elif co("tim"):
		objective = "Mang trái tim ra cho cánh cổng ngoài sân"
	elif chet:
		objective = "Lấy trái tim của nó"
	elif inv["gun"]:
		objective = "Giết thằng mù"
	elif safe_open:
		objective = "Lấy đồ trong két sắt"
	elif mo2:
		objective = "Tìm chìa khoá két và mật mã két trên tầng 2"
	else:
		objective = "Tìm mật mã mở cửa cầu thang"


# ------------------------------------------- o khoa so + ket sat phong to
func mo_zoom(kind: String, obj) -> void:
	var so := []
	so.resize(String(H["MA_CUA"]).length())
	so.fill(0)
	zoom = {"kind": kind, "obj": obj, "t": 0.0, "sel": 0, "so": so, "quay": 0, "goc": 0.0,
			"nhap": [], "chia": 0.0, "rung": 0.0, "ok": -1.0, "bao": "", "giu_t": 0.0}
	zm_prev = Vector2.ZERO
	doc_mo = false
	ev("switch")


static func zk_banh(ZK: Dictionary, i: int, n: int) -> Array:
	var tong: float = n * ZK["ww"] + (n - 1) * ZK["gap"]
	return [-tong / 2 + i * (ZK["ww"] + ZK["gap"]), -ZK["wh"] / 2 + ZK["bh"] * .06, ZK["ww"], ZK["wh"]]


func zoom_tick(dt: float) -> void:
	var z: Dictionary = zoom
	z["t"] += dt
	z["rung"] = maxf(0.0, z["rung"] - dt * 2.5)
	var mv: Vector2 = inp.get("move", Vector2.ZERO)
	var pv := zm_prev
	zm_prev = mv
	var trai := mv.x < 0 and pv.x >= 0
	var phai := mv.x > 0 and pv.x <= 0
	var len_: bool = (mv.y > 0 and pv.y <= 0) or inp.get("scroll", 0) > 0
	var xuong: bool = (mv.y < 0 and pv.y >= 0) or inp.get("scroll", 0) < 0
	if z["ok"] >= 0:
		z["ok"] += dt
		if z["ok"] > 1.1:
			xong_zoom()
		return
	if inp.get("jump", false) or inp.get("rmb", false):
		zoom = null
		return
	var c: Vector2 = inp.get("chuot", Vector2(9, 9))
	var bam: bool = inp.get("shoot", false)
	var giu: bool = inp.get("hold_click", false)
	if bam:
		z["giu_t"] = -.35
	elif giu:
		z["giu_t"] += dt
	var lap: bool = (not bam) and giu and z["giu_t"] >= 0
	if lap:
		z["giu_t"] -= .16
	var nhan := bam or lap
	var chot: bool = inp.get("interact", false)
	var ZK: Dictionary = H["ZK"]
	var ZT: Dictionary = H["ZT"]
	if z["kind"] == "khoa_so":
		var n: int = z["so"].size()
		var trung := false
		for i in n:
			var bb := zk_banh(ZK, i, n)
			if bb[0] <= c.x and c.x <= bb[0] + bb[2] and bb[1] - .02 <= c.y and c.y <= bb[1] + bb[3] + .02:
				trung = true
				if nhan:
					z["sel"] = i
					if c.y < bb[1] + bb[3] / 2:
						len_ = true
					else:
						xuong = true
		var cang: bool = absf(c.x) < ZK["r_cang"] + .04 and -ZK["bh"] / 2 - .20 < c.y and c.y < -ZK["bh"] / 2
		if bam and cang:
			chot = true
		elif bam and not trung and not (absf(c.x) < ZK["bw"] / 2 + .02 and absf(c.y) < ZK["bh"] / 2 + .02):
			zoom = null
			return
	else:
		var d_num := Vector2(c.x - ZT["dx"], c.y).length()
		var d_lo := Vector2(c.x - ZT["kx"], c.y).length()
		if bam and d_lo < ZT["kr"] + .02:
			chot = true
		elif d_num < ZT["R"] * .42:
			if bam:
				chot = true
		elif d_num < ZT["R"] + .03:
			if nhan:
				if c.x - ZT["dx"] > 0:
					phai = true
				else:
					trai = true
		elif bam and (absf(c.x) > ZT["sz"] / 2 or absf(c.y) > ZT["sz"] / 2):
			zoom = null
			return
	if z["kind"] == "khoa_so":
		var n2: int = z["so"].size()
		if trai:
			z["sel"] = (z["sel"] - 1 + n2) % n2
		if phai:
			z["sel"] = (z["sel"] + 1) % n2
		if len_ or xuong:
			z["so"][z["sel"]] = (z["so"][z["sel"]] + (1 if len_ else 9)) % 10
			ev("switch", .35)
		if chot:
			var s := ""
			for x in z["so"]:
				s += str(x)
			if s == H["MA_CUA"]:
				z["ok"] = 0.0
				ev("safe")
			else:
				z["rung"] = 1.0
				ev("locked")
				noise(4.0)
	else:
		if z["chia"] < 1.0:
			if z["chia"] > 0:
				z["chia"] = minf(1.0, z["chia"] + dt / .9)
			elif chot:
				if co("khoa_ket"):
					z["chia"] = .001
					ev("switch")
				else:
					z["rung"] = 1.0
					z["bao"] = "Ổ khoá trống. Cần chìa."
					ev("locked")
			return
		if trai or xuong:
			z["quay"] = (z["quay"] + 9) % 10
			ev("switch", .3)
		if phai or len_:
			z["quay"] = (z["quay"] + 1) % 10
			ev("switch", .3)
		var muc: float = -z["quay"] * TAU / 10
		var d := fposmod(muc - z["goc"] + PI, TAU) - PI
		z["goc"] += d * minf(1.0, dt * 14)
		if chot:
			z["nhap"].append(z["quay"])
			ev("locked", .5)
			var so := []
			for x in String(H["CODE"]).split(" "):
				so.append(int(x))
			if z["nhap"].size() >= so.size():
				if z["nhap"] == so:
					z["ok"] = 0.0
					ev("safe")
				else:
					bao_dong_ket()


func bao_dong_ket() -> void:
	zoom = null
	ev("tach")
	bao_dong = H["BAO_DONG_LAU"]
	bao_coi = 0.0
	canh_bao_t = 2.8
	rung_cam = maxf(rung_cam, .02)
	if mon != null and mon.state == "sleep":
		mon.state = "wander"
	if Mang.on and not Mang.chu:
		Mang.gui("thuc")


func bao_dong_tick(dt: float) -> void:
	if canh_bao_t > 0:
		canh_bao_t -= dt
	if bao_dong <= 0:
		den_bao["it"] = 0.0
		return
	bao_dong -= dt
	bao_coi -= dt
	if bao_coi <= 0:
		bao_coi = 1.0
		ev("coi", 1.0)
		if mon != null and mon.state != "sleep" and mon.state != "dead":
			nghe(Vector2(safe_pt.x, safe_pt.z), 99.0, 0)
	den_bao["it"] = 3.2 if fmod(bao_dong * 5, 1.0) < .5 else 0.0
	rung_cam = maxf(0.0, rung_cam - dt * .05)


func xong_zoom() -> void:
	var z: Dictionary = zoom
	zoom = null
	if z["kind"] == "khoa_so":
		var cu: Dictionary = z["obj"]
		cu["khoa"] = false
		mo_cua(cu, true)
		N["o_khoa_so"].gone = true
		lam_nav()
	else:
		co_do("khoa_ket", false)
		open_safe()


func open_safe() -> void:
	safe_open = true
	safe_t = 0.0
	ev("safe")
	noise(10.0)
	for it in in_safe:
		N["it_" + it["id"]].gone = false
		items.append(it)


# ------------------------------------------------------------------ mau + xac
func ham_mo(m: Quai) -> float:
	var st := scare_t
	if st > 0:
		if st < H["HU_LUI"]:
			return .35
		if st < H["HU_DUNG"]:
			var k: float = (st - H["HU_LUI"]) / (H["HU_DUNG"] - H["HU_LUI"])
			return .35 + .25 * k + .03 * sin(total * 31)
		if st < H["HU_LAO"]:
			return .60 + .04 * sin(total * 23)       # (truoc 1.10: ham cam xuong dinh vao than)
		return .56 + .05 * sin(total * 40)
	if xac != null:
		return .80
	if m.state == "sleep":
		return .06 + .03 * sin(total * .9)
	if m.state == "hunt":
		return .40 + .30 * absf(sin(total * 6.5))
	var mo := .12 + .07 * sin(total * 1.1)
	if sin(total * .41 + 1.3) > .96:
		mo += .55
	return mo


func quai_tick(dt: float) -> void:
	var m := mon
	if m == null:
		return
	var h := m.h
	var ham := m.ham
	var Rh := h.R()
	ham.Rm = Rh * Basis(Vector3.RIGHT, -ham_mo(m))
	var HK: Array = H["HAM_KHOP"]
	ham.pos = h.pos + Rh * Vector3(HK[0], HK[1], HK[2])
	ham.gone = h.gone or not h.visible
	var dang_hu := scare_t > 0
	var con_song := m.state != "dead" and xac == null
	if (con_song or dang_hu) and m.b.visible and not m.b.gone:
		var gan := Vector2(m.pos.x - pos.x, m.pos.z - pos.z).length()
		mau_cd -= dt
		if gan < 16 and mau_cd <= 0:
			if dang_hu:
				mau_cd = randf_range(.04, .10)
			elif m.state == "hunt":
				mau_cd = randf_range(.10, .22)
			elif m.state == "sleep":
				mau_cd = randf_range(.7, 1.4)
			else:
				mau_cd = randf_range(.18, .40)
			mau_giot_moi(m, dang_hu)
	var g_con := []
	for gd in giot:
		gd["v"].y -= 9.8 * dt
		gd["p"] += gd["v"] * dt
		if gd["p"].y <= gd["nen"]:
			mau_vung_moi(gd["p"].x, gd["nen"], gd["p"].z, gd["r"])
			continue
		g_con.append(gd)
	giot = g_con
	var dung := {}
	for gd in giot:
		var nd: NutP = N["mau_g%d" % gd["i"]]
		dung[gd["i"]] = true
		nd.gone = false
		nd.pos = gd["p"]
		nd.Rm = Basis.from_scale(Vector3(1.0, 1.0 + minf(2.2, absf(gd["v"].y) * .4), 1.0))
	for i in int(H["MAU_GIOT"]):
		if not dung.has(i):
			N["mau_g%d" % i].gone = true
	var v_con := []
	for vg in vung:
		vg["t"] += dt
		var a: float = vg["t"]
		if a >= 4.6:
			continue
		var k := minf(1.0, a / .3) if a < 2.6 else maxf(0.0, 1.0 - (a - 2.6) / 2.0)
		var nd: NutP = N["mau_v%d" % vg["i"]]
		nd.gone = false
		var r: float = vg["r"] * pow(k, .7)
		nd.pos = vg["p"]
		nd.Rm = Basis(Vector3.UP, vg["yaw"]) * Basis.from_scale(Vector3(maxf(r, 1e-4), 1.0, maxf(r, 1e-4)))
		v_con.append(vg)
	vung = v_con
	var co_ := {}
	for vg in vung:
		co_[vg["i"]] = true
	for i in int(H["MAU_VUNG"]):
		if not co_.has(i):
			N["mau_v%d" % i].gone = true


func mau_giot_moi(m: Quai, dang_hu: bool) -> void:
	var dung := {}
	for gd in giot:
		dung[gd["i"]] = true
	var free := -1
	for i in int(H["MAU_GIOT"]):
		if not dung.has(i):
			free = i
			break
	if free < 0:
		return
	var chon := randf()
	var p: Vector3
	if dang_hu or chon < .4:
		p = m.ham.pos + m.ham.Rm * Vector3(randf_range(-.05, .05), -.06, -.16)
	elif chon < .8:
		p = m.pos + Basis(Vector3.UP, m.yaw) * Vector3(randf_range(-.13, .13), randf_range(.88, 1.0), -.14)
	else:
		var arm: NutP = m.limbs["armL" if randf() < .5 else "armR"]
		p = arm.pos + arm.R() * Vector3(0, -1.32, .14)
	var nen = ground_at(p.x, p.z, p.y)
	if nen == null or nen > p.y:
		nen = m.pos.y
	var v := Vector3(randf_range(-.25, .25), randf_range(-.2, .3), randf_range(-.25, .25))
	giot.append({"i": free, "p": p, "v": v, "nen": nen + .006,
			"r": randf_range(.05, .11) * (1.5 if dang_hu else 1.0)})


func mau_vung_moi(x: float, y: float, z: float, r: float) -> void:
	var dung := {}
	for vg in vung:
		dung[vg["i"]] = true
	var i := -1
	for k in int(H["MAU_VUNG"]):
		if not dung.has(k):
			i = k
			break
	if i < 0:
		var cu = vung[0]
		for vg in vung:
			if vg["t"] > cu["t"]:
				cu = vg
		vung.erase(cu)
		i = cu["i"]
	vung.append({"i": i, "p": Vector3(x, y + .0004 * i, z), "r": r, "t": 0.0, "yaw": randf_range(0, TAU)})


func spray_blood(at: Vector3, n: int = 12) -> void:
	var dem := 0
	for b in blood:
		if b["live"] or dem >= n:
			continue
		dem += 1
		b["live"] = true
		b["p"] = at + Vector3(randf_range(-.1, .1), randf_range(-.15, .15), randf_range(-.1, .1))
		var a := randf_range(0, TAU)
		var s := randf_range(1.2, 4.2)
		b["v"] = Vector3(cos(a) * s, randf_range(1.0, 3.4), sin(a) * s)
		b["san"] = H["FLOOR2_Y"] if at.y > H["FLOOR2_Y"] - .2 else 0.0
		b["bit"].gone = false
		b["bit"].pos = b["p"]


func update_blood(dt: float) -> void:
	for b in blood:
		if not b["live"]:
			continue
		b["v"].y -= 16.0 * dt
		b["p"] += b["v"] * dt
		if b["p"].y <= b["san"] + 0.03:
			b["live"] = false
			b["bit"].gone = true
			var sp: NutP = b["splat"]
			sp.pos = Vector3(b["p"].x, b["san"] + 0.022, b["p"].z)
			sp.yaw = randf_range(0, 3.14)
			sp.gone = false
		else:
			b["bit"].pos = b["p"]


func xac_R() -> Basis:
	var nga := -PI / 2 * pow(minf(1.0, xac["nga"]), 2)
	return Basis(Vector3.UP, xac["yaw"]) * Basis(Vector3(0, 0, 1), PI * _em(minf(1.0, xac["lat"]))) \
			* Basis(Vector3.RIGHT, nga)


func xac_goc() -> Vector3:
	var lift := .12 * minf(1.0, xac["nga"]) + .30 * sin(PI * minf(1.0, xac["lat"]))
	return Vector3(xac["p"].x, xac["nen"] + lift, xac["p"].z)


func xac_diem(off: Vector3) -> Vector3:
	return xac_goc() + xac_R() * off


func xac_pose() -> void:
	var m := mon
	var Rc := xac_R()
	var P := xac_goc()
	var u := minf(1.0, xac["dung"] / 2.0)
	var k := u * u * (3 - 2 * u)
	var p0: Dictionary = xac["p0"]
	var NK: float = H["MON_NECK"]
	var HIP: Array = H["MON_HIP"]
	var SHO: Array = H["MON_SHO"]
	var hong := Vector3(0, HIP[1], 0)
	var Bb := Basis(Vector3.RIGHT, xac["b0"] * (1 - k))       # than nghieng quanh hong (giong Quai.sync)
	var parts := [[m.b, hong - Bb * hong, Bb],
			[m.h, hong + Bb * (Vector3(0, NK, 0) - hong), Basis(Vector3.RIGHT, xac["h0"] * (1 - k) - .18 * k)]]
	for row in [["legL", -1, HIP, -.02], ["legR", 1, HIP, .02], ["armL", -1, SHO, -.06], ["armR", 1, SHO, .06]]:
		var pv: Array = row[2]
		var rest := Basis(Vector3(0, 0, 1), row[3] * k) * Basis(Vector3.RIGHT, p0.get(row[0], 0.0) * (1 - k))
		var off := Vector3(row[1] * pv[0], pv[1], pv[2])
		if row[0].begins_with("arm"):
			off = hong + Bb * (off - hong)
		parts.append([m.limbs[row[0]], off, rest])
	for pt in parts:
		var nd: NutP = pt[0]
		nd.Rm = Rc * pt[2]
		nd.pos = P + Rc * pt[1]
		nd.gone = false
		nd.visible = true
	for tt in m.tents:
		tt[0].gone = true
	var lo: NutP = N["lo_tim"]
	lo.Rm = Rc
	lo.pos = P + Rc * Vector3(0, 1.05, -.12)


func vet_tick() -> void:
	var m := mon
	for i in 6:
		var nd: NutP = N["vet%d" % i]
		if m == null or i >= m.vet.size() or m.state == "sleep":
			nd.gone = true
			continue
		nd.gone = false
		var R: Basis
		var P: Vector3
		if xac != null:
			R = xac_R()
			P = xac_goc()
		else:
			R = Basis(Vector3.UP, m.yaw) * Basis(Vector3.RIGHT, m.b.pitch)
			P = m.b.pos
		nd.Rm = R
		nd.pos = P + R * m.vet[i]


func xac_tick(dt: float) -> void:
	var X: Dictionary = xac
	if X["dung"] < 2.0:
		X["dung"] = minf(2.0, X["dung"] + dt)
		xac_pose()
		return
	if X["nga"] < 1.0:
		X["nga"] = minf(1.0, X["nga"] + dt / 1.5)
		if X["nga"] >= 1.0:
			ev("land")
			noise(8.0)
			rung_cam = .03
			spray_blood(xac_diem(Vector3(0, 1.0, -.1)), 14)
	else:
		X["nga"] += dt
		if not X["keu"] and X["nga"] > 1.7:
			X["keu"] = true
			say("Eo ơi, mình phải moi tim nó sao? Kinh quá.", 4.0)
	for i in 4:
		var nd: NutP = N["vung_xac%d" % i]
		if X["nga"] >= 1.0 + i * 1.6:
			nd.gone = false
			var p := xac_diem(Vector3(0, .95, 0))
			p.y = X["nen"]
			nd.pos = p
	rung_cam = maxf(0.0, rung_cam - dt * .08)
	if X["lat_on"] and X["lat"] < 1.0:
		X["lat"] = minf(1.0, X["lat"] + dt / 1.6)
		cui = .55 * sin(PI * X["lat"])
		nhin_toi(xac_diem(Vector3(0, .9, 0)), dt)
		if X["lat"] >= 1.0:
			X["lat_on"] = false
			khoa_xac = false
			ev("land")
			spray_blood(xac_diem(Vector3(0, 1.05, -.1)), 10)
	if X["moi"] >= 0 and not X["xong"]:
		moi_tick(dt)
	if X["moi"] >= 2.7:
		X["vung"] = minf(1.0, X["vung"] + dt / 9.0)
	var vm: NutP = N["vung_moi"]
	if X["vung"] > 0:
		var r: float = .08 + .92 * (1 - pow(1 - X["vung"], 2))
		vm.gone = false
		var c := xac_diem(Vector3(0, 1.05, -.16))
		vm.pos = Vector3(c.x, X["nen"] + .022, c.z)
		vm.Rm = Basis(Vector3.UP, X["yaw"]) * Basis.from_scale(Vector3(r * .85, 1.0, r * 1.15))
	else:
		vm.gone = true
	xac_pose()


func nhin_toi(diem: Vector3, dt: float, toc: float = 3.0) -> void:
	var e := eye_pos()
	var dx := diem.x - e.x
	var dz := diem.z - e.z
	var muc_p := atan2(diem.y - e.y, maxf(.2, Vector2(dx, dz).length()))
	var muc_y := atan2(-dx, -dz)
	var w := minf(1.0, dt * toc)
	pitch += (muc_p - pitch) * w
	yaw += wrapf(muc_y - yaw, -PI, PI) * w


static func huong_toi(f: Vector3) -> Basis:
	f = f.normalized()
	var z := -f
	var up := Vector3.UP if absf(f.y) < .95 else Vector3.RIGHT
	var x := up.cross(z).normalized()
	var y := z.cross(x)
	return Basis(x, y, z)


func moi_tick(dt: float) -> void:
	var X: Dictionary = xac
	X["moi"] += dt
	var tt: float = X["moi"]
	var nguc := xac_diem(Vector3(0, 1.05, -.16))
	if tt < 6.2:
		cui = _em(tt / 1.6)
	else:
		cui = 1.0 - _em((tt - 6.2) / 1.2)
	nhin_toi(nguc if tt < 5.0 else nguc + Vector3(0, .5, 0), dt, 2.2)
	var e := eye_pos()
	var Rc := Rcam()
	var vai := e + Rc * Vector3(.20, -.34, .05)
	var truoc_mat := e + Rc * Vector3(.02, -.08, -.40)
	var tay = null
	if tt < 1.3:
		tay = null
	elif tt < 2.7:
		tay = vai + (nguc - vai) * _em((tt - 1.3) / 1.4)
	elif tt < 4.8:
		tay = nguc - Vector3(0, .07, 0) + Vector3(sin(tt * 23) * .02, sin(tt * 31) * .025, cos(tt * 19) * .02)
		if int(tt / .38) != int((tt - dt) / .38):
			ev("land", .30)
	elif tt < 6.2:
		tay = nguc + (truoc_mat - nguc) * _em((tt - 4.8) / 1.4)
	var tm: NutP = N["tay_moi"]
	if tay != null:
		var Rm := huong_toi(tay - vai)
		tm.Rm = Rm
		tm.pos = tay - Rm * Vector3(0, 0, -.178)
		tm.gone = false
	else:
		tm.gone = true
	var dap := fmod(tt * 1.6, 1.0) < .22
	for row in [["tim_moi", not dap], ["tim_moi2", dap]]:
		var nd: NutP = N[row[0]]
		if 4.8 <= tt and tt < 6.6:
			nd.gone = not row[1]
			nd.pos = (tay if tay != null else truoc_mat) + Rc * Vector3(0, .02, -.06)
			nd.Rm = Rc
		else:
			nd.gone = true
	if 4.8 <= tt and tt < 6.6 and int(tt * 1.6) != int((tt - dt) * 1.6):
		ev("heart", .9)
	if tt >= 4.8:
		N["lo_tim"].gone = false
	if tt >= 7.4:
		X["xong"] = true
		khoa_xac = false
		cui = 0.0
		N["tay_moi"].gone = true
		equip("tim")


# ------------------------------------------------------------------ tay cam do
static func nap_bang(f: float) -> Array:
	if f < 0.32:
		return [true, -(f / 0.32) * 0.075]
	if f < 0.46:
		return [false, 0.0]
	if f < 0.82:
		return [true, -0.075 * (1.0 - (f - 0.46) / 0.36)]
	return [false, 0.0]


func sync_viewmodel(e: Vector3) -> void:
	var vms := []
	for k in N:
		if k.begins_with("vm_") and k != "vm_tim":
			vms.append(k)
	var vt: NutP = N["vm_tim"]
	if area != "house" or phase != "HOUSE" or khoa_xac:
		for k in vms:
			N[k].visible = false
		vt.gone = true
		if chai_tay != null:
			chai_tay.gone = true
		return
	var R := Rcam()
	if chai_tay != null:
		var hc = chai_hand()
		chai_tay.gone = hc == null or chai_cd > 0
		if not chai_tay.gone:
			var sc := 1.0 if hc == "R" else -1.0
			var lac := sin(step_t * 9.0) * .012 * bob
			chai_tay.Rm = R * Basis(Vector3.RIGHT, -.25) * Basis(Vector3(0, 0, 1), -.18 * sc)
			chai_tay.pos = e + R * Vector3(sc * .17 + lac, -.33 + absf(lac), -.52)
	var h = "R" if holding("R") == "tim" else ("L" if holding("L") == "tim" else null)
	vt.gone = h == null
	if h != null:
		var sd := 1.0 if h == "R" else -1.0
		var dap := 1.0 + (.06 if fmod(total * 1.4, 1.0) < .2 else 0.0)
		vt.Rm = R * Basis(Vector3.UP, .5 * sd) * Basis.from_scale(Vector3.ONE * dap * .85)
		vt.pos = e + R * Vector3(sd * .19, -.15 + .01 * sin(total * 2), -.40)
	var bx := sin(step_t * 9.0) * .013 * bob
	var by := -absf(cos(step_t * 9.0)) * .011 * bob + .042
	var base := e + R * Vector3(bx, by, 0.0)
	var NL: float = H["NAP_LAU"]
	var f_nap := (1.0 - nap / NL) if nap > 0 else 1.0
	var nk := sin(PI * f_nap) if nap > 0 else 0.0
	var nb := nap_bang(f_nap) if nap > 0 else [false, 0.0]
	var gun_base := e + R * Vector3(bx - nk * .030, by - recoil * .012 + nk * .100, recoil * .075 + nk * .055)
	var lit := torch_on and torch_batt > 0
	var vis := {}
	for k in vms:
		vis[k] = false
	for hh in ["L", "R"]:
		var it := holding(hh)
		if it == "den":
			vis["vm_den_" + hh] = true
			vis["vm_lens_" + hh] = lit
		elif it == "sung":
			vis["vm_sung_" + hh] = true
			vis["vm_chop_" + hh] = muzzle > 0 and nap <= 0
			vis["vm_bang_" + hh] = nb[0]
	for k in vms:
		var nd: NutP = N[k]
		nd.visible = vis.get(k, false)
		var sung: bool = k.begins_with("vm_sung_") or k.begins_with("vm_chop_") or k.begins_with("vm_bang_")
		if sung:
			var sd := -1.0 if k.ends_with("_L") else 1.0
			var dy: float = nb[1] if k.begins_with("vm_bang_") else 0.0
			nd.pos = gun_base + R * Vector3(-nk * .055 * sd, dy, 0.0)
		else:
			nd.pos = base
		nd.yaw = yaw + (nk * .030 if sung else 0.0)
		nd.pitch = pitch


# ------------------------------------------------------------------ ve khung
func frame() -> void:
	var e := eye_pos()
	if area == "house":
		sync_viewmodel(e)
		if xong == "xem":                 # dang xem ban choi: an tay cam do cua minh
			for k in N:
				if k.begins_with("vm_"):
					N[k].visible = false
		quai_tick(get_process_delta_time())
		if mon != null and mon.state == "dead" and xac == null:
			mon.hide()
	dat_tay_tran(e)
	var lights := []
	var amb: Array
	var fog: Array
	if area == "chasm":
		lights = lights_vuc
		amb = vuc.D["amb"]
		fog = vuc.D["fog"]
	else:
		lights = [moon]
		if mat_k > 0.01:
			lights.append(cong_den)
		var SL: Array = H["SCARE_L"]
		if scare_t > 0:
			var fl := flash.duplicate()
			fl["pos"] = e + forward() * SL[0] + Vector3(0, SL[1], 0)
			fl["it"] = SL[2]
			fl["r"] = SL[3] if scare_t > H["HU_LAO"] else H["HU_XA_MAX"] + 2.0
			lights.append(fl)
		if muzzle > 0:
			var fl2 := flash.duplicate()
			fl2["pos"] = e + forward() * 0.6
			fl2["it"] = 7.5 * muzzle / 0.075
			lights.append(fl2)
		if torch_on and torch_batt > 0:
			var w := clampf(torch_batt / 25.0, 0.25, 1.0)
			var flick := 1.0 + 0.05 * sin(total * 31) * (1.2 - w)
			torch["it"] = 1.18 * w * flick
			torch["pos"] = e + forward() * 0.15
			torch["dir"] = forward()
			lights = [moon, torch]
		if den_dat != null:
			lights.append(den_dat)
		var tb = den_ban(torch)
		if tb != null:
			lights.append(tb)
		if bao_dong > 0:
			lights.append(den_bao)
		for l in den_ngu:
			var p: Vector3 = l["pos"]
			if (p.x - e.x) * (p.x - e.x) + (p.z - e.z) * (p.z - e.z) < 100:
				lights.append(l)
		amb = nha.D["amb"]
		fog = nha.D["fog"]
	var shake := 0.0
	if dead_t > 0:
		shake = 0.035
	shake = maxf(shake, rung_cam)
	if scare_t > H["HU_LAO"]:
		shake = 0.115 * maxf(0.0, 1.0 - (scare_t - H["HU_LAO"]) / 1.5) + 0.02
	elif scare_t > 0:
		shake = 0.006
	var y := yaw + sin(total * 57) * shake
	var p2 := pitch + sin(total * 43) * shake
	cam.position = e
	cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p2)
	_dat_den(lights, e, amb, fog)
	khu.ap_het()


# ------------------------------------------------------------------ vong lap
# ------------------------------------------------------------------ thu tu dong
var _b := 0            # buoc dang lam
var _bt := 0.0         # da o buoc nay bao lau


var _ct := 0.0


# SN18_HOI=1 : (thu) vao nha o diem luu sau cong, de quai giet, xem lan sau hoi sinh o dau
var _hoi_t := 0.0
func _thu_hoi() -> void:
	var lan := _hoi_t
	_hoi_t += get_process_delta_time()
	if Luu.da_chet:
		if lan == 0.0:
			print("[hoi] sau khi chet: phase=", phase, " khu=", area, " pos=", pos)
		if _hoi_t > 5.0:
			get_tree().quit()
		return
	if lan == 0.0:
		load_house()
		phase = "HOUSE"
		t = 2.0
		locked = false
		fade = 0.0
		inv["torch"] = true
		torch_batt = 150.0
		torch_on = true
		equip("den")
		pos = Vector3(gate_pt.x - 4.2, 0.0, gate_pt.z)
		yaw = -PI / 2
		pitch = -0.06
		Luu.snap = snapshot()
		pos = Vector3(-8.0, 0, 0.3)
		yaw = PI / 2
		mon.state = "hunt"
		mon.pos = Vector3(-12.0, 0, 0.3)
		mon.target = Vector2(pos.x, pos.z)
		mon.alert = 9.0
	if xong == "chet" and _hoi_t > 9.0:
		_hoi_t = -99.0
		lam_lai()


func _thu_chet() -> void:
	# SN18_CHET=tien_to : vao thang nha, tha con quai lao toi, chup man hu + man chet
	var S := OS.get_environment("SN18_CHET")
	var lan := _ct
	_ct += get_process_delta_time()
	if lan == 0.0 and Engine.has_meta("da_bam_lai"):
		print("[chet] DA CHOI LAI sau khi bam")
		get_tree().quit()
		return
	if lan == 0.0:
		load_house()
		phase = "HOUSE"
		t = 2.0
		locked = false
		fade = 0.0
		inv["torch"] = true
		torch_batt = 150.0
		torch_on = true
		equip("den")
		pos = Vector3(-8.0, 0, 0.3)
		yaw = PI / 2
		mon.state = "hunt"
		mon.pos = Vector3(-12.0, 0, 0.3)
		mon.target = Vector2(pos.x, pos.z)
		mon.alert = 9.0
	for moc in [0.5, 1.6, 2.4, 3.3, 3.9, 4.6]:
		var tt: float = moc + (scare_t if false else 0.0)
		if dead_t > 0 and lan < _moc_chet + moc and _ct >= _moc_chet + moc:
			get_viewport().get_texture().get_image().save_png(S + "_hu%.1f.png" % moc)
			print("[chet] chup scare_t=", scare_t, " fps ", Engine.get_frames_per_second())
	if dead_t > 0 and _moc_chet == 0.0:
		_moc_chet = _ct
		print("[chet] bi tom luc ", _ct)
	if xong != "" and not fired.has("chet_xong"):
		fired["chet_xong"] = true
		_moc_xong = _ct
	if fired.has("chet_xong") and _ct > _moc_xong + 0.3 and not fired.has("chup_chet"):
		fired["chup_chet"] = true
		get_viewport().get_texture().get_image().save_png(S + "_man_chet.png")
		print("[chet] xong=", xong)
		if OS.get_environment("SN18_CHET_BAM") == "":
			get_tree().quit()
	if fired.has("chet_xong") and _ct > _moc_xong + 1.5 and not fired.has("bam_lai"):
		# bam nhu nguoi choi: cham man hinh (dien thoai) / bam phim (PC)
		fired["bam_lai"] = true
		Engine.set_meta("da_bam_lai", true)
		var ev
		if dien_thoai:
			ev = InputEventScreenTouch.new()
			ev.position = Vector2(500, 300)
		else:
			ev = InputEventKey.new()
			ev.keycode = KEY_E
		ev.pressed = true
		Input.parse_input_event(ev)
		print("[chet] da bam choi lai")
	if fired.has("bam_lai") and _ct > _moc_xong + 4.0:
		print("[chet] LOI: bam roi ma khong choi lai")
		get_tree().quit()
	if _ct > 30:
		print("[chet] LOI: khong bi tom, quai ", mon.state, " ", mon.pos)
		get_tree().quit()


var _moc_chet := 0.0
var _moc_xong := 0.0


var _qb := 0
var _qt := 0.0


func _quay_chai() -> void:
	# quay video gioi thieu chai thuy tinh (chay voi --write-movie)
	_qt += get_process_delta_time()
	var e := func(a: float, b: float, k: float) -> float:
		k = clampf(k, 0.0, 1.0)
		return a + (b - a) * (k * k * (3.0 - 2.0 * k))
	match _qb:
		0:
			load_house()
			phase = "HOUSE"
			t = 2.0
			locked = false
			fade = 0.0
			cong_i = 99
			inv["torch"] = true
			torch_batt = 150.0
			torch_on = true
			equip("den")
			da_nhac["den"] = true
			da_nhac["pin"] = true
			var c0: Array = ChaiNem.CHO[0]
			for k in 24:
				var a := TAU * k / 24.0
				var q := Vector3(c0[0] + cos(a) * 1.1, 0, c0[2] + sin(a) * 1.1)
				if not blocked(q.x, q.z, 0.0):
					pos = q
					break
			yaw = atan2(-(c0[0] - pos.x), -(c0[2] - pos.z)) + .5
			pitch = -.1
			mon_wake = 999.0
			_qb = 1
			_qt = 0.0
		1:   # nhin quanh roi thay chai, nhat
			var c0: Array = ChaiNem.CHO[0]
			var y_c := atan2(-(c0[0] - pos.x), -(c0[2] - pos.z))
			var p_c := atan2(c0[1] + .1 - (pos.y + 1.6), 1.1)
			yaw = e.call(y_c + .5, y_c, (_qt - .4) / 1.4)
			pitch = e.call(-.1, p_c, (_qt - .4) / 1.4)
			if _qt > 2.6:
				bam_phim("interact")
				_qb = 2
				_qt = 0.0
		2:
			pitch = e.call(pitch, -.05, _qt / 1.2)
			if _qt > 3.2:
				fade = 0.0
				# canh 2: dung o hanh lang, quai dang mo toi
				pos = Vector3(-4.0, 0, 0.0)
				yaw = PI / 2 + .15
				pitch = -.02
				mon.state = "hunt"
				mon_wake = 0.0
				mon.pos = Vector3(-12.3, 0, 0.6)
				mon.target = Vector2(-7.6, 0.0)
				mon.target_tang = 0
				mon.path = null
				mon.alert = 9.0
				_qb = 3
				_qt = 0.0
		3:
			yaw = e.call(PI / 2 + .15, PI / 2, _qt / 1.0)
			pitch = e.call(-.02, .3, (_qt - .9) / .4)
			if _qt > 1.4:
				bam_phim("shoot")
				_qb = 4
				_qt = 0.0
		4:
			pitch = e.call(.3, .02, (_qt - .4) / 1.0)
			if _qt > 7.5:
				get_tree().quit()
	if _qt > 30:
		get_tree().quit()


func _do_nem() -> void:
	# do thu chai roi o dau voi nhieu huong nem (chi de chon canh quay)
	load_house()
	var goc := OS.get_environment("SN18_DO_NEM").split(",")
	pos = Vector3(float(goc[0]), 0, float(goc[1]))
	inv["chai"] = 99
	for yi in range(-6, 7):
		for pi_ in [-.1, .1, .3]:
			yaw = PI / 2 + yi * .2
			pitch = pi_
			equip("chai")
			chai_cd = 0
			nem_chai()
			var b: Dictionary = chai_bay[0]
			var n := 0
			while not chai_bay.is_empty() and n < 400:
				chai_tick(1.0 / 60)
				n += 1
			var m: NutP = chai_manh[chai_manh.size() - 1]
			print("[do] yaw %+.1f pitch %+.1f -> (%.1f, %.2f, %.1f) xa %.1f" % [yi * .2, pi_, m.pos.x, m.pos.y, m.pos.z,
					Vector2(m.pos.x - pos.x, m.pos.z - pos.z).length()])
	get_tree().quit()


var _cb := 0
var _ct2 := 0.0


func _thu_chai() -> void:
	# SN18_CHAI=tien_to : vao thang nha, nhat chai, nem ra xa, xem quai co di toi cho vo khong
	var S := OS.get_environment("SN18_CHAI")
	_ct2 += get_process_delta_time()
	var chup := func(ten: String):
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[chai] chup ", ten)
	match _cb:
		0:
			load_house()
			phase = "HOUSE"
			t = 2.0
			locked = false
			fade = 0.0
			cong_i = 99
			inv["torch"] = true
			torch_batt = 150.0
			torch_on = true
			equip("den")
			for i in ChaiNem.CHO.size():
				var c: Array = ChaiNem.CHO[i]
				var g = ground_at(c[0], c[2], c[1] + .3, .05)
				print("[chai] cho %d san=%s dam=%s nguoi_ket=%s" % [i, g, not _chai_dam(c[0], c[2], c[1] + .1).is_empty(),
						blocked(c[0], c[2], c[1])])
			var c0: Array = ChaiNem.CHO[0]
			var tot := Vector3.ZERO
			for k in 24:                         # tim cho dung trong canh chai
				var a := TAU * k / 24.0
				var q := Vector3(c0[0] + cos(a) * 1.1, 0, c0[2] + sin(a) * 1.1)
				if not blocked(q.x, q.z, 0.0):
					tot = q
					break
			pos = tot
			yaw = atan2(-(c0[0] - pos.x), -(c0[2] - pos.z))
			pitch = atan2(c0[1] + .1 - (pos.y + 1.6), 1.1)
			_cb = 1
			_ct2 = 0.0
		1:
			if _ct2 > 1.0:
				chup.call("1_thay_chai")
				print("[chai] nhac: ", prompt)
				bam_phim("interact")
				_cb = 2
				_ct2 = 0.0
		2:
			if _ct2 > .6:
				print("[chai] so chai=", inv["chai"], " tay R=", holding("R"), " nut=", nhan_nut_ban())
				pitch = -.05
				chup.call("2_cam_chai")
				# quai thuc, dang o phong bep
				mon.state = "wander"
				mon_wake = 0.0
				mon.pos = Vector3(-15.0, 0, 4.0)
				mon.target = null
				pos = Vector3(-6.0, 0, 3.0)
				yaw = PI / 2 - .25          # nhin ve phia tay (x am), lech sang
				pitch = .18
				_cb = 3
				_ct2 = 0.0
		3:
			if _ct2 > .5:
				bam_phim("shoot")
				_cb = 4
				_ct2 = 0.0
		4:
			if _ct2 > .12 and not fired.has("chai_bay_chup"):
				fired["chai_bay_chup"] = true
				chup.call("3_dang_bay")
			if chai_bay.is_empty() and _ct2 > .2:
				if chai_manh.is_empty():
					print("[chai] LOI: khong co chai vo")
					get_tree().quit()
					return
				var m: NutP = chai_manh[chai_manh.size() - 1]
				print("[chai] vo tai ", m.pos, "  quai ", mon.state, " target=", mon.target)
				_cb = 5
				_ct2 = 0.0
		5:
			if _ct2 > 4.0:
				var m: NutP = chai_manh[chai_manh.size() - 1]
				print("[chai] sau 4s quai o ", mon.pos, " cach cho vo ", Vector2(mon.pos.x - m.pos.x, mon.pos.z - m.pos.z).length(),
						" cach nguoi ", Vector2(mon.pos.x - pos.x, mon.pos.z - pos.z).length())
				for k in 16:
					var a := TAU * k / 16.0
					var q := m.pos + Vector3(cos(a) * 1.3, 0, sin(a) * 1.3)
					if not blocked(q.x, q.z, 0.0):
						pos = Vector3(q.x, 0, q.z)
						break
				yaw = atan2(-(m.pos.x - pos.x), -(m.pos.z - pos.z))
				pitch = -.85
				_cb = 6
				_ct2 = 0.0
		6:
			if _ct2 > .4:
				chup.call("4_manh_vo")
				for c in nha.get_children():
					if c is MeshInstance3D and c.visible and c.global_position.distance_to(pos) < 3.0 and c.mesh.get_faces().size() < 2000:
						print("[chai] gan: ", c.name, " ", c.global_position, " tam=", c.mesh.get_faces().size() / 3)
				get_tree().quit()
	if _ct2 > 20:
		print("[chai] LOI ket o buoc ", _cb)
		get_tree().quit()


func _thu() -> void:
	# SN18_THU=tien_to : tu choi qua het cua 1 theo tung buoc, in ket qua, chup anh
	var S := OS.get_environment("SN18_THU")
	_bt += get_process_delta_time()
	var chup := func(ten: String):
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[thu] chup ", ten, "  phase=", phase, "  fps=", Engine.get_frames_per_second())
	var sang := func():
		_b += 1
		_bt = 0.0
	var lo := OS.get_environment("SN18_LUU_O").split(":")
	if lo.size() == 2 and _b == int(lo[0]) and _bt > .5:
		var f := FileAccess.open(lo[1], FileAccess.WRITE)
		f.store_string(JSON.stringify(snapshot()))
		f.close()
		print("[thu] da luu o buoc ", _b)
		get_tree().quit()
		return
	match _b:
		0:
			if _bt > 1.0:
				chup.call("01_nam")
				sang.call()
		1:
			if phase == "WAKE" and t > 5.0 and not fired.has("thu_tay0"):
				fired["thu_tay0"] = true
				chup.call("02a_tay_up")
			if phase == "WAKE" and t > 6.6:
				chup.call("02_tay")
				sang.call()
		2:
			if phase == "JUMP":
				chup.call("03_vuc")
				pos = Vector3(0, 0, -15.0)
				yaw = 0.0
				sang.call()
		3:
			inp["move"] = Vector2(0, 1)
			go["move"] = Vector2(0, 1)
			if phase != "JUMP":
				go["move"] = Vector2.ZERO
				print("[thu] vao cong vuc -> ", phase)
				sang.call()
			elif _bt > 5:
				print("[thu] LOI: khong vao duoc cong vuc, pos ", pos)
				sang.call()
		4:
			if phase == "CONG" and t > 3.6 and sub != null:
				chup.call("04_cong")
				sang.call()
		5:
			if phase == "CONG" and sub != null and total - cong_t > 0.6:
				bam_phim("interact")
			if phase == "HOUSE":
				chup.call("05_nem")
				print("[thu] items ", items.map(func(x): return x["id"]))
				for it in items.duplicate():
					if it["id"] in ["den_nem", "giay_nem"]:
						pickup(it)
				print("[thu] den ", inv["torch"], " tay ", hand, " giay ", co("giay"))
				sang.call()
		6:
			if _bt > 0.5:
				swap_hands()
				doc_mo = true
			if _bt > 1.2:
				chup.call("06_giay")
				doc_mo = false
				swap_hands()
				mo_zoom("khoa_so", cua2)
				zoom["so"] = [1, 7]
				sang.call()
		7:
			if _bt > 0.4 and not fired.has("t7a"):
				fired["t7a"] = true
				zoom["sel"] = 1
				bam_phim("scroll", 1)
			if _bt > 0.8 and not fired.has("t7b"):
				fired["t7b"] = true
				chup.call("07_khoa")
				print("[thu] so tren khoa ", zoom["so"])
				bam_phim("interact")
			if zoom == null:
				print("[thu] cua2 khoa: ", cua2["khoa"], " open ", cua2["open"], " cau_mo ", mon.cau_mo)
				sang.call()
		8:
			inv["batt"] = 2
			co_do("khoa_ket")
			mo_zoom("ket", null)
			bam_phim("interact")
			sang.call()
		9:
			if _bt > 1.2 and zoom != null and zoom["ok"] < 0:
				var so := [7, 4, 1, 9]
				var i: int = zoom["nhap"].size()
				if i < 4:
					zoom["quay"] = so[i]
					zoom["goc"] = -so[i] * TAU / 10
					if i == 3:
						chup.call("08_ket")
					bam_phim("interact")
					_bt = 0.9
			if zoom == null:
				print("[thu] ket mo: ", safe_open, " trong ket ", in_safe.map(func(x): return x["id"]))
				sang.call()
		10:
			if _bt > 1.5:
				for it in in_safe:
					if it in items:
						pickup(it)
				print("[thu] sung ", inv["gun"], " dan ", inv["ammo"], " hop ", inv["box"], " tay ", hand)
				mon.state = "hunt"
				mon.tang = tang_minh()
				pos = Vector3(-8.0, pos.y if tang_minh() == 0 else 0.0, 0.3)
				pos.y = 0.0
				mon.tang = 0
				mon.pos = Vector3(-13.0, 0, 0.3)
				mon.cau = null
				sang.call()
		11:
			var v := mon.pos - eye_pos()
			yaw = atan2(-v.x, -v.z)
			pitch = -0.05
			if _bt > 0.25 and mon.state != "dead":
				bam_phim("shoot")
				_bt = 0.0
			if mon.state == "dead" or dead_t > 0:
				chup.call("09_ban")
				print("[thu] quai ", mon.state, " hp ", mon.hp, " chet minh ", dead_t > 0)
				sang.call()
		12:
			if xac != null and xac["nga"] > 2.0:
				chup.call("10_xac")
				var c0 := xac_diem(Vector3(0, .9, 0))
				var hv := Vector3(pos.x - c0.x, 0, pos.z - c0.z).normalized()
				pos = c0 + hv * 1.3
				pos.y = xac["nen"]
				var v := xac_diem(Vector3(0, .9, 0)) - eye_pos()
				yaw = atan2(-v.x, -v.z)
				pitch = atan2(v.y, Vector2(v.x, v.z).length())
				sang.call()
		13:
			if _bt > 0.3:
				print("[thu] nhac: ", prompt, " pos ", pos, " xac ", xac_diem(Vector3(0, .9, 0)))
				bam_phim("interact")
				sang.call()
		14:
			if not khoa_xac and _bt > 0.5:
				print("[thu] lat xong, nhac: ", prompt)
				bam_phim("interact")
				sang.call()
		15:
			if xac["moi"] > 5.2 and not fired.has("chup_moi"):
				fired["chup_moi"] = true
				chup.call("11_moi")
			if xac["xong"]:
				print("[thu] tim ", co("tim"), " tay ", hand)
				pos = Vector3(gate_pt.x - 1.6, 0, gate_pt.z)
				yaw = -PI / 2
				pitch = -0.1
				sang.call()
		16:
			if _bt > 0.5:
				chup.call("12_tim")
				print("[thu] nhac: ", prompt)
				bam_phim("interact")
				sang.call()
		17:
			if _bt > 0.5:
				print("[thu] cong mo ", gate_open)
				go["move"] = Vector2(0, 1)
			if phase != "HOUSE":
				go["move"] = Vector2.ZERO
				sang.call()
		18:
			if phase == "DUONG" and t > 2.0:
				chup.call("13_duong")
				pos = Vector3(0, 0, -18.6)
				yaw = 0.0
				go["move"] = Vector2(0, 1)
				sang.call()
		19:
			if xong != "":
				print("[thu] HET: xong=", xong)
				chup.call("14_het")
				get_tree().quit()
	if _bt > 40:
		print("[thu] LOI: ket o buoc ", _b, " phase ", phase)
		get_tree().quit()
