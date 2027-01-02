extends Cua3Goc
# CUA 4: buoc qua cong -> bo xuong phu phep hai khau sung -> di het con duong do ->
# dong co: Vat Te chom len bop vo ong Xuong -> danh nhau 3 giai doan -> hoa tro,
# chia khoa -> cong moi. Chep tu class Chapter4 cua sinhnhat18.py.

const TEN4 := {"den": "Đèn pin", "sung": "Súng lục bạc", "sg": "Shotgun", "khoa": "Chìa khoá"}
const MESH_CUA := ["legL", "legR", "armL", "armR", "pelvis", "spine", "ribs"]

var c4: Khu
var pet: Ghep4
var snap0 = null
var nhanh := 1.0
var eye_ep = null
var ban_cd := 0.0
var bat_tu := 0.0
var mau := 100
var giup_t := 0.0
var da_giup := false
var suc_t := 0.0
var vien_k := 0.0
var mau_man := 0.0
var _sg := 0
var vun: Array = []
var khoi_t = null
var _khoi_o := Vector3.ZERO
var ct := 0.0
var seq_i := 0
var seq: Array = []
var tan_t := 0.0
var khoa_ra := false
var cong_y := -6.0
var vo_t = null
var _sk0 = null
var _vo_dir := Vector3.ZERO
var _chay := false
# vong ma phap
var pb := "den"
var pt := 0.0
var _dt_phep := 0.0
var phep_e := 1.0
var sk_ng := 0.0
var sk_eo := 0.0
var dua_k := 0.0
var dua_loai := "luc"
var no_tu: Array = []
var _noi1 := false
var _noi2 := false
var _nhat := false
var _nhat_t := 0.0
var _cam := false
var _chia_t := 0.0
var _dat_cho: Array = []
var sv := {}                    # 'luc'/'sg' -> NutP khau sung dang dung (nguyen / vo)
var sk_khoanh: NutP
var manh_xuong: Array = []
var khoi4: Array = []
var _khoi_to := 1.0
var choang4 := 0.0
var vach: Array = []
var _am_c := -1.0
# 4 cot da quanh san (Khoi): kich hoat lan luot -> chay nhanh / cot troi giang / hoi mau / quai pha cot
const COT_TANG := 1.2           # cot 1: chay nhanh hon 20%
const COT_TANG_LAU := 5.0
const COT_CHOANG := 5.0         # cot 2: cot tu troi dap trung, choang 5 giay
const COT_MAU := 25             # cot 3: +25 mau
const COT_R := 2.4              # dung gan bao nhieu thi kich hoat duoc
var cot4: Array = []            # {o: Vector2, than, chu, bat, vo, box}
var cot_dem := 0
var cot_cho: Array = []         # hieu ung cho quai thoat trang thai bien hinh moi ap duoc ("roi" / [4, i])
var tang_t := 0.0
var cot_roi: NutP = null
var roi_t := -1.0
var roi_o := Vector2.ZERO
var manh_da: Array = []
# lam lai tran (12/2026): mau goc Vat Te (chinh bang bot thu), vong lua co lai o giai doan 3
const HP_MAC_DINH := 2400.0    # Khoi: mau Vat Te (da tinh ca phan them vi cot da)
# chet lan dau: hoi "Ban co thay game kho qua khong?" -> doi mau Vat Te
const KHO_CHON := [["Quá khó", 2000.0], ["Ổn mà", 2500.0], ["Dễ mà", 3000.0]]
const KHO_RAT := ["Quá khó rồi", 1500.0]   # chet lan 3: hoi lai, them dong nay
var kho_hp := 0.0               # mau Vat Te nguoi choi da chon (0 = chua chon)
var _hoi_lop: CanvasLayer = null
var _hoi_lan3 := false
const MAU_NG := 300
const GIUP_MAU := 10           # Ong Xuong giup: hoi 10 mau
const GIUP_NHANH := 1.15       # ... va chay nhanh them 15%
const LUA_R0 := 38.0             # ban kinh vong lua luc dau (= mep san)
const LUA_R1 := 21.0             # giai doan 3 co lai toi day
const LUA_CO := 1.1              # met moi giay
const LUA_DOT := 8               # dung ngoai vong lua: mat 8 mau moi nua giay
var lua_r := LUA_R0
var lua_nd: NutP = null
var _dot_t := 0.0
var _bao_lua := false


func bat_dau() -> void:
	nut_hien = []
	so_cua = 4
	area = "pet"
	K = JSON.parse_string(FileAccess.get_file_as_string("res://du_lieu/hang.json"))
	c4 = Khu.new()
	c4.dung_visible = true
	add_child(c4)
	c4.nap("c4", sh)
	khu = c4
	N = c4.N
	am.nap_bang("c4")
	for k in c4.D["lights"]:
		L[k] = den_tu(c4.D["lights"][k])
	W = giai(c4.D["W"])
	for k in ["vmHand", "vmBang"]:
		vms.append(N[k])
	for k in ["luc", "sgp", "flash", "chop"]:
		vms.append(N["vm_ben." + k + "R"])
		vms.append(N["vm_ben." + k + "L"])
	vms.append(N["vm_dua.luc"])
	vms.append(N["vm_dua.sg"])
	for nd in vms:
		nd.vm = true
		nd.visible = false
	for bid in MESH_CUA:
		skel[bid] = N["skel." + bid]
	sk_skull = N["sk_skull"]
	sk_jaw = N["sk_jaw"]
	sk_neck = N["sk_neck"]
	sk_khoanh = N["sk_khoanh"]
	sv = {"luc": N["sung_vat.luc"], "sg": N["sung_vat.sg"]}
	for i in 28:
		manh_xuong.append(N["manh_xuong.%d" % i])
	for i in 12:
		khoi4.append(N["khoi4.%d" % i])
	for i in 3:
		vach.append(N["vach.%d" % i])
	K["C4G_HP"] = HP_MAC_DINH
	K["C4_MAU_NG"] = MAU_NG          # Khoi: mau nguoi choi cua 4 gap 3 (100 -> 300)
	if OS.get_environment("SN18_C4_HP") != "":        # (thu can bang) doi mau Vat Te
		K["C4G_HP"] = float(OS.get_environment("SN18_C4_HP"))
	pet = Ghep4.new(N, K, Vector2(K["C4_SAN_CX"], K["C4_SAN_CZ"] + 12.0), c4)
	tao_cot4()
	if Mang.on:
		pet.mang_k = MANG_NHANH
	mau = int(K["C4_MAU_NG"])
	inv = {"torch": false, "batt": 0, "sung_phep": false, "sg": false, "khoa": false}
	var s = Luu.snap
	snap0 = s.duplicate(true) if s is Dictionary else null
	var vi: Dictionary = {}
	if s is Dictionary and s.get("inv") is Dictionary:
		vi = s["inv"]
	for k in ["torch", "batt"]:
		if vi.has(k):
			inv[k] = vi[k]
	torch_batt = float(vi.get("torch_batt", 150.0))
	torch_on = false
	hL = "den" if inv["torch"] else null
	hR = null
	eye_h = K["C4_EYE_STAND"]
	on_ground = true
	coyote = K["C4_COYOTE"]
	zone = "duong"
	bat_dau_phep()
	phep_tick(0.0, false)
	thanh_do()
	# restore
	if s is Dictionary:
		for k in inv:
			if vi.has(k):
				inv[k] = vi[k]
		hL = "den" if inv["torch"] else null
		hR = "sung" if inv["sung_phep"] else null
		deaths = int(s.get("deaths", 0))
		if inv["sung_phep"] and phase == "PHEP":
			inv["sg"] = true
			vao_duong(true)
		if s.has("kho_hp"):
			kho_hp = float(s["kho_hp"])
			K["C4G_HP"] = kho_hp
			pet.hp = kho_hp
		if s.get("danh", false) and Luu.da_chet and not Mang.on:
			var hoi3: bool = deaths >= 3 and not s.get("hoi3", false)
			vao_thang_tran(not s.has("kho_hp") or hoi3)


func snapshot():
	var d := inv.duplicate()
	d["torch_batt"] = torch_batt
	return {"stage": "pet", "inv": d, "deaths": deaths}


# ------------------------------------------------------------ do dac
func co(k: String) -> bool:
	return hL == k or hR == k


func thanh_do() -> void:
	slots = [{"id": "tay", "label": "Trống", "have": true}]
	for pr in [["den", "den", inv["torch"]], ["sung", "sung", inv["sung_phep"]], ["sg", "shotgun", inv["sg"]],
			["khoa", "khoa_ket", inv["khoa"]]]:
		slots.append({"id": pr[1], "k": pr[0], "label": TEN4[pr[0]], "have": bool(pr[2])})
	var idx := {}
	for i in slots.size():
		idx[slots[i].get("k", slots[i]["id"])] = i
	hand = {"L": idx.get(hL if hL != null else "tay", 0), "R": idx.get(hR if hR != null else "tay", 0)}


func ds_do() -> Array:
	var out := [null]
	if inv["torch"]:
		out.append("den")
	if inv["sung_phep"]:
		out.append("sung")
	if inv["sg"]:
		out.append("sg")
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
	thanh_do()
	if i >= slots.size() or not slots[i]["have"]:
		return
	var id: String = slots[i].get("k", slots[i]["id"])
	if hand["R"] == i:
		if id == "den":
			if torch_batt < 30 and inv["batt"] > 0:
				inp["battery"] = true
			else:
				inp["torch"] = true
		elif id == "sung" or id == "sg":
			inp["reload"] = true
		return
	var ds := ds_do()
	var j := ds.find(null if id == "tay" else id)
	if j >= 0:
		inp["slot"] = j + 1


func gun_hand():
	return "R" if sung_dang_cam() != null else null


func sung_dang_cam():
	for k in [hR, hL]:
		if k in ["sung", "sg"]:
			return k
	return null


# ------------------------------------------------------------ va cham
func blocked4(x: float, z: float, y: float) -> bool:
	for b in W["boxes"]:
		if overlap(b, x, z, K["C4_BODY_R"]) and y < b[4] - K["C4_STEP"]:
			return true
	return false


func ground4(x: float, z: float, y: float) -> float:
	var gr := 0.0
	for b in W["boxes"]:
		if b[4] > gr and b[4] <= y + K["C4_STEP"] + .001 and overlap(b, x, z, K["C4_FOOT_R"]):
			gr = b[4]
	return gr


# ------------------------------------------------------------ bo xuong
func sync_skel4(dt: float, di = null) -> void:
	if skel_gone:
		return
	for nd in skel_nodes():
		nd.Rm = null
	skel_root.y = 0.0
	if sk_khoanh.visible:
		sk_khoanh.visible = false
		skel["legL"].visible = true
		skel["legR"].visible = true
	if di != null:
		var dx: float = di.x - skel_root.x
		var dz: float = di.y - skel_root.z
		var d := Vector2(dx, dz).length()
		if d > .4:
			skel_root.x += dx / d * 2.3 * dt
			skel_root.z += dz / d * 2.3 * dt
			skel_step += dt * 4.0
			skel_yaw += quay(atan2(dx, dz) - skel_yaw) * minf(1.0, dt * 3.0)
			skel_walk = true
		else:
			skel_walk = false
	var sw := sin(skel_step) * (.42 if skel_walk else 0.0)
	for bid in skel:
		var nd: NutP = skel[bid]
		var sk: Array = K["NG_SKEL"][bid]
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
	sk_skull.pos = p
	sk_jaw.pos = Vector3(p.x, p.y - .064, p.z)
	sk_skull.yaw = skel_yaw
	sk_jaw.yaw = skel_yaw
	var kt := minf(1.0, talk / 0.30) if talk > 0 else 0.0
	sk_jaw.pitch = .26 * kt * absf(sin(total * 12.0))
	sk_neck.pos = skel_at(K["NG_NECK_AT"])
	sk_neck.yaw = skel_yaw
	L["holy_light"]["pos"] = Vector3(skel_root.x, 1.30, skel_root.z)


func doi_khu(k: String) -> void:
	zone = k
	for nd in skel_nodes():
		nd.zone = k


func _sk_M(chan := false) -> Basis:
	var Rn := rot_y(skel_yaw) * rot_x(sk_ng)
	return Rn if chan else Rn * rot_x(sk_eo)


func _sk_T(o: Vector3, chan := false) -> Vector3:
	var hc := k3("C4_SK_HONG_C")
	var Rn := rot_y(skel_yaw) * rot_x(sk_ng)
	return skel_root + Rn * hc + _sk_M(chan) * (o - hc)


func skel_pose(nghieng := 0.0, tay_r = null, tay_l = null, chan := 0.0, buoc := 0.0, khoanh := false,
		eo := 0.0) -> void:
	sk_ng = nghieng
	sk_eo = eo
	var root := skel_root
	var sw := sin(skel_step) * .42 * buoc
	for bid in skel:
		var nd: NutP = skel[bid]
		var sk: Array = K["NG_SKEL"][bid]
		var Rd := rot_y(sk[1]) * rot_x(sk[2])
		var o := a3(sk[0])
		var Rj = null
		var pv = null
		if bid == "armR" and tay_r != null:
			Rj = tay_r
			pv = k3("DN_SK_VAI_R")
		elif bid == "armL" and tay_l != null:
			Rj = tay_l
			pv = k3("DN_SK_VAI_L")
		elif bid in ["legL", "legR"] and chan != 0.0:
			Rj = rot_x(chan)
			pv = k3("DN_SK_HONG_L" if bid == "legL" else "DN_SK_HONG_R")
		elif buoc != 0.0 and bid in ["legL", "legR", "armL", "armR"]:
			var s := 1.0 if bid in ["legL", "armR"] else -1.0
			Rj = rot_x(s * sw)
			pv = k3({"legL": "DN_SK_HONG_L", "legR": "DN_SK_HONG_R", "armL": "DN_SK_VAI_L",
					"armR": "DN_SK_VAI_R"}[bid])
		var la_chan: bool = bid in ["legL", "legR"]
		var M := _sk_M(la_chan)
		if Rj == null:
			nd.Rm = M * Rd
			nd.pos = _sk_T(o, la_chan)
		else:
			nd.Rm = M * Rj * Rd
			nd.pos = _sk_T(pv + Rj * (o - pv), la_chan)
		if buoc != 0.0:
			nd.pos.y += absf(sin(skel_step)) * .03
	var Rr := _sk_M()
	var p := _sk_T(a3(K["NG_SKULL_ON"]))
	sk_skull.pos = p
	sk_skull.Rm = Rr
	var kt := minf(1.0, talk / 0.30) if talk > 0 else 0.0
	sk_jaw.pos = p + Rr * Vector3(0, -.064, 0)
	sk_jaw.Rm = Rr * rot_x(.26 * kt * absf(sin(total * 12.0)))
	sk_neck.pos = _sk_T(a3(K["NG_NECK_AT"]))
	sk_neck.Rm = Rr
	L["holy_light"]["pos"] = Vector3(root.x, root.y + 1.30, root.z)
	sk_khoanh.visible = khoanh
	skel["legL"].visible = not khoanh
	skel["legR"].visible = not khoanh
	if khoanh:
		sk_khoanh.pos = root
		sk_khoanh.Rm = rot_y(skel_yaw)


func skel_tay4(dich: Vector3, ben := "R") -> Basis:
	var Rr := _sk_M()
	var vai := _sk_T(k3("DN_SK_VAI_R" if ben == "R" else "DN_SK_VAI_L"))
	var d := Rr.transposed() * (dich - vai)
	d = d / maxf(1e-4, d.length())
	return huong_toi(d) * rot_x(PI / 2)


func skel_ban_tay4(Rj: Basis, ben := "R") -> Vector3:
	var pv := k3("DN_SK_VAI_R" if ben == "R" else "DN_SK_VAI_L")
	return _sk_T(pv + Rj * Vector3(0, -.62, 0))


func skel_tay_tron(dich: Vector3, k: float, ben := "R"):
	if k <= 0:
		return null
	var vai := _sk_T(k3("DN_SK_VAI_R" if ben == "R" else "DN_SK_VAI_L"))
	var nghi := vai + Vector3(0, -.6, 0)
	return skel_tay4(nghi + (dich - nghi) * minf(1.0, k), ben)


func skel_mat(x: float, z: float, dt := -1.0, toc := 5.0) -> float:
	var want := atan2(x - skel_root.x, z - skel_root.z)
	if dt < 0:
		skel_yaw = want
		return 0.0
	var dy := quay(want - skel_yaw)
	skel_yaw += dy * minf(1.0, dt * toc)
	return absf(dy)


func skel_di_toi(x: float, z: float, dt: float, toc := 1.6) -> bool:
	var dx := x - skel_root.x
	var dz := z - skel_root.z
	var d := Vector2(dx, dz).length()
	if d < .08:
		return true
	var b := minf(d, toc * dt)
	skel_root.x += dx / d * b
	skel_root.z += dz / d * b
	skel_mat(x, z, dt, 6.0)
	skel_step += dt * 4.4
	return false


func truoc_mat4(xa := 1.15) -> Vector2:
	var c := k2("C4_VONG_PHEP")
	var dx := c.x - pos.x
	var dz := c.y - pos.z
	var d := Vector2(dx, dz).length()
	if d == 0:
		d = 1.0
	return Vector2(pos.x + dx / d * xa, pos.z + dz / d * xa)


func diem_dua() -> Vector3:
	return eye_pos() + Rcam() * Vector3(0, -.16, -.62 - .12 * dua_k)


# ------------------------------------------------------------ vong ma phap
func bat_dau_phep() -> void:
	phase = "PHEP"
	doi_khu("duong")
	pb = "den"
	pt = 0.0
	var sp := k2("C4_SPAWN")
	pos = Vector3(sp.x, 0, sp.y)
	yaw = PI
	pitch = -0.02
	white = 1.0
	var sd := k2("C4_SKEL_DUNG")
	skel_root = Vector3(sd.x, 0, sd.y)
	var vp := k2("C4_VONG_PHEP")
	skel_mat(vp.x, vp.y)
	sk_ng = 0.0
	sk_eo = 0.0
	dua_k = 0.0
	eye_ep = null
	objective = ""
	phep_e = 1.0
	for k in sv:
		sv[k].visible = false


func quy(k: float) -> Dictionary:
	skel_root.y = -K["C4_NGOI_H"] * k
	sk_ng = .14 * k
	var khoanh := k >= .75
	return {"nghieng": .14 * k, "chan": 0.0 if khoanh else 1.35 * minf(1.0, k / .75), "khoanh": khoanh}


func cam_giu(ben: String, xa := .55, cao := 1.06, ra := .17) -> Vector3:
	var sx := ra if ben == "R" else -ra
	return skel_root + Vector3(0, cao, 0) + rot_y(skel_yaw) * Vector3(sx, 0, xa)


func sung_trong_tay(ten: String, ben: String, Rj: Basis, ngang := false) -> void:
	var nd: NutP = sv[ten]
	nd.visible = true
	nd.pos = skel_ban_tay4(Rj, ben)
	if ngang:
		var gg := PI / 2 if ben == "R" else -PI / 2
		nd.Rm = rot_y(skel_yaw + gg)
	else:
		nd.Rm = rot_y(skel_yaw + PI) * rot_x(.25)


func t_qua(moc: float) -> bool:
	return pt - _dt_phep < moc and moc <= pt


func sang_buoc(b: String) -> void:
	pb = b
	pt = 0.0


func vm_dua_hien(loai: String) -> void:
	dua_loai = loai
	N["vm_dua.luc"].visible = loai == "luc"
	N["vm_dua.sg"].visible = loai == "sg"


func phep_tick(dt: float, bam: bool) -> void:
	_dt_phep = dt
	pt += dt
	var tt := pt
	var vong: NutP = N["vong_phep"]
	var vp := k2("C4_VONG_PHEP")
	var cx := vp.x
	var cz := vp.y
	var dau_sk := Vector3(skel_root.x, skel_root.y + 1.15, skel_root.z)
	prompt = ""
	var tay_r = null
	var tay_l = null
	var tu := {"nghieng": 0.0, "chan": 0.0, "khoanh": false}
	var buoc := 0.0
	vong.dat_em(phep_e * (1.0 + .15 * sin(total * 3.0)))
	if pb == "den":
		tu = quy(1.0)
		tay_r = skel_tay_tron(Vector3(cx + .2, .25, cz), .55, "R")
		tay_l = skel_tay_tron(Vector3(cx - .2, .25, cz), .55, "L")
		if tt > 1.0:
			ngoanh(Vector3(cx + .5, .8, cz), dt, 1.3)
		if tt > 3.0 and dlg == null and not _noi1:
			_noi1 = true
			var S := "Bộ Xương"
			start_dialog([[S, "Ta nhớ ra cái này là cái gì rồi."],
					[S, "Đưa hết súng của ngươi đây cho ta."]], sang_buoc.bind("dung"))
		if dlg != null and dlg["i"] == 1:
			skel_mat(pos.x, pos.z, dt, 2.5)
	elif pb == "dung":
		tu = quy(1.0 - sm(tt / .9))
		if tt > .9:
			var x := truoc_mat4(2.0)
			var toi := skel_di_toi(x.x, x.y, dt)
			buoc = 0.0 if toi else 1.0
			if toi:
				skel_mat(pos.x, pos.z, dt)
				if tt > 2.0:
					sang_buoc("cho1")
		ngoanh(dau_sk, dt, 2.0)
	elif pb == "cho1":
		skel_mat(pos.x, pos.z, dt)
		ngoanh(dau_sk, dt, 2.0)
		prompt = "[E]  Đưa súng"
		if bam and tt > .3:
			sang_buoc("dua1")
			vm_dua_hien("luc")
	elif pb in ["dua1", "dua2"]:
		var ben := "R" if pb == "dua1" else "L"
		ngoanh(dau_sk, dt, 2.0)
		var xa := 2.0 - .85 * sm((tt - .15) / .45) * (1 - sm((tt - 1.0) / .45))
		var x := truoc_mat4(xa)
		skel_root.x = x.x
		skel_root.z = x.y
		skel_mat(pos.x, pos.z)
		dua_k = sm(tt / .5) * (1 - sm((tt - .95) / .4))
		var diem := diem_dua()
		if pb == "dua2":
			tay_r = skel_tay4(cam_giu("R"), "R")
			sung_trong_tay("luc", "R", tay_r, true)
		var k_tay := sm((tt - .3) / .5) if tt < .95 else 1.0
		var giu := cam_giu(ben)
		var dich := diem if tt < .95 else diem + (giu - diem) * sm((tt - .95) / .5)
		var Rj = skel_tay_tron(dich, k_tay, ben)
		if ben == "R":
			tay_r = Rj
		else:
			tay_l = Rj
		if tt >= .9:
			N["vm_dua.luc"].visible = false
			N["vm_dua.sg"].visible = false
			if Rj != null:
				sung_trong_tay(dua_loai, ben, Rj, true)
		if t_qua(.9):
			play("gat", .8)
		if pb == "dua1" and tt > 1.45:
			sang_buoc("dua2")
			vm_dua_hien("sg")
		elif tt > 1.6 and pb == "dua2":
			sang_buoc("dat")
	elif pb == "dat":
		var sd := k2("C4_SKEL_DUNG")
		var k_quy := sm((tt - 2.2) / .8)
		if tt < 2.2:
			var toi := skel_di_toi(sd.x, sd.y, dt)
			buoc = 0.0 if toi else 1.0
		else:
			skel_mat(cx, cz, dt)
		tu = quy(k_quy)
		var k_ha := sm((tt - 3.0) / .9)
		var cho := {"luc": Vector3(cx + .28, .05, cz + .22), "sg": Vector3(cx - .22, .05, cz + .22)}
		var giu_r := cam_giu("R")
		var giu_l := cam_giu("L")
		tay_r = skel_tay4(giu_r + (cho["luc"] - giu_r) * k_ha, "R")
		tay_l = skel_tay4(giu_l + (cho["sg"] - giu_l) * k_ha, "L")
		if tt < 3.9:
			sung_trong_tay("luc", "R", tay_r, true)
			sung_trong_tay("sg", "L", tay_l, true)
		else:
			for ten in ["luc", "sg"]:
				var nd: NutP = sv[ten]
				nd.pos = cho[ten]
				nd.Rm = rot_y(.4 if ten == "luc" else -.3) * rot_z(PI / 2)
		if t_qua(3.9):
			play("gat", .6)
		ngoanh(Vector3(cx, .6, cz), dt, 1.5)
		if tt > 4.6:
			sang_buoc("doc")
			noi("Bộ Xương", "{CHU}", 4.0)
			play("rumble", .6)
	elif pb == "doc":
		tu = quy(1.0)
		tay_r = skel_tay4(Vector3(cx + .25, .9, cz + .1), "R")
		tay_l = skel_tay4(Vector3(cx - .25, .9, cz + .1), "L")
		var k := sm(tt / 4.4)
		phep_e = 1.0 + 4.0 * k
		L["phep_light"]["pos"] = Vector3(cx, .6, cz)
		L["phep_light"]["it"] = 3.2 * k * (1 + .25 * sin(total * 23))
		# (Khoi) doc phep thi man hinh khong rung
		ngoanh(Vector3(cx, .5, cz), dt, 1.5)
		if t_qua(2.4):
			play("rumble", .9)
		if tt > 3.9:                              # gan doc xong thi no tung nhu bom
			sang_buoc("no")
			no_tu = [pos, skel_root]
			play("no", 1.0)
			play("rumble", 1.0)
			play("crack", 1.0)
			play("dam", 1.0)
			play("u_tai", .8)
			flash = 1.0
			white = .45
			red = maxf(red, .25)
			shake = .10
			choang4 = 1.0
			phep_e = 0.0
			L["phep_light"]["col"] = Vector3(1.0, .62, .25)
			for nd in khoi4:
				nd.zone = ""
			khoi_t = 0.0
			_khoi_o = Vector3(cx, 0, cz)
			_khoi_to = 1.45
			for ten in ["luc", "sg"]:
				var cu: NutP = sv[ten]
				var moi: NutP = N["sung_vo." + ten]
				moi.pos = cu.pos
				moi.Rm = cu.Rm
				moi.visible = true
				cu.visible = false
				sv[ten] = moi
	elif pb == "no":
		var p0: Vector3 = no_tu[0]
		var s0: Vector3 = no_tu[1]
		var k := sm(tt / .45)
		var d := Vector3(p0.x - cx, 0, p0.z - cz)
		d = d / maxf(1e-3, d.length())
		var dich := p0 + d * 2.1
		if not blocked4(dich.x, dich.z, 0.0):
			var q := p0 + (dich - p0) * k
			pos.x = q.x
			pos.z = q.z
		var dung := sm((tt - 4.2) / 1.4)
		var ES: float = K["C4_EYE_STAND"]
		eye_ep = ES + (.32 - ES) * sm(tt / .5) * (1 - dung)
		# lua bung roi tat dan
		L["phep_light"]["pos"] = Vector3(cx, 1.0 + tt * .8, cz)
		L["phep_light"]["it"] = 14.0 * exp(-tt * 2.2) * (1.0 + .3 * sin(total * 31))
		# choang giong bi nem vao cot
		if tt < 4.2:
			choang4 = maxf(choang4 - dt * .03, .9 - .1 * tt / 4.2)
			pitch += (.85 - .3 * sm(tt / 3.0) + .05 * sin(total * 1.1) - pitch) * minf(1.0, dt * 4)
			yaw += dt * .10 * sin(total * .7)
			fade = (.16 + .12 * sin(tt * 2.4)) * (1.0 - sm(tt / 4.0))
			if t_qua(1.0):
				play("heart", .7)
			if t_qua(2.6):
				play("heart", .5)
		else:
			choang4 = .75 * (1.0 - sm((tt - 4.2) / 2.0)) + .0
			ngoanh(Vector3(cx, .4, cz), dt, 1.6)
			if t_qua(4.4):
				play("breath", .7)
		var sdv := Vector3(s0.x - cx, 0, s0.z - cz)
		sdv = sdv / maxf(1e-3, sdv.length())
		var ks := sm(tt / .5)
		var day := sm((tt - 4.6) / 1.0)
		skel_root.x = s0.x + sdv.x * .75 * ks
		skel_root.z = s0.z + sdv.z * .75 * ks
		skel_root.y = .02 * (1 - day)
		tu = {"nghieng": -1.45 * ks * (1 - day), "chan": 0.0, "khoanh": false}
		if tt > 6.2:
			eye_ep = null
			choang4 = 0.0
			fade = 0.0
			L["phep_light"]["it"] = 0.0
			sang_buoc("nhat")
	elif pb == "nhat":
		var g_l: Vector3 = sv["luc"].pos
		if not _nhat:
			var toi := skel_di_toi(cx, cz + .55, dt)
			buoc = 0.0 if toi else 1.0
			if toi:
				skel_mat(cx, cz, dt)
				_nhat_t += dt
				var c := sm(_nhat_t / .6) * (1 - sm((_nhat_t - 1.0) / .6))
				tu = {"nghieng": 0.0, "chan": 0.0, "eo": 1.15 * c, "khoanh": false}
				sk_ng = 0.0
				sk_eo = tu["eo"]
				skel_root.y = -.18 * c
				if not _cam:
					_dat_cho = [g_l, sv["sg"].pos]
					tay_r = skel_tay_tron(g_l, c * 1.4, "R")
					tay_l = skel_tay_tron(sv["sg"].pos, c * 1.4, "L")
				else:
					var k := 1.0 - c
					var a_r: Vector3 = _dat_cho[0]
					var a_l: Vector3 = _dat_cho[1]
					tay_r = skel_tay4(a_r + (cam_giu("R") - a_r) * k, "R")
					tay_l = skel_tay4(a_l + (cam_giu("L") - a_l) * k, "L")
				if _nhat_t > .7:
					_cam = true
				if _nhat_t > 1.7:
					_nhat = true
					pt = 0.0
			if _cam:
				if tay_r == null:
					tay_r = skel_tay4(cam_giu("R"), "R")
				if tay_l == null:
					tay_l = skel_tay4(cam_giu("L"), "L")
				sung_trong_tay("luc", "R", tay_r, true)
				sung_trong_tay("sg", "L", tay_l, true)
		else:
			skel_root.y = 0.0
			var x := truoc_mat4(2.1)
			var toi := skel_di_toi(x.x, x.y, dt)
			buoc = 0.0 if toi else 1.0
			if toi:
				skel_mat(pos.x, pos.z, dt)
			var Ry := rot_y(skel_yaw)
			var nguc := skel_root + Vector3(0, .95, 0)
			if toi:
				_chia_t += dt
			var k := sm(_chia_t / .8)
			var xa := .40 + .22 * k
			tay_r = skel_tay4(nguc + Ry * Vector3(.17, .16, xa), "R")
			tay_l = skel_tay4(nguc + Ry * Vector3(-.17, .02, xa), "L")
			sung_trong_tay("luc", "R", tay_r, true)
			sung_trong_tay("sg", "L", tay_l, true)
			ngoanh(dau_sk, dt, 2.0)
			if toi and dlg == null and not _noi2:
				_noi2 = true
				var S := "Bộ Xương"
				start_dialog([[S, "Đó, phù phép xong rồi."],
						[S, "Ta cũng chả biết nó làm được gì nữa. Chắc là vô hạn đạn, hoặc là tăng dame, hoặc cũng có thể cả hai đó."]],
						nhan_sung)
	if phase == "PHEP":
		skel_pose(tu["nghieng"], tay_r, tay_l, tu["chan"], buoc, tu.get("khoanh", false), tu.get("eo", 0.0))


func nhan_sung() -> void:
	inv["sung_phep"] = true
	inv["sg"] = true
	hR = "sung"
	for k in ["sung_vat.luc", "sung_vat.sg", "sung_vo.luc", "sung_vo.sg"]:
		N[k].visible = false
	play("chime", .9)
	toast("Súng lục bạc + shotgun đã phù phép. Không bao giờ hết đạn.", 4.5)
	L["phep_light"]["it"] = 0.0
	L["phep_light"]["col"] = Vector3(1.0, .19608, .14118)
	_khoi_to = 1.0
	for nd in khoi4:
		nd.bo_em()
		nd._vat_rieng().set_shader_parameter("nhan_mau", Vector3.ONE)
	eye_ep = null
	vao_duong(false)


func vao_duong(dich_chuyen := true) -> void:
	phase = "DUONG"
	doi_khu("duong")
	if dich_chuyen:
		white = 1.0
		var sp := k2("C4_DU_SPAWN")
		pos = Vector3(sp.x, 0, sp.y)
		yaw = PI
		pitch = -0.02
		skel_root = Vector3(1.4, 0.0, sp.y + 1.6)
		skel_yaw = PI
	for k in ["sung_vat.luc", "sung_vat.sg", "sung_vo.luc", "sung_vo.sg", "vm_dua.luc", "vm_dua.sg"]:
		N[k].visible = false
	N["vong_phep"].dat_em(.25)
	objective = "Đi hết con đường đỏ"
	play("rumble", .7)


func vao_san() -> void:
	phase = "NUOT"
	doi_khu("san")
	white = 1.0
	sub = null
	ct = 0.0
	seq_i = 0
	vo_t = null
	var sp := k2("C4_SAN_SPAWN")
	pos = Vector3(sp.x, 0, sp.y)
	yaw = PI
	pitch = 0.0
	skel_root = Vector3(1.1, 0.0, sp.y + 2.4)
	skel_yaw = PI
	objective = ""
	pet.state = "an"
	pet.hide()
	var S := "Bộ Xương"
	seq = [[1.6, func() -> void:
		start_dialog([["", "Ông Xương này, sao ông lại chỉ còn mỗi bộ xương vậy?"],
				["", "Còn người đàn ông trong ký ức lúc nãy… là sao?"],
				[S, "Chuyện đó à…"],
				[S, "Ta từng là—"]], bat_dau_vo)]]


func bat_dau_vo() -> void:
	vo_t = 0.0


func nuot_tick(dt: float, px: float, pz: float) -> void:
	ct += dt
	while seq_i < seq.size() and ct >= seq[seq_i][0]:
		seq[seq_i][1].call()
		seq_i += 1
	var P := pet
	vun_tick(dt)
	khoi4_tick(dt)
	if vo_t == null:
		sync_skel4(dt)
		skel_mat(px, pz, dt, 3.0)
		if ct > .6:
			ngoanh(Vector3(skel_root.x, 1.45, skel_root.z), dt, 2.2)
		return
	var t0: float = vo_t
	vo_t += dt
	var tt: float = vo_t
	var q := func(x: float) -> bool: return t0 < x and x <= tt
	if _sk0 == null:
		_sk0 = skel_root
		var d := Vector3(skel_root.x - px, 0, skel_root.z - pz)
		d = d / maxf(1e-3, d.length())
		_vo_dir = d
		khoi_t = 0.0
		_khoi_o = _sk0 + d * .75
		P.state = "cs"
		P.t = 0.0
		P.gd = 1
		P.pos = _sk0 + d * .62
		P.yaw = atan2(-d.x, -d.z)
		P.ngua = 1.15
		P.y = 0.0
		P.mom = .3
		P.om = [_sk0, 0.0, 0.0]
		play("growl", .9)
		play("tat", .6)
	var sk0: Vector3 = _sk0
	var no := 2.6
	if tt < no:
		var kv := clampf((tt - .45) / .5, 0.0, 1.0)
		kv = kv * kv * (3 - 2 * kv)
		var ks := clampf((tt - 1.0) / (no - 1.0), 0.0, 1.0)
		P.om = [sk0, kv, ks]
		P.rung = .012 + .05 * ks
		P.mom = .35 + .65 * ks
		skel_root = sk0
		sync_skel4(dt)
		if ks > 0:
			var j := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * .035 * ks
			skel_root = sk0 + j
			sync_skel4(0.0)
		shake = maxf(shake, .006 + .03 * ks)
		for xk in [[.5, "cao", .8], [.95, "dap", 1.0], [1.35, "crack", .7], [1.8, "crack", .85],
				[2.15, "crack", 1.0], [2.4, "crack", 1.0]]:
			if q.call(xk[0]):
				play(xk[1], xk[2])
		ngoanh(Vector3(sk0.x, 1.85, sk0.z), dt, 2.6)
	if q.call(no):
		no_xuong()
	if tt >= no:
		var kv := 1.0 - clampf((tt - no - .3) / .9, 0.0, 1.0)
		P.om = [sk0, kv, 1.0] if kv > .01 else null
		P.rung = maxf(0.0, P.rung - dt * .1)
		P.mom = 1.0 if tt < no + 1.6 else maxf(.2, P.mom - dt)
		if q.call(no + .45):
			play("roar", 1.0)
		if tt > no + 1.0:
			P.ngua = maxf(0.0, P.ngua - dt * 1.1)
			P.quay_ve(Vector2(px, pz), dt, 2.0)
		ngoanh(P.mieng() if tt < no + 1.3 else P.tam(), dt, 2.4)
	P._j = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * P.rung
	P.t += dt
	P.sync()
	if tt > no + 2.4:
		_sk0 = null
		P.om = null
		P.rung = 0.0
		P._j = Vector3.ZERO
		bat_dau_danh()


func no_xuong() -> void:
	var c := skel_root + Vector3(0, 1.1, 0)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var d := _vo_dir
	vun = []
	var them := func(nd: NutP, toc: float) -> void:
		var a := rng.randf_range(0, 6.28)
		var v := Vector3(cos(a) * toc - d.x * 1.5, rng.randf_range(2.5, 6.0), sin(a) * toc - d.z * 1.5)
		vun.append([nd, v, rng.randf_range(-9, 9), rng.randf_range(-9, 9), false])
	for nd in skel_nodes():
		nd.Rm = nd.R()
		them.call(nd, rng.randf_range(2.5, 5.5))
	for nd in manh_xuong:
		nd.visible = true
		nd.pos = c + Vector3(rng.randf_range(-.25, .25), rng.randf_range(-.5, .4), rng.randf_range(-.25, .25))
		nd.Rm = rot_y(rng.randf_range(0, 6)) * rot_x(rng.randf_range(0, 6))
		them.call(nd, rng.randf_range(3.0, 8.0))
	skel_gone = true
	L["holy_light"]["it"] = 0.0
	play("no", 1.0)
	play("crack", 1.0)
	play("gat", .9)
	flash = .45
	shake = .07


func vun_tick(dt: float) -> void:
	for v in vun:
		if v[4]:
			continue
		var nd: NutP = v[0]
		var vel: Vector3 = v[1]
		vel.y -= 14.0 * dt
		nd.pos += vel * dt
		nd.Rm = rot_y(v[2] * dt) * rot_x(v[3] * dt) * nd.Rm
		if nd.pos.y < .05:
			nd.pos.y = .05
			vel = Vector3(vel.x * .35, -vel.y * .25, vel.z * .35)
			v[2] *= .4
			v[3] *= .4
			if absf(vel.y) < .8 and Vector2(vel.x, vel.z).length() < .6:
				v[4] = true
		v[1] = vel


func khoi4_tick(dt: float) -> void:
	if khoi_t == null:
		return
	khoi_t += dt
	var tt: float = khoi_t
	var o := _khoi_o
	var lon := minf(1.0, tt / .3)
	var tan := maxf(0.0, (tt - 1.6) / 2.6)
	for i in khoi4.size():
		var nd: NutP = khoi4[i]
		var sc := lon * (1.0 - minf(1.0, tan)) * (1.1 + .45 * (i % 3)) * _khoi_to
		nd.visible = sc > .02
		if not nd.visible:
			continue
		var a := i * 2.39996 + tt * .5
		var r := (.55 + .35 * (i % 4) / 3.0 + tan * .8) * _khoi_to
		nd.pos = Vector3(o.x + cos(a) * r, .35 + (i % 6) * .38 * _khoi_to + tan * 1.4 * _khoi_to, o.z + sin(a) * r * .6)
		nd.Rm = rot_y(yaw) * sc
		if _khoi_to > 1.0:                        # khoi vu no: luc dau ruc lua cam roi nguoi thanh khoi
			var lua := exp(-tt * 1.6)
			nd.dat_em(.35 + 2.6 * lua)
			var xam := Vector3(.42, .40, .40)
			var cam_ := Vector3(2.4, 1.35, .45) if i % 3 else Vector3(2.6, 2.1, 1.0)
			nd._vat_rieng().set_shader_parameter("nhan_mau", xam + (cam_ - xam) * lua)
	if tan >= 1.0:
		khoi_t = null


func vao_thang_tran(hoi := false) -> void:
	inv["sung_phep"] = true
	inv["sg"] = true
	hR = "sung"
	vao_san()
	seq = []
	skel_gone = true
	for nd in skel_nodes():
		nd.visible = false
	white = 0.0
	if hoi:
		hoi_kho()
	else:
		bat_dau_danh()


# ---- chet lan dau: hoi do kho (3 nut bam duoc ca chuot lan cham)
func hoi_kho() -> void:
	phase = "HOI"
	objective = ""
	_hoi_lop = CanvasLayer.new()
	_hoi_lop.layer = 20
	add_child(_hoi_lop)
	var ds: Array = KHO_CHON.duplicate()
	if deaths >= 3:
		ds.push_front(KHO_RAT)
		_hoi_lan3 = true
	var b := BangChon.new()            # cung loai bang voi menu: chuot, cham, phim deu bam duoc
	b.nen_toi = true
	_hoi_lop.add_child(b)
	b.dat("Bạn có thấy game khó quá không?", "", ds.map(func(c): return c[0]), ds.map(func(_c): return true), false)
	b.chon = func(k: int) -> void:
		if k >= 0:
			_chon_kho(float(ds[k][1]))
	if not dien_thoai:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _chon_kho(hp: float) -> void:
	if _hoi_lop == null:
		return
	print("[kho] chon mau Vat Te = ", hp)
	kho_hp = hp
	K["C4G_HP"] = hp
	pet.hp = hp
	if snap0 is Dictionary:
		snap0["kho_hp"] = hp
		if _hoi_lan3:
			snap0["hoi3"] = true
	if Luu.snap is Dictionary:
		Luu.snap["kho_hp"] = hp
		if _hoi_lan3:
			Luu.snap["hoi3"] = true
		Luu.luu(Luu.snap)
	_hoi_lop.queue_free()
	_hoi_lop = null
	if not dien_thoai:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	bat_dau_danh()


func bat_dau_danh() -> void:
	phase = "DANH"
	pet.doi("ngam")
	pet.ngua = 0.0
	pet.y = 0.0
	pet.om = null
	pet.cd = 1.4
	objective = "Giết Vật Tế"
	toast("Bốn cột đá quanh sân đang rực sáng. Lại gần và kích hoạt chúng.", 4.0)


func dinh_don(kieu: String) -> void:
	if bat_tu > 0 or phase != "DANH":
		return
	var sat: float = K["C4G_DON"].get(kieu, 15) * (MANG_DAM if Mang.on else 1.0)
	mau = maxi(0, mau - int(round(sat)))
	if _tb == 30:
		print("[bot] trung ", kieu, " -", int(round(sat)), " con ", mau, " gd=", pet.gd)
	bat_tu = K["C4_BAT_TU_G"]
	red = 1.0
	shake = maxf(shake, .020)
	play("die", .7)
	var dx := pos.x - pet.pos.x
	var dz := pos.z - pet.pos.z
	var d := Vector2(dx, dz).length()
	if d == 0:
		d = 1.0
	pos.x += dx / d * 1.6
	pos.z += dz / d * 1.6
	if mau <= 0:
		chet()
	elif mau <= int(K["C4_MAU_NG"]) / 2 and not da_giup:
		ong_xuong_giup()


func ong_xuong_giup() -> void:
	da_giup = true
	giup_t = K["C4_GIUP_LAU"]
	mau = mini(int(K["C4_MAU_NG"]), mau + GIUP_MAU)   # Khoi: chi hoi 10 mau
	nhanh = GIUP_NHANH                                # Khoi: chay nhanh them 15%
	suc_t = K["C4_GIUP_SUC"]
	vien_k = 1.0
	red = 0.0
	play("holy", 1.0)
	play("chime", .8)
	noi("Bộ Xương", "Ta sẽ giúp ngươi.", K["C4_GIUP_LAU"])
	if not (pet.state in ["chet", "bien"]):
		pet.doi("cho")


# ------------------------------------------------------------ 2 nguoi choi
const MANG_NHANH := 1.25         # Vat Te nhanh hon
const MANG_DAM := 1.5            # danh dau hon
const MANG_GIAP := 0.65          # trau hon (moi vien dan chi an 65%)
var _pq_t := -99.0
var _pq_gui := 0.0


func pet_rieng() -> bool:
	return Mang.on and not Mang.chu and phase == "DANH" and total - _pq_t < 1.0


func _ban_dang_danh() -> bool:
	var b: Dictionary = Mang.ban
	return Mang.on and not b.is_empty() and b.get("canh", "") == ten_canh() and not b.get("chet", false) \
			and b.get("ph", "") == "DANH"


# chu phong: Vat Te danh nguoi gan nhat; khach: chi chep lai trang thai chu gui
func pet_tick(dt: float, px: float, pz: float, ca_minh := true) -> void:
	var P := pet
	if pet_rieng():
		return                                   # (mang_quai da chep + ve)
	var tx := px
	var tz := pz
	var la_ban := false
	if Mang.on and Mang.chu and _ban_dang_danh():
		var b: Dictionary = Mang.ban
		if not ca_minh or P.dist(Vector2(b["x"], b["z"])) < P.dist(Vector2(px, pz)):
			tx = b["x"]
			tz = b["z"]
			la_ban = true
			P.py_ng = b["y"]
			P.nhin_ng = Vector2(-sin(b["yaw"]), -cos(b["yaw"]))
	elif not ca_minh:
		return
	if not la_ban:
		P.py_ng = pos.y
		P.nhin_ng = Vector2(-sin(yaw), -cos(yaw))
	var n0 := events.size()
	var trung = P.update(dt, tx, tz, events)
	if trung != null:
		if la_ban:
			Mang.gui("don", {"k": trung})
		else:
			dinh_don(trung)
	if Mang.on and Mang.chu:
		if events.size() > n0:
			Mang.gui("am4", {"e": events.slice(n0)})
		_pq_gui -= dt
		if _pq_gui <= 0:
			_pq_gui = 1.0 / 20.0
			Mang.gui_quai(P.chup_mang())


func mang_quai(d: Dictionary) -> void:
	if phase == "DANH" and not Mang.chu:
		_pq_t = total
		pet.dat_mang(d)


func mang_trang_thai() -> Dictionary:
	return {"ph": phase}


func den_bat() -> bool:
	return co("den") and torch_on and torch_batt > 0


func mang_chet_tick(dt: float) -> void:
	if xong == "xem" and Mang.chu and phase == "DANH":
		pet_tick(minf(dt, .05), pos.x, pos.z, false)


func mang_su_kien(ten: String, d: Dictionary) -> void:
	match ten:
		"don":
			if not chet_han:
				dinh_don(d["k"])
		"banh":
			if Mang.chu and phase == "DANH" and pet.banh(d["s"]):
				pet_chet()
		"pet_chet":
			if not Mang.chu:
				pet_chet()
		"am4":
			for e in d["e"]:
				am.play(e[0], e[1])


func chet() -> void:
	if chet_han:
		return
	deaths += 1
	chet_han = true
	chet_t = 2.2
	red = 1.0
	play("trung", 1.0)
	play("hu", .95)


func ban() -> void:
	var k = sung_dang_cam()
	if ban_cd > 0 or k == null:
		return
	var sg: bool = k == "sg"
	ban_cd = K["C4_SG_CD"] if sg else K["C4_BAN_CD_BAC"]
	recoil = 1.6 if sg else 1.0
	muzzle = .09 if sg else .07
	play("shotgun" if sg else "ban", .9 if sg else .8)
	if sg:
		shake = maxf(shake, .010)
	var P := pet
	if P.state in ["chet", "an", "bien", "cho"] or phase != "DANH":
		return
	var f := forward()
	var e := eye_pos()
	var c_ := P.tam()
	var d := c_ - e
	var dist := d.length()
	if dist < .3:
		return
	d = d / dist
	var cham := f.dot(d)
	var lech := dist * sqrt(maxf(0.0, 1.0 - cham * cham))
	var rong := (1.6 if sg else 1.05) + (.35 if P.gd >= 3 else 0.0)
	if cham > 0 and lech < rong and (not sg or dist < 18):
		var yeu := P.dang_yeu()
		var sat: float = (K["C4G_SAT_SG"] if sg else K["C4G_SAT_LUC"]) * (MANG_GIAP if Mang.on else 1.0)
		if pet_rieng():                      # Vat Te that o may chu phong: bao sat thuong sang
			Mang.gui("banh", {"s": sat})
		elif P.banh(sat):
			pet_chet()
		play("trung", .9 if yeu else .45)
		if yeu:
			flash = maxf(flash, .12)


func pet_chet() -> void:
	if phase != "DANH":
		return
	if Mang.on and Mang.chu:
		Mang.gui("pet_chet")
	if pet.state != "chet":
		pet.hp = 0.0
		pet.doi("chet")
	phase = "TAN"
	tan_t = 0.0
	objective = ""
	N["vong"].visible = false
	N["vong_quat"].visible = false
	for nd in vach:
		nd.visible = false
	L["vong_light"]["it"] = 0.0
	giup_t = 0.0
	play("ru", 1.0)
	play("rumble", 1.0)
	shake = .028


func ra_khoa() -> void:
	khoa_ra = true
	var px_ := pet.pos.x
	var pz_ := pet.pos.z
	var tim: NutP = N["tim_nd"]
	tim.visible = true
	tim.pos = Vector3(px_ + .45, .30, pz_ + .15)
	var gn: NutP = N["gan_nd"]
	gn.visible = true
	gn.pos = Vector3(px_ - .45, .24, pz_ + .05)
	gn.Rm = rot_y(.6) * 2.4
	var n: NutP = N["khoa"]
	n.visible = true
	n.pos = Vector3(pet.pos.x, .55, pet.pos.z)
	L["khoa_light"]["pos"] = Vector3(pet.pos.x, .9, pet.pos.z)
	L["khoa_light"]["it"] = 2.0
	play("chime", 1.0)
	objective = "Nhặt chìa khoá"


func nhat_khoa() -> void:
	inv["khoa"] = true
	N["khoa"].visible = false
	L["khoa_light"]["it"] = 0.0
	play("chime", .9)
	toast("Chìa khoá.", 3.0)
	noi("", "Thì ra đây là tim với gan của con vật bị moi ra, rồi đặt lên bàn thờ trong ký ức của cô gái kia.", 6.5, .6)
	objective = "Bước qua cánh cổng mới"
	N["sang_moi"].visible = true
	play("holy", .8)


func interact(pressed: bool) -> void:
	if phase == "PHEP":
		return
	prompt = ""
	if dlg != null:
		return
	var px := pos.x
	var pz := pos.z
	if phase == "DANH":
		var gan := -1
		var dg := COT_R
		for i in cot4.size():
			var c: Dictionary = cot4[i]
			var dd: float = (c["o"] as Vector2).distance_to(Vector2(px, pz))
			if not c["bat"] and not c["vo"] and dd < dg:
				gan = i
				dg = dd
		if gan >= 0:
			prompt = "[E]  Kích hoạt cột đá"
			if pressed:
				kich_cot(gan)
		return
	if phase == "TAN" and khoa_ra and not inv["khoa"]:
		var k: NutP = N["khoa"]
		if Vector2(px - k.pos.x, pz - k.pos.z).length() < 2.0:
			prompt = "[E]  Nhặt chìa khoá"
			if pressed:
				nhat_khoa()
	elif phase == "TAN" and inv["khoa"]:
		var gz: float = K["C4_SAN_CZ"] + K["C4_SAN_R"] - 2.0
		if Vector2(px - K["C4_SAN_CX"], pz - gz).length() < 2.6:
			prompt = "[E]  Mở cổng bằng chìa khoá"
			if pressed:
				phase = "END"
				objective = ""
				play("holy", 1.0)


# ------------------------------------------------------------ cap nhat
func update(dt: float) -> void:
	dt = minf(dt, 0.05)
	events = []
	total += dt
	t += dt
	if chet_han:
		chet_t -= dt
		red = maxf(.35, red)
		if chet_t <= 0 and xong == "":
			var s = snap0.duplicate(true) if snap0 is Dictionary else {"stage": "pet"}
			s["deaths"] = deaths
			if kho_hp > 0:
				s["kho_hp"] = kho_hp
			if phase == "DANH":
				s["danh"] = true        # chet trong tran: lan sau vao thang tran, khong xem lai phep/doan duong
			Luu.snap = s
			am.vong("cang", 0.0)
			xong = "chet"
		return
	talk = maxf(0.0, talk - dt)
	var px := pos.x
	var pz := pos.z
	if phase == "END":
		white = minf(1.0, white + dt * .5)
		if white >= 1.0 and xong == "":
			var mang := inv.duplicate()
			mang["torch_batt"] = torch_batt
			am.vong("cang", 0.0)
			het_cua("quy", mang)
		return
	fade = maxf(0.0, fade - dt * 1.2)
	white = maxf(0.0, white - dt * .55)
	var khoa := dlg != null or phase in ["NUOT", "PHEP", "HOI"]
	locked = dlg != null or phase in ["NUOT", "HOI"]      # dien thoai: hien nut khi duoc di / bam
	if not khoa:
		look(inp["look"])
	nhip_nhai()
	var vua_bam := false
	if dlg != null:
		if co_phim("interact") or co_phim("shoot"):
			advance_dialog()
			vua_bam = true
	# --- bo xuong
	if phase == "PHEP":
		var bam := (co_phim("interact") or co_phim("shoot")) and not vua_bam
		phep_tick(dt, bam)
		khoi4_tick(dt)
	elif phase == "DUONG":
		var di = null
		if pz > skel_root.z - 6:
			di = Vector2(0.9, minf(K["C4_CONG_DU"] - 1.6, pz + 4.0))
		sync_skel4(dt, di)
		if pz > K["C4_CONG_DU"] - .2 and absf(px) < K["C4_DU_W"] / 2 + .6:
			vao_san()
	elif phase == "NUOT":
		nuot_tick(dt, px, pz)
	if phase in ["NUOT", "DANH"]:
		var ms: NutP = N["man_sau"]
		var k := maxf(0.0, 1.0 - ct / 3.0) if phase == "NUOT" else 0.0
		ms.visible = k > .01
		ms.dat_em(c4.D["em"]["man_sau"] * k)
	# --- di chuyen
	di4(dt, khoa)
	px = pos.x
	pz = pos.z
	# --- do cam, den pin, sung
	if not khoa:
		if co_phim("swap"):
			var tmp = hL
			hL = hR
			hR = tmp
		var sl: int = int(inp.get("slot", 0))
		if sl:
			doi_tay("R", 0, sl)
		elif int(inp.get("scroll", 0)) != 0:
			doi_tay("R", 1 if int(inp["scroll"]) > 0 else -1)
		if co_phim("hand_l"):
			doi_tay("L", 1)
	recoil = maxf(0.0, recoil - dt * 7.0)
	muzzle = maxf(0.0, muzzle - dt)
	ban_cd = maxf(0.0, ban_cd - dt)
	bat_tu = maxf(0.0, bat_tu - dt)
	if co_phim("reload") and not khoa and sung_dang_cam() != null and torch_batt >= 30:
		toast("Súng đã phù phép, không cần nạp đạn.")
	if note != "" and total > note_t:
		note = ""
	if co("den"):
		if co_phim("torch") and not khoa:
			if torch_batt > 0:
				torch_on = not torch_on
			else:
				toast("Đèn hết pin.")
		if co_phim("battery") and not khoa and inv["batt"] > 0 and torch_batt < 30:
			inv["batt"] -= 1
			torch_batt = 210.0
			toast("Đã thay pin mới.")
		if torch_on:
			torch_batt = maxf(0.0, torch_batt - dt)
			if torch_batt <= 0:
				torch_on = false
	else:
		torch_on = false
	if (co_phim("shoot") or bool(inp.get("hold_click", false))) and not khoa and not vua_bam:
		ban()
	interact(co_phim("interact") and dlg == null and not khoa and not vua_bam)
	# --- danh nhau
	var P := pet
	if giup_t > 0:
		giup_t = maxf(0.0, giup_t - dt)
		if giup_t <= 0 and P.state == "cho":
			P.cd = 1.0
			P.doi("ngam")
	vien_k = maxf(0.0, vien_k - dt * .5)
	mau_man = maxf(0.0, mau_man - dt * .32)
	if suc_t > 0 and phase == "DANH":
		suc_t = maxf(0.0, suc_t - dt)
		if suc_t <= 0:
			nhanh = 1.0
			toast("Sức mạnh của ông Xương đã tan.", 2.6)
			play("tat", .7)
	if phase in ["DANH", "TAN"]:
		vun_tick(dt)
	if P.so_giat != _sg:
		_sg = P.so_giat
		red = maxf(red, .55)
		shake = maxf(shake, .035)
		mau_man = maxf(mau_man, .45)
	tang_t = maxf(0.0, tang_t - dt)
	if phase in ["DANH", "TAN"]:
		cot4_tick(dt)
	if phase == "DANH":
		lua_tick(dt)
	if phase == "DANH":
		P.py_ng = pos.y
		P.nhin_ng = Vector2(-sin(yaw), -cos(yaw))
		pet_tick(dt, px, pz)
		for c in cot4:                            # Vat Te khong di xuyen cot da (tru luc lao vao pha)
			if c["vo"] or (P.state == "pha_cot" and P.pha_dich != null and c["o"].distance_to(P.pha_dich) < .1):
				continue
			var dv: Vector2 = Vector2(P.pos.x, P.pos.z) - c["o"]
			var rr := 1.7
			if dv.length() < rr and P.y < 1.0:
				dv = (dv if dv.length() > .01 else Vector2(1, 0)).normalized() * rr
				P.pos.x = c["o"].x + dv.x
				P.pos.z = c["o"].y + dv.y
		var tm := P.tam()
		if Vector2(px - tm.x, pz - tm.z).length() < 1.7 and P.y < .5:
			var dx := px - tm.x
			var dz := pz - tm.z
			var dd := Vector2(dx, dz).length()
			if dd == 0:
				dd = 1.0
			var nx := tm.x + dx / dd * 1.7
			var nz := tm.z + dz / dd * 1.7
			if not blocked4(nx, nz, pos.y):
				pos.x = nx
				pos.z = nz
		var nhay := .55 + .45 * sin(total * 18)
		var vong: NutP = N["vong"]
		vong.visible = P.state in ["vo_bao", "vo"] and P.dich != null
		if vong.visible:
			vong.pos = Vector3(P.dich.x, 0.0, P.dich.y)
			vong.dat_em(1.6 + 2.2 * nhay)
			L["vong_light"]["pos"] = Vector3(P.dich.x, .8, P.dich.y)
			L["vong_light"]["it"] = 1.4 + 1.4 * nhay
		else:
			L["vong_light"]["it"] = 0.0
		var vq: NutP = N["vong_quat"]
		vq.visible = P.state == "quat_bao"
		if vq.visible:
			vq.pos = Vector3(P.pos.x, 0.0, P.pos.z)
			vq.dat_em(1.4 + 2.4 * nhay * P.quat_k)
		for i in vach.size():
			var nd: NutP = vach[i]
			var hien: bool = P.state in ["dam_bao", "dam", "lao_bao"] and i < P.huong_dam.size()
			nd.visible = hien
			if hien:
				var hd: Array = P.huong_dam[i]
				nd.pos = Vector3(hd[0], 0.0, hd[1])
				nd.Rm = rot_y(atan2(hd[2], hd[3])) * Basis.from_scale(Vector3(K["C4G_DAM_RONG"], 1.0, K["C4G_DAM_DAI"]))
				nd.dat_em(1.2 + 2.0 * nhay)
		dread = clampf(1.0 - P.dist(Vector2(px, pz)) / 14.0, 0.0, 1.0)
	elif phase == "TAN":
		tan_t += dt
		P.update(dt, px, pz, events)
		var k := clampf((tan_t - .8) / K["C4G_TAN"], 0.0, 1.0)
		if tan_t > .8 and not _chay:
			_chay = true
			play("rumble", .8)
			play("no", .45)
		P.tan = k
		P.sync()
		for v in P.vang:
			v[0].visible = k < .7
		var bui: NutP = N["bui"]
		bui.visible = (0.0 < k and k < 1.0) or (tan_t < K["C4G_TAN"] + 2.0 and k > 0)
		bui.pos = Vector3(P.pos.x, .2 + tan_t * .35, P.pos.z)
		bui.yaw = tan_t * .9
		var tro: NutP = N["tro"]
		tro.visible = k > 0
		tro.pos = Vector3(P.pos.x, 0.0, P.pos.z)
		tro.Rm = Basis.from_scale(Vector3(1.0, maxf(.05, k), 1.0))
		L["pet_light"]["pos"] = Vector3(P.pos.x, .8, P.pos.z)
		L["pet_light"]["it"] = 2.2 * (1 - k) * (.8 + .2 * sin(total * 20)) + .4
		if k >= 1.0 and not khoa_ra:
			P.hide()
			ra_khoa()
		var tim: NutP = N["tim_nd"]
		if tim.visible:
			var b := 2.4 * (1 + .10 * pow(maxf(0.0, sin(total * 5.5)), 8))
			tim.Rm = rot_y(-.4) * b
		if khoa_ra:
			var n: NutP = N["khoa"]
			n.pos.y = .55 + .07 * sin(total * 2.2)
			n.yaw = total * 1.1
			if cong_y < 0.0:
				cong_y = minf(0.0, cong_y + dt * 2.2)
				N["cong_moi"].pos.y = cong_y
				N["sang_moi"].pos.y = cong_y
				if cong_y > -5.9:
					shake = maxf(shake, .006)
	# --- hieu ung + nhac
	if not (P.state in ["chet", "an"]) and zone == "san":
		L["pet_light"]["pos"] = P.tam() + Vector3(0, -.6, 0)
		L["pet_light"]["it"] = (2.0 if P.dang_yeu() else .45) + .15 * sin(total * 5)
	elif phase != "TAN":
		L["pet_light"]["it"] = 0.0
	flash = maxf(0.0, flash - dt * 1.6)
	red = maxf(0.0, red - dt * .9)
	shake = maxf(0.0, shake - dt * .012)
	for tl in W["lamps"]:
		var Lp: Dictionary = tl[0]
		if Lp["it"] > 0:
			Lp["it"] = tl[1] * (1 + .07 * sin(total * 6 + tl[2]))
	var cang := dread if phase == "DANH" else (.5 if phase in ["NUOT", "TAN"] else 0.0)
	if absf(cang - _am_c) > .04:
		_am_c = cang
		am.vong("cang", .70 * cang)
		if cang > .08:
			am.im_lang()
	if sub != null and total > sub[2]:
		sub = null
	thanh_do()


func di4(dt: float, khoa: bool) -> void:
	var mv: Vector2 = inp["move"]
	if khoa:
		mv = Vector2.ZERO
	crouch = co_phim("crouch") and not khoa
	var run := co_phim("sprint") and not crouch and mv.y > 0
	var spd: float = K["C4_SPD_CROUCH"] if crouch else (K["C4_SPD_RUN"] if run else K["C4_SPD_WALK"])
	spd *= nhanh
	if tang_t > 0:
		spd *= COT_TANG
	var moving := mv != Vector2.ZERO
	if moving:
		mv = mv.normalized()
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		var rx := cos(yaw)
		var rz := -sin(yaw)
		var vx := (fx * mv.y + rx * mv.x) * spd * dt
		var vz := (fz * mv.y + rz * mv.x) * spd * dt
		if not blocked4(pos.x + vx, pos.z, pos.y):
			pos.x += vx
		if not blocked4(pos.x, pos.z + vz, pos.y):
			pos.z += vz
		bob = minf(1.0, bob + dt * 5)
		step_t += dt * (1.9 if run else (.55 if crouch else 1.0))
	else:
		bob *= .90
	var tgt: float = K["C4_EYE_CROUCH"] if crouch else K["C4_EYE_STAND"]
	if eye_ep != null:
		tgt = eye_ep
	eye_h += (tgt - eye_h) * minf(1.0, dt * 12)
	if co_phim("jump") and not khoa:
		jump_buf = K["C4_JUMP_BUF"]
	jump_buf = maxf(0.0, jump_buf - dt)
	coyote = maxf(0.0, coyote - dt)
	if jump_buf > 0 and coyote > 0:
		vel_y = K["C4_JUMP_V"]
		on_ground = false
		coyote = 0.0
		jump_buf = 0.0
		play("jump", .5)
	vel_y -= K["C4_GRAV"] * dt
	pos.y += vel_y * dt
	var gr := ground4(pos.x, pos.z, pos.y)
	if pos.y <= gr + .001 and vel_y <= 0:
		pos.y = gr
		vel_y = 0.0
		on_ground = true
		coyote = K["C4_COYOTE"]
	else:
		on_ground = false
	step_cd -= dt
	if moving and on_ground and step_cd <= 0 and not crouch:
		step_cd = .33 if run else .55
		play("step", .8 if run else .5)


# ------------------------------------------------------------ ve
func sync_hands(e: Vector3) -> void:
	var R := Rcam()
	var b := bob
	var bx := sin(step_t * 9.0) * .013 * b
	var by := -absf(cos(step_t * 9.0)) * .011 * b + .042
	if not on_ground:
		by -= .02
	var base := e + R * Vector3(bx, by, 0.0)
	var gun := e + R * Vector3(bx, by - recoil * .012, recoil * .075)
	var key = sung_dang_cam()
	var trai: bool = key != null and hL == key
	var canh := phase == "PHEP"
	for k in ["luc", "sgp", "flash", "chop"]:
		N["vm_ben." + k + "R"].visible = false
		N["vm_ben." + k + "L"].visible = false
	var s := "L" if trai else "R"
	if key != null and not canh:
		var g: NutP = N["vm_ben." + ("sgp" if key == "sg" else "luc") + s]
		g.visible = true
		var fl: NutP = N["vm_ben." + ("chop" if key == "sg" else "flash") + s]
		fl.visible = muzzle > 0
	N["vmBang"].visible = false
	N["vmHand"].visible = key == null and not canh
	for nd in vms:
		if nd.ten.begins_with("vm_ben."):
			nd.pos = gun
		elif nd.ten.begins_with("vm_dua."):
			nd.pos = base + R * Vector3(0, 0, -.12 * dua_k)
		else:
			nd.pos = base
		nd.yaw = yaw
		nd.pitch = pitch


func lights_ds(e: Vector3) -> Array:
	var near := []
	for tl in W["lamps"]:
		near.append(tl[0])
	near.sort_custom(func(a, b): return Vector2(a["pos"].x - pos.x, a["pos"].z - pos.z).length_squared() \
			< Vector2(b["pos"].x - pos.x, b["pos"].z - pos.z).length_squared())
	var out := []
	for l in near.slice(0, 4):
		if l["it"] > 0:
			out.append(l)
	var f := forward()
	if co("den") and torch_on and torch_batt > 0:
		var w := clampf(torch_batt / 25.0, .25, 1.0)
		var tl: Dictionary = L["torch_light"]
		tl["it"] = 1.72 * w
		tl["pos"] = e + f * .15
		tl["dir"] = f
		out.append(tl)
	if muzzle > 0:
		L["flash_gun"]["pos"] = e + f * .6
		L["flash_gun"]["it"] = 8.0 * (muzzle / .07)
		out.append(L["flash_gun"])
	if L["holy_light"]["it"] > .01 and not skel_gone:
		out.append(L["holy_light"])
	for k in ["pet_light", "vong_light", "khoa_light", "phep_light"]:
		if L[k]["it"] > .01:
			out.append(L[k])
	return out.slice(0, 8)


func frame() -> void:
	c4.zone_hien = zone
	mo_v = choang4 if choang4 > .01 else 0.0
	mo_kieu = "choang"
	var e := eye_pos()
	sync_hands(e)
	var y := yaw
	var p := pitch
	if shake > 0:
		y += sin(total * 51) * shake
		p += sin(total * 43) * shake
	var amb: Array = K["C4_DU_AMB"] if zone == "duong" else K["C4_SAN_AMB"]
	var fog: Array = K["C4_FOG_SAN"] if zone == "san" else K["C4_FOG"]
	var k := flash * 46
	if k > 0:
		amb = [amb[0] + k, amb[1] + k, amb[2] + k * 1.2]
	var ds := lights_ds(e)
	var tk: float = pet.toi if zone == "san" else 0.0
	if tk > .01:
		# bong toi cua Vat Te: tat gan het anh sang, chi con mat do cua no ruc len
		var m := 1.0 - .9 * tk
		amb = [amb[0] * m, amb[1] * m, amb[2] * m]
		fog = [fog[0] + .16 * tk, [fog[1][0] * m, fog[1][1] * m, fog[1][2] * m]]
		var ds2 := []
		for l in ds:
			var l2: Dictionary = l.duplicate()
			l2["it"] = l["it"] * (1.0 - .85 * tk)
			ds2.append(l2)
		ds = ds2
	env.background_color = Color8(int(fog[1][0]), int(fog[1][1]), int(fog[1][2]))
	cam.position = e
	cam.basis = Basis(Vector3.UP, y) * Basis(Vector3.RIGHT, p)
	_dat_den(ds, e, amb, fog, 1.8)
	khu.ap_het()


# ------------------------------------------------------------ giao dien
func hud_items() -> Array:
	var out := []
	if dread > .02:
		out.append(["dread", dread])
	out.append(["cross", sung_dang_cam() != null])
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
		if "{CHU}" in txt:
			var r := RandomNumberGenerator.new()
			r.seed = int(total * 13.0)
			var G: String = K["GLYPH_CONG"]
			var tu := []
			for _i in 4:
				var w := ""
				for _j in r.randi_range(3, 6):
					w += G[r.randi_range(0, G.length() - 1)]
				tu.append(w)
			out.append(["sub", [entry[0], " ".join(tu), entry[2], false]])
		else:
			out.append(["sub", [entry[0], txt, entry[2]]])
	var bits := []
	var ks = sung_dang_cam()
	if ks != null:
		bits.append("%s  ·  đạn ∞" % TEN4[ks])
	if co("den"):
		bits.append("Đèn %s · pin %d%% · dự phòng %d" % ["BẬT" if torch_on else "tắt",
				maxi(0, int(torch_batt / 210 * 100)), inv["batt"]])
	if deaths:
		bits.append("Số lần chết: %d" % deaths)
	if not bits.is_empty():
		out.append(["corner", bits])
	out.append(["hotbar"])
	if note != "":
		out.append(["note", note])
	if red > .001:
		out.append(["red", red * 225.0 / 235.0])
	return out


func ve_hud(h, Wd: float, Hd: float) -> void:
	var sc := Hd / 720.0
	if mau_man > 0.01:
		var rng := RandomNumberGenerator.new()
		rng.seed = 77
		var a := 215.0 * minf(1.0, mau_man * 1.3) / 255.0
		for _i in 18:
			var x := rng.randf_range(0, Wd)
			var yy := rng.randf_range(0, Hd * .85)
			var r := rng.randf_range(10, 48) * sc
			h.draw_circle(Vector2(x, yy), r, Color(110 / 255.0, 0, 6 / 255.0, a))
			for _k in 3:
				h.draw_circle(Vector2(x + rng.randf_range(-2, 2) * r, yy + rng.randf_range(-2, 2) * r),
						r * rng.randf_range(.15, .35), Color(130 / 255.0, 4 / 255.0, 10 / 255.0, a))
			var dai := r * rng.randf_range(1.0, 3.5) * (1.6 - mau_man)
			h.draw_rect(Rect2(x - r * .18, yy, maxf(2, r * .36), dai), Color(100 / 255.0, 0, 6 / 255.0, a))
	if (suc_t > 0 or giup_t > 0) and phase == "DANH":
		ve_tinh_linh(h, Wd, Hd, sc)
	if tang_t > 0:                            # cot 1: vien man hinh do khi dang chay nhanh
		var ak := minf(1.0, tang_t / .6) * (.80 + .20 * sin(total * 9.0))
		var day := 46.0 * sc
		for j in 12:
			var k := 1.0 - j / 12.0
			var c := Color(.85, .04, .03, .055 * k * k * ak * 3.0)
			var o := day * j / 12.0
			var w := day / 12.0 + 1
			h.draw_rect(Rect2(o, o, Wd - 2 * o, w), c)
			h.draw_rect(Rect2(o, Hd - o - w, Wd - 2 * o, w), c)
			h.draw_rect(Rect2(o, o, w, Hd - 2 * o), c)
			h.draw_rect(Rect2(Wd - o - w, o, w, Hd - 2 * o), c)
	var sz := int(maxf(13, Hd / 42))
	if phase in ["DANH", "TAN"]:
		var bw := 230 * sc
		var bh := 14 * sc
		var bx := 24 * sc
		var by := 56 * sc
		h.draw_rect(Rect2(bx, by, bw, bh), Color8(40, 16, 20))
		var k := maxf(0.0, float(mau) / K["C4_MAU_NG"])
		var col := Color8(226, 54, 46) if suc_t <= 0 else Color8(236, 206, 120)
		h.draw_rect(Rect2(bx, by, bw * k, bh), col)
		h.draw_rect(Rect2(bx, by, bw, bh), Color8(20, 16, 18), false, 2)
		h._chu("MÁU  %d" % mau, Vector2(bx + bw + 10 * sc, by + bh), sz, Color8(220, 200, 190), false)
	var P := pet
	if phase == "DANH" and P.hp > 0:
		var bw := Wd * .46
		var bh := 16 * sc
		var dy := Hd * .11 if (suc_t > 0 or giup_t > 0) else 0.0
		var bx := Wd / 2 - bw / 2
		var by := Hd * .055 + dy
		h.draw_rect(Rect2(bx, by, bw, bh), Color(0, 0, 0, 150 / 255.0))
		var k: float = maxf(0.0, P.hp / K["C4G_HP"])
		h.draw_rect(Rect2(bx, by, bw * k, bh), Color8(170, 26, 30) if P.state != "bien" else Color8(120, 112, 110))
		for m_ in [K["C4G_P2"], K["C4G_P3"]]:
			h.draw_line(Vector2(bx + bw * m_, by), Vector2(bx + bw * m_, by + bh), Color8(30, 10, 12), 2)
		h.draw_rect(Rect2(bx, by, bw, bh), Color8(206, 196, 180), false, 2)
		h._chu("VẬT TẾ", Vector2(Wd / 2, by - 8 * sc), sz, Color8(210, 190, 180))
		var goi = null
		match P.state:
			"bien":
				goi = ["NÓ ĐANG TỰ XÉ XÁC MÌNH — ĐẠN KHÔNG XI NHÊ", Color8(200, 190, 186)]
			"vo_bao", "vo":
				goi = ["NÓ SẮP VỒ — RA KHỎI VÒNG ĐỎ", Color8(255, 80, 56)]
			"quat_bao":
				goi = ["XÚC TU SẮP QUÉT — LÙI RA XA", Color8(255, 120, 60)]
			"dam_bao":
				goi = ["NÉ KHỎI VỆT ĐỎ", Color8(255, 80, 56)]
			"cao_bao":
				goi = ["NÓ SẮP CÀO", Color8(255, 196, 70)]
			"lao_bao", "lao":
				goi = ["NÓ SẮP LAO TỚI — NÉ SANG BÊN", Color8(255, 80, 56)]
			"phun_bao", "phun":
				goi = ["NÓ PHUN MÁU — CHẠY KHỎI VÒNG ĐỎ", Color8(255, 110, 60)]
			"dap_bao", "dap":
				goi = ["NÓ SẮP DẬM ĐẤT — NHẢY QUA SÓNG", Color8(255, 150, 60)]
			"ngua":
				goi = ["BẮN VÀO CÁI LỖ Ở BỤNG NÓ", Color8(255, 230, 120)]
			"ket":
				goi = ["XÚC TU BỊ KẸT — BẮN NGAY", Color8(255, 230, 120)]
			"tron", "rinh":
				goi = ["NÓ BIẾN MẤT RỒI — QUAY LẠI TÌM NÓ", Color8(255, 120, 90)]
			"tap_bao", "tap":
				var sau: bool = P.nhin_ng.dot(Vector2(P.pos.x - pos.x, P.pos.z - pos.z).normalized()) < .3
				goi = ["SAU LƯNG! NÉ NGAY" if sau else "NÓ VỒ TỚI — NÉ", Color8(255, 60, 50)]
			"gao_toi":
				goi = ["NÓ ĐANG GỌI BÓNG TỐI", Color8(200, 120, 255)]
			"choang":
				goi = ["NÓ BỊ CHOÁNG — BẮN VÀO CÁI LỖ Ở BỤNG" if P.choang_yeu else "NÓ BỊ CHOÁNG — BẮN ĐI", Color8(255, 230, 120)]
			"pha_cot":
				goi = ["NÓ LAO VÀO PHÁ CỘT ĐÁ — TRÁNH XA RA", Color8(255, 80, 56)]
		if goi == null and P.toi > .3:
			goi = ["BÓNG TỐI — NGHE TIẾNG GẦM MÀ NÉ", Color8(200, 150, 255)]
		if goi == null and P.song_r >= 0:
			goi = ["NHẢY QUA SÓNG ĐỎ", Color8(255, 150, 60)]
		if P.state in ["tron", "rinh", "tap_bao", "tap", "lui"]:
			ve_mui_ten(h, Wd, Hd, sc)
		if goi != null:
			var szo := int(maxf(16, Hd / 34))
			h._chu(goi[0], Vector2(Wd / 2 + randi_range(-1, 1), Hd * .15 + dy + szo * .35), szo, goi[1])
	if white > 0:
		h.draw_rect(Rect2(0, 0, Wd, Hd), Color8(244, 246, 255, int(255 * minf(1.0, white))))


var _vig: ImageTexture = null


func ve_tinh_linh(h, Wd: float, Hd: float, sc: float) -> void:
	# duoc ong Xuong giup: vien sang trang quanh man hinh, dom tinh linh, mat ong Xuong o tren
	if _vig == null:
		var n := 128
		var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
		for yy in n:
			for xx in n:
				var nx := (xx - n / 2.0) / (n / 2.0)
				var ny := (yy - n / 2.0) / (n / 2.0)
				var dd := pow(pow(absf(nx), 6) + pow(absf(ny), 6), 1.0 / 6)
				var al := pow(clampf((dd - .66) / .34, 0, 1), 1.6)
				img.set_pixel(xx, yy, Color(1.0, 248 / 255.0, 226 / 255.0, al))
		_vig = ImageTexture.create_from_image(img)
	var k := .52 + .10 * sin(total * 2.5) + .5 * vien_k
	if suc_t > 0 and suc_t < 3.0 and sin(total * 14) < 0:
		k *= .45
	h.draw_texture_rect(_vig, Rect2(0, 0, Wd, Hd), false, Color(1, 1, 1, minf(1.0, k)))
	var per := 2 * (Wd + Hd)
	for i in 30:
		var u := fmod(float(i) / 30 + total * (.02 + .01 * (i % 4)), 1.0)
		var s_ := u * per
		var x: float
		var yy: float
		var nx: float
		var ny: float
		if s_ < Wd:
			x = s_; yy = 0; nx = 0; ny = 1
		elif s_ < Wd + Hd:
			x = Wd; yy = s_ - Wd; nx = -1; ny = 0
		elif s_ < 2 * Wd + Hd:
			x = Wd - (s_ - Wd - Hd); yy = Hd; nx = 0; ny = -1
		else:
			x = 0; yy = Hd - (s_ - 2 * Wd - Hd); nx = 1; ny = 0
		var vao := (16 + 46 * (.5 + .5 * sin(total * 1.7 + i * 2.1))) * sc
		x += nx * vao + sin(total * 3 + i) * 9
		yy += ny * vao + cos(total * 2.6 + i) * 9
		var r := (2.5 + 1.8 * (i % 3)) * sc
		var a := 230.0 * minf(1.0, k) / 255.0
		h.draw_circle(Vector2(x, yy), r * 3.2, Color(1, 236 / 255.0, 180 / 255.0, a / 5))
		h.draw_circle(Vector2(x, yy), maxf(1, r), Color(1, 252 / 255.0, 236 / 255.0, a))
	var GL: float = K["C4_GIUP_LAU"]
	var pop := 1.0 + .5 * maxf(0.0, (giup_t - (GL - .5)) / .5)
	var u := Hd * .085 * pop
	var cx := Wd / 2
	var top := 10 * sc
	for i in 5:
		h.draw_circle(Vector2(cx, top + u / 2), u * (1.4 - i * .16), Color(1, 236 / 255.0, 170 / 255.0, 30 / 255.0))
	var x0 := cx - u / 2
	h.draw_rect(Rect2(x0, top, u, u * .78), Color8(240, 228, 198))
	h.draw_rect(Rect2(x0 + u * .16, top + u * .74, u * .68, u * .30), Color8(228, 214, 184))
	for ex in [.16, .58]:
		h.draw_rect(Rect2(x0 + u * ex, top + u * .26, u * .26, u * .24), Color8(12, 10, 12))
		h.draw_rect(Rect2(x0 + u * (ex + .08), top + u * .31, maxf(2, u * .10), maxf(2, u * .10)), Color8(255, 214, 120))
	h.draw_colored_polygon(PackedVector2Array([Vector2(cx, top + u * .55), Vector2(x0 + u * .43, top + u * .67),
			Vector2(x0 + u * .57, top + u * .67)]), Color8(12, 10, 12))
	for i in 6:
		h.draw_rect(Rect2(x0 + u * (.20 + i * .105), top + u * .80, maxf(1, u * .02), u * .18), Color8(30, 24, 24))
	h.draw_rect(Rect2(x0, top, u, u * .78), Color8(60, 48, 40), false, maxf(1, u * .03))
	if suc_t > 0:
		var bw := u * 2.6
		var by := top + u * 1.12 + 6 * sc
		h.draw_rect(Rect2(cx - bw / 2, by, bw, 6 * sc), Color8(40, 32, 24))
		h.draw_rect(Rect2(cx - bw / 2, by, bw * suc_t / K["C4_GIUP_SUC"], 6 * sc), Color8(255, 220, 130))
		var so := "%d" % ceili(suc_t)
		var col := Color8(255, 236, 170) if suc_t > 3 else Color8(255, 120, 90)
		var szo := int(maxf(16, Hd / 34))
		h._chu(so, Vector2(cx + u / 2 + 30 * sc, top + u * .30 + szo * .35), szo, col)


# ------------------------------------------------------------ tu choi thu (SN18_C4=duong_dan)
var _tt := 0.0
var _tb := 0
var _tb_cu := -1
var _chup := {}


var _st_cu := ""


func xuat_quai(thu_muc: String) -> void:
	# moi giai doan: dung im ngay giua, ghi tam giac (x y z r g b em) float32 ra file .bin
	vao_san()
	seq = []
	var P := pet
	for gd_ in [1, 2, 3]:
		P.gd = gd_
		P.pos = Vector3(0, 0, 0)
		P.yaw = 0.0
		P.doi("ngam")
		P.t = .6
		P.walk = 1.3
		P.ngua = 0.0
		P.y = 0.0
		P.om = null
		P.moc = 1.0
		P.moc_xuc = 1.0
		P.cao_ep = null
		P._giat = 0.0
		P._lac = 0.0
		P._chop = 0.0
		P.sync()
		var f := FileAccess.open("%s/quai_gd%d.bin" % [thu_muc, gd_], FileAccess.WRITE)
		var n := 0
		for nd in P.nodes:
			if not nd.visible or nd.mi == null:
				continue
			nd.ap()
			var T: Transform3D = nd.mi.transform
			var a: Array = nd.mi.mesh.surface_get_arrays(0)
			var vx: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var co: PackedColorArray = a[Mesh.ARRAY_COLOR]
			var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
			for i in vx.size():
				var v := T * vx[i]
				for x in [v.x, v.y, v.z, co[i].r, co[i].g, co[i].b, uv[i].x]:
					f.store_float(x)
				n += 1
		f.close()
		print("[xuat] gd", gd_, " dinh=", n)
	# tung bo phan rieng (de soi)
	for pr in [["dau", [P.dau, P.ham]], ["than", [P.than]], ["tay", [P.tay[0][2]]]]:
		var f := FileAccess.open("%s/bp_%s.bin" % [thu_muc, pr[0]], FileAccess.WRITE)
		for nd in pr[1]:
			var T := Transform3D.IDENTITY
			if nd == P.ham:
				T = Transform3D(Basis(Vector3.RIGHT, .5), Vector3(0, -.02, .18))
			var a: Array = nd.mi.mesh.surface_get_arrays(0)
			var vx: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var co: PackedColorArray = a[Mesh.ARRAY_COLOR]
			var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
			for i in vx.size():
				var v := T * vx[i] * (4.0 if pr[0] == "tay" else 1.0)
				for x in [v.x, v.y, v.z, co[i].r, co[i].g, co[i].b, uv[i].x]:
					f.store_float(x)
		f.close()


var _chet_thu := 0.0
var _chet_vao := 0
func thu_tu_dong() -> void:
	if OS.get_environment("SN18_C4_CHET") != "":     # (thu) chet trong tran N lan, moi lan hoi thi tu chon
		var lan := _chet_thu
		_chet_thu += get_process_delta_time()
		var SO := int(OS.get_environment("SN18_C4_CHET_N")) if OS.get_environment("SN18_C4_CHET_N") != "" else 1
		if lan == 0.0:
			_chet_vao = deaths
			print("[c4chet] vao: lan_chet=", deaths, " phase=", phase, " hp=", pet.hp, " hoi=", _hoi_lop != null)
			if not Luu.da_chet:
				vao_thang_tran()
		if lan < 1.5 and _chet_thu >= 1.5 and _hoi_lop != null:
			get_viewport().get_texture().get_image().save_png(OS.get_environment("SN18_C4_CHET") + "_hoi%d.png" % _chet_vao)
		if lan < 2.5 and _chet_thu >= 2.5 and _hoi_lop != null:
			var ch := OS.get_environment("SN18_C4_CHON").split(",")
			var k := int(ch[mini(_chet_vao, ch.size()) - 1]) if ch[0] != "" else 2
			var bc: BangChon = _hoi_lop.get_child(0)
			var o: Vector2 = get_viewport().get_final_transform() * bc.o_muc(k - 1).get_center()
			if dien_thoai:
				var ev := InputEventScreenTouch.new()      # cham that vao nut (nhu tren dien thoai)
				ev.position = o
				ev.pressed = true
				Input.parse_input_event(ev)
			else:
				var em := InputEventMouseButton.new()     # bam chuot that vao nut
				em.position = o
				em.global_position = o
				em.button_index = MOUSE_BUTTON_LEFT
				em.pressed = true
				Input.parse_input_event(em)
		if lan < 3.5 and _chet_thu >= 3.5:
			print("[c4chet] sau khi cham: phase=", phase, " hp=", pet.hp, " max=", K["C4G_HP"])
		if _chet_vao >= SO and Luu.da_chet:
			if _chet_thu > 6.0:
				get_tree().quit()
			return
		if _chet_thu > 4.0 and phase == "DANH" and not chet_han:
			mau = 0
			dinh_don("vo")
		if xong == "chet" and _chet_thu > 0.0:
			_chet_thu = -99.0
			lam_lai()
		return
	var S := OS.get_environment("SN18_C4")
	if S == "":
		return
	var dt := get_process_delta_time()
	_tt += dt
	var chup := func(ten: String) -> void:
		if _chup.has(ten):
			return
		_chup[ten] = true
		get_viewport().get_texture().get_image().save_png(S + "_" + ten + ".png")
		print("[c4] chup ", ten, " phase=", phase, " pb=", pb, " fps=", Engine.get_frames_per_second(),
				" mau=", mau, " hp=", pet.hp, " gd=", pet.gd, " st=", pet.state)
	if dlg != null and fmod(_tt, 0.6) < dt:
		bam_phim("interact")
	if _tb != _tb_cu:
		_tb_cu = _tb
		_tt = 0.0
		print("[c4] buoc ", _tb, " phase=", phase, " pos=", pos)
	go["move"] = Vector2.ZERO
	if _tb == 0 and OS.get_environment("SN18_C4_XUAT") != "":   # xuat luoi 3D con quai (xem rieng)
		xuat_quai(OS.get_environment("SN18_C4_XUAT"))
		get_tree().quit()
		_tb = 99
		return
	if _tb == 0 and OS.get_environment("SN18_C4_DANH") != "":   # vao thang tran danh (quay video)
		inv["sung_phep"] = true
		inv["sg"] = true
		hR = "sung"
		vao_san()
		seq = []
		skel_gone = true
		for nd in skel_nodes():
			nd.visible = false
		bat_dau_danh()
		_tb = 4
		return
	if OS.get_environment("SN18_C4_BOT") != "":   # (thu can bang) bot tu danh, khong gian lan
		_bot(dt, OS.get_environment("SN18_C4_BOT") == "cot")
		return
	if OS.get_environment("SN18_C4_COT") != "":   # (thu) vao tran, kich hoat lan luot 4 cot da
		if _tb == 0:
			inv["sung_phep"] = true
			inv["sg"] = true
			hR = "sung"
			vao_san()
			seq = []
			skel_gone = true
			for nd in skel_nodes():
				nd.visible = false
			bat_dau_danh()
			pos = Vector3(K["C4_SAN_CX"], 0, K["C4_SAN_CZ"] - 22.0)
			yaw = 0.0
			_tb = 20
			return
		mau = maxi(mau, 50)
		var i := _tb - 20
		if _tt > 1.0 and _tt < 1.1:
			chup.call("cot_tong")
		if i < 4 and _tt > 2.5:
			var o: Vector2 = cot4[i]["o"]
			var ve := o + (Vector2(K["C4_SAN_CX"], K["C4_SAN_CZ"]) - o).normalized() * 1.6
			pos = Vector3(ve.x, 0, ve.y)
			var tm := pet.tam()
			yaw = atan2(-(tm.x - pos.x), -(tm.z - pos.z))
			pitch = -.05
			if _tt > 2.7 and not cot4[i]["bat"]:
				bam_phim("interact")
			if cot4[i]["bat"]:
				print("[cot] kich ", i + 1, " mau=", mau, " tang_t=", tang_t, " st=", pet.state, " hp=", pet.hp)
				_tb += 1
				_tt = 0.0
		if pet.state != _st_cu:
			_st_cu = pet.state
			print("[cot] quai ", pet.state, " t=", total)
		if roi_t > .3 and roi_t < .4:
			chup.call("roi")
		if roi_t > .7 and roi_t < .8:
			chup.call("roi_trung")
		if pet.state == "pha_cot" and pet.t > .25:
			chup.call("pha")
		if i >= 3 and cot4[3]["vo"]:
			chup.call("vo_cot")
		if _tb == 24 and _tt > 6.0:
			print("[cot] xong: vo=", cot4.map(func(c): return c["vo"]), " hpmax=", K["C4G_HP"])
			get_tree().quit()
		if tang_t > 0 and tang_t < 4.6:
			chup.call("tang_toc")
		return
	if _tb == 0 and OS.get_environment("SN18_C4_TAN") != "":
		inv["sung_phep"] = true
		inv["sg"] = true
		hR = "sung"
		vao_san()
		bat_dau_danh()
		pet.doi("chet")
		pet.state = "chet"
		pet_chet()
		_tb = 5
		return
	match _tb:
		0:
			if _tt > 2.0:
				chup.call("01_vong")
			if pb == "cho1":
				chup.call("02_cho")
				_tb = 1
		1:
			if pb == "cho1" and pt > .6 and fmod(_tt, .4) < dt:
				bam_phim("interact")
			if pb == "dua1" and pt > .6:
				chup.call("03_dua")
			if pb == "dat" and pt > 3.5:
				chup.call("04_dat")
			if pb == "doc" and pt > 3.0:
				chup.call("05_doc")
			if pb == "no" and pt > 1.0:
				chup.call("06_no")
			if pb == "nhat" and _cam:
				chup.call("07_nhat")
			if phase == "DUONG":
				_tb = 2
		2:
			if _tt > 1.5:
				chup.call("08_duong")
				go["move"] = Vector2(0, 1)
				go["sprint"] = true
				yaw = PI
				pos.x = 0.0
			if phase == "NUOT":
				go["sprint"] = false
				_tb = 3
		3:
			if ct > 1.2:
				chup.call("09_san")
			if vo_t != null and vo_t > 1.6:
				chup.call("10_om")
			if vo_t != null and vo_t > 2.8:
				chup.call("11_no_xuong")
			if phase == "DANH":
				_tb = 4
		4:
			var tm := pet.tam()
			var dx := tm.x - pos.x
			var dz := tm.z - pos.z
			yaw = atan2(-dx, -dz)
			pitch = atan2(tm.y - eye_h, Vector2(dx, dz).length())
			if _tt > 1.0:
				chup.call("12_danh")
			if pet.state != _st_cu:
				_st_cu = pet.state
				print("[c4] quai ", Engine.get_process_frames(), " ", pet.state, " gd=", pet.gd)
			if Vector2(dx, dz).length() < 7.0:
				go["move"] = Vector2(0, -1)
			if fmod(_tt, .12) < dt:
				bam_phim("shoot")
			mau = maxi(mau, 60)
			if pet.state == "bien" and pet.gd == 1 and pet.t > 2.5:
				chup.call("13_giat_dau")
			if pet.gd == 2 and pet.state in ["quat_bao", "dam_bao"]:
				chup.call("14_gd2_" + pet.state)
			if pet.state == "bien" and pet.gd == 2 and pet.t > 3.0:
				chup.call("15_giat_chan")
			if pet.gd == 3 and pet.state != "bien":
				chup.call("16_gd3")
			if _tt > 25 and not da_giup:
				dinh_don("vo")
				mau = 40
				da_giup = false
				ong_xuong_giup()
			if giup_t > 1.0:
				chup.call("17_giup")
			if phase == "TAN":
				_tb = 5
		5:
			if tan_t > 2.0:
				chup.call("18_tan")
			if khoa_ra:
				var k: NutP = N["khoa"]
				pos = Vector3(k.pos.x, 0, k.pos.z + 1.0)
				yaw = 0.0
				pitch = -.5
				if _tt > .3:
					chup.call("19_khoa")
				if fmod(_tt, .4) < dt:
					bam_phim("interact")
			if inv["khoa"]:
				_tb = 6
		6:
			if _tt > 3.0:
				var gz: float = K["C4_SAN_CZ"] + K["C4_SAN_R"] - 2.0
				pos = Vector3(K["C4_SAN_CX"], 0, gz - 2.0)
				yaw = PI
				pitch = 0.0
			if _tt > 3.4:
				chup.call("20_cong")
			if _tt > 3.6 and fmod(_tt, .4) < dt:
				bam_phim("interact")
			if phase == "END" or xong != "":
				chup.call("21_het")
				print("[c4] XONG xong=", xong)
				_tb = 7


# ------------------------------------------------------------ 4 cot da quanh san (Khoi)
func tao_cot4() -> void:
	var vat: Material = c4.vats[0]
	var m_cot := Quai4Them.mesh_cot(vat)
	var m_chu := Quai4Them.mesh_cot_chu(vat)
	var cx: float = K["C4_SAN_CX"]
	var cz: float = K["C4_SAN_CZ"]
	var xa := 15.0
	for i in 4:
		var a := PI / 4 + i * PI / 2
		var o := Vector2(cx + sin(a) * xa, cz + cos(a) * xa)
		var than := Quai4Them.them(c4, "cot4.%d" % i, m_cot)
		var chu := Quai4Them.them(c4, "cot4_chu.%d" % i, m_chu)
		for nd in [than, chu]:
			nd.pos = Vector3(o.x, 0, o.y)
			nd.Rm = rot_y(a)
			nd.visible = true
		chu.dat_em(2.4)
		var box := [o.x - .62, o.x + .62, o.y - .62, o.y + .62, 3.45]
		W["boxes"].append(box)
		cot4.append({"o": o, "than": than, "chu": chu, "bat": false, "vo": false, "box": box})
	cot_roi = Quai4Them.them(c4, "cot4.roi", m_cot)
	lua_nd = Quai4Them.them(c4, "san.vong_lua", Quai4Them.mesh_vong(vat, .035, 1.1, Color(1.0, .42, .08), 3.2))
	var m_manh := Quai4Them.mesh_manh_da(vat)
	for i in 14:
		manh_da.append(Quai4Them.them(c4, "cot4.manh.%d" % i, m_manh))


func _quai_ranh() -> bool:
	return not (pet.state in ["chet", "bien", "an", "cho"]) and not pet_rieng()


func kich_cot(i: int) -> void:
	var c: Dictionary = cot4[i]
	c["bat"] = true
	cot_dem += 1
	play("holy", .9)
	play("chime", .8)
	flash = maxf(flash, .25)
	match cot_dem:
		1:
			tang_t = COT_TANG_LAU
			toast("Cột đá thứ nhất: chạy nhanh hơn trong 5 giây.", 3.0)
		2:
			cot_cho.append("roi")
			toast("Cột đá thứ hai: một cột đá từ trên trời giáng xuống nó!", 3.0)
		3:
			mau = mini(int(K["C4_MAU_NG"]), mau + COT_MAU)
			toast("Cột đá thứ ba: hồi %d máu." % COT_MAU, 3.0)
		4:
			cot_cho.append([4, i])
			toast("Nó nổi điên, lao vào phá nát cột đá!", 3.0)


func cot4_tick(dt: float) -> void:
	for c in cot4:
		if not c["vo"]:
			var chu: NutP = c["chu"]
			chu.dat_em(.18 if c["bat"] else 1.9 + .7 * sin(total * 3.0 + c["o"].x))
	# hieu ung dang cho quai ranh tay (vd dang bien hinh) moi ap duoc
	if not cot_cho.is_empty() and phase == "DANH" and _quai_ranh() and pet.state != "pha_cot" \
			and (roi_t < 0 or not (cot_cho[0] is String)):
		var e = cot_cho.pop_front()
		if e is String:
			roi_t = 0.0
			roi_o = Vector2(pet.pos.x, pet.pos.z)
			play("rumble", .9)
		else:
			pet.lao_pha(cot4[e[1]]["o"])
	if roi_t >= 0:
		roi_t += dt
		var tr := .6                       # roi tu troi xuong trong 0.6 giay
		cot_roi.visible = true
		if roi_t < tr:
			if _quai_ranh():
				roi_o = roi_o.lerp(Vector2(pet.pos.x, pet.pos.z), minf(1.0, dt * 8.0))
			var k := roi_t / tr
			cot_roi.pos = Vector3(roi_o.x, 24.0 * (1.0 - k * k), roi_o.y)
			cot_roi.Rm = rot_y(roi_t * 2.0) * rot_x(.25)
		elif roi_t - dt < tr:
			cot_roi.pos = Vector3(roi_o.x + .9, .55, roi_o.y)
			cot_roi.Rm = rot_y(.6) * rot_z(PI / 2 - .12)
			play("no", 1.0)
			play("crack", 1.0)
			play("dam", 1.0)
			shake = maxf(shake, .08)
			flash = maxf(flash, .4)
			bung_manh(Vector3(roi_o.x, 1.2, roi_o.y), 6)
			if _quai_ranh():
				pet.choang(COT_CHOANG)
		elif roi_t > tr + COT_CHOANG:
			cot_roi.pos.y -= dt * 1.2            # chim dan xuong dat roi bien mat
			if roi_t > tr + COT_CHOANG + 1.4:
				cot_roi.visible = false
				roi_t = -1.0
	if pet.pha_xong:
		pet.pha_xong = false
		for i in cot4.size():
			var c: Dictionary = cot4[i]
			if not c["vo"] and pet.pha_dich != null and c["o"].distance_to(pet.pha_dich) < .1:
				vo_cot(i)


func vo_cot(i: int) -> void:
	var c: Dictionary = cot4[i]
	c["vo"] = true
	c["than"].visible = false
	c["chu"].visible = false
	W["boxes"].erase(c["box"])
	play("no", 1.0)
	play("crack", 1.0)
	play("gat", .8)
	shake = maxf(shake, .07)
	flash = maxf(flash, .3)
	bung_manh(Vector3(c["o"].x, 1.6, c["o"].y), 14)
	if Vector2(pos.x, pos.z).distance_to(c["o"]) < 2.6:
		dinh_don("lao")


func bung_manh(o: Vector3, n: int) -> void:
	var rng := RandomNumberGenerator.new()
	for j in n:
		var nd: NutP = manh_da[(j + int(total * 7)) % manh_da.size()]
		nd.visible = true
		nd.pos = o + Vector3(rng.randf_range(-.4, .4), rng.randf_range(-.6, .8), rng.randf_range(-.4, .4))
		nd.Rm = rot_y(rng.randf_range(0, 6)) * rot_x(rng.randf_range(0, 6)) * rng.randf_range(.7, 1.5)
		var a := rng.randf_range(0, TAU)
		var toc := rng.randf_range(2.0, 7.0)
		vun.append([nd, Vector3(cos(a) * toc, rng.randf_range(2.0, 6.5), sin(a) * toc), rng.randf_range(-9, 9), rng.randf_range(-9, 9), false])


# ------------------------------------------------------------ bot thu can bang (SN18_C4_BOT=cot|khong)
# Ngam chuan tuyet doi nhung KHONG bat tu: ne theo canh bao tren man hinh, dung cot neu duoc phep.
var _bt := 0.0
var _bt_in := 0.0
var _bt_ben := 1.0
var _bt_min := 300
var _bt_trung := 0
var _bt_lech := Vector2.ZERO     # sai so ngam kieu tay nguoi (SN18_C4_LECH = radian)
var _bt_ban := 0


func _bot(dt: float, dung_cot: bool) -> void:
	if _tb == 0:
		Engine.time_scale = 1.0 if OS.get_environment("SN18_C4_VIDEO") != "" else 2.0
		inv["sung_phep"] = true
		inv["sg"] = true
		hR = "sung"
		vao_san()
		seq = []
		skel_gone = true
		for nd in skel_nodes():
			nd.visible = false
		bat_dau_danh()
		pos = Vector3(K["C4_SAN_CX"], 0, K["C4_SAN_CZ"] - 10.0)
		_tb = 30
		return
	if _tb != 30:
		return
	_bt += dt
	var mau_truoc := _bt_min
	_bt_min = mini(_bt_min, mau)
	if _bt - _bt_in > 10.0:
		_bt_in = _bt
		print("[bot] t=%.0f mau=%d hp=%.0f gd=%d cot=%d giup=%s st=%s" % [total, mau, pet.hp, pet.gd, cot_dem, da_giup, pet.state])
	if chet_han:
		print("[bot] THUA t=%.0f hp_quai=%.0f gd=%d cot=%d mau_thap=%d" % [total, pet.hp, pet.gd, cot_dem, _bt_min])
		_tb = 31
		Engine.time_scale = 1.0
		get_tree().quit()
		return
	if phase == "TAN":
		print("[bot] THANG t=%.0f mau=%d mau_thap=%d cot=%d giup=%s" % [total, mau, _bt_min, cot_dem, da_giup])
		_tb = 31
		Engine.time_scale = 1.0
		get_tree().quit()
		return
	if total > 400:
		print("[bot] HET GIO hp_quai=%.0f gd=%d" % [pet.hp, pet.gd])
		get_tree().quit()
		return
	var P := pet
	var chup := func(ten: String) -> void:
		if OS.get_environment("SN18_C4_CHUP") == "" or _chup.has(ten):
			return
		_chup[ten] = true
		get_viewport().get_texture().get_image().save_png(OS.get_environment("SN18_C4") + "_" + ten + ".png")
	if P.state == "tho" and P.t > .5:
		chup.call("tho_gd%d" % P.gd)
	if P.state == "ngua" and P.ngua_lau > 2.0 and P.t > .6:
		chup.call("ngua_cot")
	if P.state in ["rinh", "tap_bao"] and Vector2(P.pos.x - pos.x, P.pos.z - pos.z).normalized().dot(Vector2(-sin(yaw), -cos(yaw))) < 0:
		chup.call("mui_ten")
	if lua_nd.visible and lua_r < LUA_R0 - 6:
		chup.call("vong_lua")
	if P.state == "lao_bao" and P.t > .5:
		chup.call("lao_bao_gd%d" % P.gd)
	var me := Vector2(pos.x, pos.z)
	var q := Vector2(P.pos.x, P.pos.z)
	var tu_q := me - q
	var d := tu_q.length()
	var C := Vector2(K["C4_SAN_CX"], K["C4_SAN_CZ"])
	if fmod(_bt, 2.6) < dt:
		_bt_ben = -_bt_ben
	var ngang := Vector2(-tu_q.y, tu_q.x).normalized() * _bt_ben
	var w := Vector2.ZERO
	var chay := false
	var st: String = P.state
	if st in ["vo_bao", "vo"] and P.dich != null and me.distance_to(P.dich) < K["C4G_VO_R"] + 1.5:
		w = me - P.dich
		w = (w if w.length() > .3 else tu_q).normalized()
		chay = true
	elif st in ["lao_bao", "lao", "dam_bao", "dam", "pha_cot"] and d < 16.0:
		w = ngang
		chay = true
	elif st in ["phun_bao", "phun"]:
		w = ngang
		chay = true
	elif st in ["tap_bao", "tap"] and d < 9.0:
		w = ngang
		chay = true
	elif st in ["quat_bao", "cao_bao", "cao", "dap_bao"] and d < 6.5:
		w = tu_q.normalized()
		chay = true
	else:
		# dung cot: khi quai khong dang ra don, chay toi cot gan nhat chua kich hoat
		var muc = null
		if dung_cot and not P.dang_yeu():
			var gan := 999.0
			for c in cot4:
				if not c["bat"] and not c["vo"] and me.distance_to(c["o"]) < gan:
					gan = me.distance_to(c["o"])
					muc = c["o"]
		if muc != null and me.distance_to(muc) > 1.8:
			w = (muc - me).normalized()
			chay = true
		elif muc != null:
			bam_phim("interact")
		else:
			if d < 8.0:
				w = tu_q.normalized() * .8 + ngang * .6
			elif d > 13.0:
				w = -tu_q.normalized() * .6 + ngang * .5
			else:
				w = ngang
	if me.distance_to(C) > lua_r - 4.0:
		w = (w + (C - me).normalized() * 1.5).normalized()
	if P.song_r >= 0 and absf(d - P.song_r) < 1.4:
		bam_phim("jump")
	# huong nhin: chay thi quay theo huong chay (chi chay nhanh duoc khi di toi truoc), khong thi ngam ban
	var tm := P.tam()
	if chay and w != Vector2.ZERO:
		yaw = atan2(-w.x, -w.y)
		go["move"] = Vector2(0, 1)
		go["sprint"] = true
	else:
		var lech := float(OS.get_environment("SN18_C4_LECH")) if OS.get_environment("SN18_C4_LECH") != "" else 0.0
		_bt_lech += Vector2(randf_range(-1, 1), randf_range(-1, 1)) * lech * dt * 6.0
		_bt_lech = _bt_lech.limit_length(lech * 1.6) * (1.0 - dt * .8)
		yaw = atan2(-(tm.x - pos.x), -(tm.z - pos.z)) + _bt_lech.x
		pitch = atan2(tm.y - eye_h, Vector2(tm.x - pos.x, tm.z - pos.z).length()) + _bt_lech.y * .5
		var fx := -sin(yaw)
		var fz := -cos(yaw)
		go["move"] = Vector2(w.x * cos(yaw) + w.y * -sin(yaw), w.x * fx + w.y * fz)
		go["sprint"] = false
		if ban_cd <= 0:
			bam_phim("shoot")


# ------------------------------------------------------------ vong lua (giai doan 3) + bao cho Vat Te
func lua_tick(dt: float) -> void:
	var P := pet
	var ds := []
	for c in cot4:
		if not c["vo"]:
			ds.append(c["o"])
	P.cot_ds = ds
	if P.dam_cot:
		P.dam_cot = false
		play("crack", 1.0)
		play("dam", 1.0)
		shake = maxf(shake, .05)
	if P.gd >= 3 and P.state != "bien":
		if not _bao_lua:
			_bao_lua = true
			toast("Vòng lửa đang khép lại. Ở trong vòng!", 3.5)
			play("rumble", 1.0)
		lua_r = maxf(LUA_R1, lua_r - LUA_CO * dt)
	P.san_r = lua_r - 1.0
	lua_nd.visible = P.gd >= 3 and P.state != "bien" or lua_r < LUA_R0 - .1
	if lua_nd.visible:
		lua_nd.pos = Vector3(K["C4_SAN_CX"], 0, K["C4_SAN_CZ"])
		lua_nd.Rm = Basis.from_scale(Vector3(lua_r, 1.0 + .25 * sin(total * 9.0), lua_r))
		lua_nd.dat_em(2.6 + .8 * sin(total * 13.0))
	var ra := Vector2(pos.x - K["C4_SAN_CX"], pos.z - K["C4_SAN_CZ"]).length()
	_dot_t = maxf(0.0, _dot_t - dt)
	if lua_nd.visible and ra > lua_r - .3 and _dot_t <= 0 and not chet_han:
		_dot_t = .5
		mau = maxi(0, mau - LUA_DOT)
		red = maxf(red, .5)
		play("die", .4)
		if mau <= 0:
			chet()


# mui ten do o mep man hinh chi huong Vat Te khi no lan ra sau lung / ngoai tam mat
func ve_mui_ten(h, Wd: float, Hd: float, sc: float) -> void:
	var v := Vector2(pet.pos.x - pos.x, pet.pos.z - pos.z)
	if v.length() < .1:
		return
	var f := Vector2(-sin(yaw), -cos(yaw))
	var r := Vector2(cos(yaw), -sin(yaw))
	var x := v.normalized().dot(r)
	var y := v.normalized().dot(f)
	if y > .7:
		return                               # dang o truoc mat: khong can mui ten
	var goc := atan2(x, y)                   # 0 = phia truoc, PI = sau lung
	var C := Vector2(Wd / 2, Hd / 2)
	var R := minf(Wd, Hd) * .38
	var dau := C + Vector2(sin(goc), -cos(goc)) * R
	var d := Vector2(sin(goc), -cos(goc))
	var n := Vector2(-d.y, d.x)
	var to := 30.0 * sc * (1.0 + .15 * sin(total * 14.0))
	var mau := Color(1.0, .12, .08, .55 + .35 * absf(sin(total * 10.0)))
	h.draw_colored_polygon(PackedVector2Array([dau + d * to, dau - d * to * .4 + n * to * .7, dau - d * to * .4 - n * to * .7]), mau)
