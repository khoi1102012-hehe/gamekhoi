class_name Quai
extends RefCounted
# Thang mu (cua 1): chep tu class Nav + class Monster cua ban Python.

# ------------------------------------------------------------------ luoi tim duong
class Luoi:
	var cell := 0.25
	var x0 := 0.0
	var z0 := 0.0
	var nx := 1
	var nz := 1
	var g := PackedByteArray()        # 1 = di duoc
	var A := AStarGrid2D.new()

	func _init(bounds: Array, blockers: Array, cell_: float = 0.25, pad: float = 0.24) -> void:
		cell = cell_
		x0 = bounds[0]
		z0 = bounds[2]
		nx = maxi(1, int((bounds[1] - bounds[0]) / cell))
		nz = maxi(1, int((bounds[3] - bounds[2]) / cell))
		g.resize(nx * nz)
		g.fill(1)
		A.region = Rect2i(0, 0, nx, nz)
		A.cell_size = Vector2(1, 1)
		A.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		A.default_compute_heuristic = AStarGrid2D.HEURISTIC_EUCLIDEAN
		A.default_estimate_heuristic = AStarGrid2D.HEURISTIC_EUCLIDEAN
		A.update()
		for i in nx:
			var X := x0 + (i + .5) * cell
			for j in nz:
				var Z := z0 + (j + .5) * cell
				for b in blockers:
					if b[5] <= 0.15:
						continue
					if X > b[0] - pad and X < b[1] + pad and Z > b[2] - pad and Z < b[3] + pad:
						g[i * nz + j] = 0
						A.set_point_solid(Vector2i(i, j), true)
						break

	func tu_do(i: int, j: int) -> bool:
		return g[i * nz + j] == 1

	func cell_of(x: float, z: float) -> Vector2i:
		return Vector2i(int(clampf((x - x0) / cell, 0, nx - 1)), int(clampf((z - z0) / cell, 0, nz - 1)))

	func world(c: Vector2i) -> Vector2:
		return Vector2(x0 + (c.x + .5) * cell, z0 + (c.y + .5) * cell)

	func nearest_free(c: Vector2i) -> Vector2i:
		if tu_do(c.x, c.y):
			return c
		for r in range(1, 9):
			for di in range(-r, r + 1):
				for dj in [-r, r]:
					var a: int = c.x + di
					var b: int = c.y + dj
					if a >= 0 and a < nx and b >= 0 and b < nz and tu_do(a, b):
						return Vector2i(a, b)
			for dj in range(-r, r + 1):
				for di in [-r, r]:
					var a: int = c.x + di
					var b: int = c.y + dj
					if a >= 0 and a < nx and b >= 0 and b < nz and tu_do(a, b):
						return Vector2i(a, b)
		return c

	func thong(a: Vector2, b_: Vector2) -> bool:
		# duong thang a->b_ khong cat o bi chan (de cat goc, di thang thay vi zic zac theo o)
		var d := b_ - a
		if d.length() < .01:
			return true
		var ng := Vector2(-d.y, d.x).normalized() * .14     # be ngang than, khong cat sat goc tuong
		var n := maxi(1, int(d.length() / (cell * .2)))
		for k in range(1, n + 1):
			var p := a + d * (float(k) / n)
			for o in [Vector2.ZERO, ng, -ng]:
				var q: Vector2 = p + o
				var c := cell_of(q.x, q.y)
				if not tu_do(c.x, c.y):
					return false
		return true

	func path(p0: Vector2, p1: Vector2):
		var s := nearest_free(cell_of(p0.x, p0.y))
		var t := nearest_free(cell_of(p1.x, p1.y))
		if s == t:
			return [world(t)]
		var ids := A.get_id_path(s, t)
		if ids.is_empty():
			return null
		var out := []
		for c in ids:
			out.append(world(c))
		if out.size() > 1:
			out.pop_front()
		return out


# ------------------------------------------------------------------ thang mu
var H: Dictionary                 # hang so
var navs := [null, null]
var tang := 0
var target_tang := 0
var cau = null
var cau_mo := true
var b: NutP
var h: NutP
var ham: NutP
var limbs := {}
var tents := []                   # [NutP, Vector3 goc, pha]
var moving := false
var walk := 0.0
var dong := 0.0                   # 0..1: muc dang di, chuyen dan (khong giat khi toi tung o duong di)
var bien := 0.40                  # bien do vung tay chan, chuyen dan giua di dao / san
var _t_sync := -1
var pos := Vector3.ZERO
var yaw := 0.0
var state := "sleep"
var hp := 6
var path = null
var target = null                 # Vector2 hoac null
var repath := 0.0
var stun := 0.0
var alert := 0.0
var growl_t := 2.0
var step_t := 0.0
var flinch := 0.0
var vet := []
var nhanh := 1.0                  # che do 2 nguoi: quai manh hon (di nhanh hon)
var vel := Vector2.ZERO           # van toc muot (tranh giat than khi doi huong o moi o luoi)


func _init(H_: Dictionary, N: Dictionary, tent_ds: Array, home: Vector2) -> void:
	H = H_
	b = N["mon_b"]
	h = N["mon_h"]
	ham = N["mon_ham"]
	for k in ["legL", "legR", "armL", "armR"]:
		limbs[k] = N["mon_" + k]
	for t in tent_ds:
		tents.append([N[t[0]], Vector3(t[1][0], t[1][1], t[1][2]), t[2]])
	pos = Vector3(home.x, 0.0, home.y)


func nav() -> Luoi:
	return navs[tang] if navs[tang] != null else navs[0]


func xz() -> Vector2:
	return Vector2(pos.x, pos.z)


func hear(pt: Vector2, loud: float, tang_: int = 0) -> bool:
	if state == "sleep" or state == "dead":
		return false
	if tang_ != tang:
		loud *= 0.5
		if not cau_mo:
			return false
	var d := Vector2(pt.x - pos.x, pt.y - pos.z).length()
	if d < loud:
		var moi: bool = target == null or tang_ != target_tang or (pt - target).length() > .8
		target = pt
		target_tang = tang_
		if moi:
			path = null
		state = "hunt"
		alert = 9.0
		return true
	return false


func _bat_dau_leo(len_: bool) -> void:
	var S: Dictionary = H["STAIR"]
	var L2: Array = H["LO2"]
	var F2: float = H["FLOOR2_Y"]
	var sx: float = (S["x0"] + S["x1"]) / 2
	var B := Vector3(sx, 0.0, S["z_chan"] + .25)
	var St := Vector3(sx, F2, S["z_dinh"] - .05)
	var T := Vector3(L2[1] + .50, F2, S["z_dinh"] - .15)
	cau = {"pts": [B, St, T] if len_ else [T, St, B], "i": 1, "len_": len_}
	vel = Vector2.ZERO
	path = null


func _leo_tick(dt: float, spd: float) -> void:
	var c: Dictionary = cau
	var tp: Vector3 = c["pts"][c["i"]]
	var dx := tp.x - pos.x
	var dy := tp.y - pos.y
	var dz := tp.z - pos.z
	var dd := sqrt(dx * dx + dz * dz)
	if dd < .12:
		pos.y = tp.y
		c["i"] += 1
		if c["i"] >= c["pts"].size():
			tang = 1 if c["len_"] else 0
			cau = null
			path = null
		return
	var k := minf(1.0, spd * .75 * dt / dd)
	pos += Vector3(dx, dy, dz) * k
	yaw = atan2(-dx, -dz)
	moving = true
	walk += dt * 5.0


func shot() -> String:
	hp -= 1
	flinch = 1.0
	if vet.size() < 6:
		# vet dan dan sat da nguc (than gay cua thang mu): mat truoc nguc lui vao o hai ben
		var vx := randf_range(-.10, .10)
		var vy := randf_range(1.14, 1.44)
		var vz := -(.064 - .5 * (vy - 1.25) * (vy - 1.25) - 2.4 * vx * vx) - .004
		vet.append(Vector3(vx, vy, vz))
	if hp <= 0:
		state = "dead"
		return "kill"
	return "hit"


func wander_pt() -> Vector2:
	if cau_mo and navs[1] != null and randf() < .25:
		target_tang = 1 - tang
	else:
		target_tang = tang
	if target_tang != tang:
		return xz()
	var n := nav()
	for _i in 30:
		var i := randi() % n.nx
		var j := randi() % n.nz
		if n.tu_do(i, j):
			return n.world(Vector2i(i, j))
	return xz()


func update(dt: float, pl: Vector2, ev: Array, player_tang: int = 0) -> void:
	flinch = maxf(0.0, flinch - dt * 2.6)
	if state == "sleep" or state == "dead":
		return
	if cau != null:
		_leo_tick(dt, (2.95 if state == "hunt" else 1.4) * nhanh)
		step_t += dt
		return
	if stun > 0:
		stun -= dt
		if stun <= 0:
			state = "hunt"
			target = wander_pt()
			path = null
		return
	alert = maxf(0.0, alert - dt)
	if state == "hunt" and alert <= 0:
		state = "wander"
		target = null
	var d_pl := Vector2(pl.x - pos.x, pl.y - pos.z).length()
	if player_tang != tang:
		d_pl = 99.0
	if d_pl < 2.2:
		if target == null or (target - pl).length() > 0.6:
			target = pl
			path = null
		state = "hunt"
		alert = maxf(alert, 5.0)
		target_tang = tang
	if target == null:
		target = wander_pt()
		path = null
	var di: Vector2 = target
	var S: Dictionary = H["STAIR"]
	var L2: Array = H["LO2"]
	if target_tang != tang and cau_mo and navs[1] != null:
		var sx: float = (S["x0"] + S["x1"]) / 2
		di = Vector2(sx, S["z_chan"] + .25) if tang == 0 else Vector2(L2[1] + .50, S["z_dinh"] - .15)
		if (di - xz()).length() < .35:
			_bat_dau_leo(tang == 0)
			return
	elif target_tang != tang:
		target_tang = tang
		target = null
		return
	repath -= dt
	if path == null or repath <= 0:
		repath = 0.75
		path = nav().path(xz(), di)
		# bo o dau neu da di qua no (tranh quay nguoc lai mot ti moi lan tim duong)
		if path != null and path.size() > 1:
			var p0: Vector2 = path[0]
			var p1: Vector2 = path[1]
			if (p1 - xz()).length() < (p1 - p0).length():
				path.pop_front()
	var spd := (2.95 if state == "hunt" else 1.00) * nhanh
	moving = false
	var muon := Vector2.ZERO          # huong muon di (da nhan toc do)
	if (path == null or path.is_empty()) and d_pl < 3.2:
		var dpl := pl - xz()
		if dpl.length() > 0.05:
			muon = dpl.normalized() * spd
	if path != null and not path.is_empty():
		var tp: Vector2 = path[0]
		var dd := (tp - xz()).length()
		while dd < 0.18 and path.size() > 1:
			path.pop_front()
			tp = path[0]
			dd = (tp - xz()).length()
		# nhin xa: bo cac diem giua neu di thang toi diem sau duoc
		while path.size() > 1 and nav().thong(xz(), path[1]):
			path.pop_front()
		tp = path[0]
		dd = (tp - xz()).length()
		if dd < 0.18:
			path.pop_front()
			if path.is_empty() and target_tang == tang:
				target = null
		else:
			muon = (tp - xz()) / dd * minf(spd, spd * (0.45 + dd) if path.size() == 1 else spd)
	# tang / giam toc tu tu, doi huong vong cung chu khong be gap
	vel = vel.move_toward(muon, dt * (12.0 if state == "hunt" else 5.0))
	if vel.length() > 0.08:
		var moi := xz() + vel * dt
		var cm := nav().cell_of(moi.x, moi.y)
		var c0 := nav().cell_of(pos.x, pos.z)
		if not nav().tu_do(cm.x, cm.y) and nav().tu_do(c0.x, c0.y) and muon.length() > 0.01:
			vel = muon                  # sap cua lan vao tuong: be thang theo duong di
			moi = xz() + vel * dt
		pos.x = moi.x
		pos.z = moi.y
		moving = true
		var want := atan2(-vel.x, -vel.y)
		yaw += wrapf(want - yaw, -PI, PI) * minf(1.0, dt * 5.0)
	else:
		vel = Vector2.ZERO
	if moving:
		walk += dt * (6.6 if state == "hunt" else 3.2)
	var nen: float = H["FLOOR2_Y"] if tang == 1 else 0.0
	pos.y = nen + absf(sin(walk)) * 0.018 * dong
	step_t += dt * (1.6 if state == "hunt" else 0.7)
	growl_t -= dt
	if growl_t <= 0:
		growl_t = randf_range(5.0, 11.0) if state != "hunt" else randf_range(2.2, 4.0)
		ev.append(["growl", clampf(1.25 - d_pl / 16.0, 0.12, 1.0)])


func hide() -> void:
	b.gone = true
	h.gone = true
	for k in limbs:
		limbs[k].gone = true
	for t in tents:
		t[0].gone = true


func sync() -> void:
	if state == "dead":
		return
	# do tre giua hai lan ve (de vung tay chan / nghieng than chuyen dan, ke ca luc canh hu tu dat moving)
	var now := Time.get_ticks_usec()
	var dt := 0.0 if _t_sync < 0 else minf(0.1, (now - _t_sync) / 1e6)
	_t_sync = now
	dong = move_toward(dong, 1.0 if moving else 0.0, dt * 4.0)
	bien = move_toward(bien, 0.62 if state == "hunt" else 0.40, dt * 1.5)
	var hip: Array = H["MON_HIP"]
	var sho: Array = H["MON_SHO"]
	var neck := Vector3(0, H["MON_NECK"], 0)
	var hong := Vector3(0, hip[1], 0)
	var lean := -0.10 * dong
	b.Rm = null
	h.Rm = null
	b.yaw = yaw
	b.pitch = lean + 0.45 * flinch
	var Rb := Basis(Vector3.UP, yaw)
	var Rbl := Rb * Basis(Vector3.RIGHT, b.pitch)       # than nghieng quanh hong, khong quanh ban chan
	b.pos = pos + hong - Rbl * hong
	var hyaw := yaw + 0.22 * sin(step_t * 1.1)
	h.pos = pos + hong + Rbl * (neck - hong)
	h.yaw = hyaw
	h.pitch = -0.18 + 0.60 * flinch + lean
	var sw := sin(walk) * bien * dong
	for row in [["legL", -1, hip, 1.0], ["legR", 1, hip, -1.0], ["armL", -1, sho, -0.75],
			["armR", 1, sho, 0.75]]:
		var nd: NutP = limbs[row[0]]
		var pv: Array = row[2]
		var off := Vector3(row[1] * pv[0], pv[1], pv[2])
		var la_tay: bool = row[0].begins_with("arm")
		nd.Rm = null
		nd.pos = (pos + hong + Rbl * (off - hong)) if la_tay else (pos + Rb * off)
		nd.yaw = yaw
		nd.pitch = sw * row[3] + (0.06 if la_tay else 0.0)
	for t in tents:
		var nd: NutP = t[0]
		var ph: float = t[2]
		nd.Rm = null
		nd.pos = pos + hong + Rbl * (neck + t[1] - hong)
		nd.yaw = yaw + 0.34 * sin(step_t * 1.7 + ph)
		nd.pitch = 0.26 * sin(step_t * 1.25 + ph * 1.6)
