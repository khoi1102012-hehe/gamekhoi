class_name DnMu
extends RefCounted
# Con quai trong den (chep class DnLord + DnMu cua ban Python): than, dau chum mat,
# hai xuc tu lon, bon xuc tu nho, sau xuc tu chan. Hinh thai kinh di: toc, mat, bung,
# them sau xuc tu; mat_dau: dau bi ban nat.

const DN_SHO := [0.62, 2.72, 0.16]
const DN_NECK := Vector3(0.0, 2.72, 0.46)
const DN_TENT := [Vector3(-.46, 2.70, -.44), Vector3(.46, 2.70, -.44),
		Vector3(-.62, 2.16, -.40), Vector3(.62, 2.16, -.40)]
var DN_LEGS: Array = []
var DN_TENT2: Array = []

var nav
var body: NutP
var head: NutP
var armL: NutP
var armR: NutP
var shadow: NutP
var tents: Array = []
var legs: Array = []
var ve_nodes: Array = []
var toc: NutP
var mat: NutP
var bung: NutP
var cut: NutP
var tent2: Array = []
var nodes: Array = []

var home := Vector2.ZERO
var pos := Vector3.ZERO
var yaw := 0.0
var state := "dung"            # dung / san / dap / choang / im / chet / kich
var path = null
var repath := 0.0
var sway := 0.0
var dang_di := false
var buoc_cd := 0.0
var choang := 0.0
var trung := 0
var lean := 0.0
var kinh_di := false
var mat_dau := false
var nga := 0.0
var ve_walk := 0.0
var _MU_SUNG_LUC := 7
var _MU_CHOANG := 3.0


func _init(N: Dictionary, nav_, home_: Vector2, H: Dictionary) -> void:
	nav = nav_
	for i in 6:
		DN_LEGS.append(Vector3(cos(TAU * i / 6) * .44, .92, sin(TAU * i / 6) * .44))
	for v in H["DN_TENT2"]:
		DN_TENT2.append(Vector3(v[0], v[1], v[2]))
	_MU_SUNG_LUC = int(H["DN_MU_SUNG_LUC"])
	_MU_CHOANG = float(H["DN_MU_CHOANG"])
	body = N["lord.ve.body"]
	head = N["lord.ve.head"]
	armL = N["lord.ve.armL"]
	armR = N["lord.ve.armR"]
	shadow = N["lord.ve.shadow"]
	for i in 4:
		tents.append(N["lord.ve.tents.%d" % i])
	for i in 6:
		legs.append(N["lord.ve.legs.%d" % i])
	ve_nodes = [body, head, armL, armR, shadow] + tents + legs
	toc = N["lord.toc"]
	mat = N["lord.mat"]
	bung = N["lord.bung"]
	cut = N["lord.cut"]
	for i in DN_TENT2.size():
		tent2.append(N["lord.tent2.%d" % i])
	for nd in [toc, mat, bung, cut] + tent2:
		nd.visible = false
	nodes = ve_nodes + [toc, mat, bung] + tent2 + [cut]
	home = home_
	pos = Vector3(home.x, 0, home.y)
	sync()


func xz() -> Vector2:
	return Vector2(pos.x, pos.z)


func dist_to(p: Vector2) -> float:
	return Vector2(p.x - pos.x, p.y - pos.z).length()


func wake() -> void:
	if state == "dung":
		state = "san"


func hide() -> void:
	for nd in nodes:
		nd.visible = false


func shot(ev: Array, manh := false) -> String:
	ev.append(["cong", 1.0 if manh else .75])
	if state in ["chet", "im", "choang"]:
		return "cong"
	trung += _MU_SUNG_LUC if manh else 1
	if trung >= _MU_SUNG_LUC:
		trung = 0
		state = "choang"
		choang = _MU_CHOANG
		path = null
		ev.append(["roar", .8])
		return "choang"
	return "cong"


func quay_ve(p: Vector2, dt: float, tocd := 5.0) -> void:
	var want := atan2(p.x - pos.x, p.y - pos.z)
	var dy := fposmod(want - yaw + PI, TAU) - PI
	yaw += dy * minf(1.0, dt * tocd)


func di_toi(dich: Vector2, dt: float, spd: float) -> bool:
	if dist_to(dich) < .35:
		path = null
		return true
	repath -= dt
	if path == null or repath <= 0:
		repath = .45
		path = nav.path(xz(), dich)
	var buoc := spd * dt
	if path != null and not path.is_empty():
		var tg: Vector2 = path[0]
		var dx := tg.x - pos.x
		var dz := tg.y - pos.z
		var dd := Vector2(dx, dz).length()
		if dd < .2:
			path.pop_front()
		else:
			var b := minf(buoc, dd)
			pos.x += dx / dd * b
			pos.z += dz / dd * b
			dang_di = true
			quay_ve(tg, dt)
	return false


func _ve_sync(mad: float, moving: bool) -> void:
	# DnLord.sync (khong bao gio o trang thai ngoi 'ngu')
	var R := Basis(Vector3.UP, yaw)
	var base := pos
	body.pos = base
	body.yaw = yaw
	body.pitch = lean
	shadow.pos = Vector3(pos.x, 0, pos.z)
	shadow.visible = true
	var hyaw := yaw + .16 * sin(sway * 1.1)
	head.pos = base + R * DN_NECK
	head.yaw = hyaw
	head.pitch = -0.14
	var amp := (0.70 if mad > 0 else 0.46) if moving else 0.0
	var sw := sin(ve_walk) * amp
	for pr in [[armL, -1.0, -1.0], [armR, 1.0, 1.0]]:
		var nd: NutP = pr[0]
		var sx: float = pr[1]
		nd.pos = base + R * Vector3(sx * DN_SHO[0], DN_SHO[1], DN_SHO[2])
		nd.yaw = yaw + sx * .10
		nd.pitch = sw * pr[2] * .55 + .08
	var Rh := Basis(Vector3.UP, hyaw)
	for i in tents.size():
		var nd: NutP = tents[i]
		nd.pos = base + Rh * DN_TENT[i]
		nd.yaw = hyaw + .55 * sin(sway * 2.3 + i * 1.3)
		nd.pitch = .42 * sin(sway * 1.7 + i * 1.9)
	for i in legs.size():
		var nd: NutP = legs[i]
		nd.pos = base + R * DN_LEGS[i]
		nd.pos.y = base.y + DN_LEGS[i].y
		nd.yaw = yaw + .30 * sin(ve_walk * .8 + i * 2.1)
		nd.pitch = .22 * sin(ve_walk + i * 1.05)


func sync() -> void:
	if dang_di:
		ve_walk += .034 * 6.2
	_ve_sync(1.0 if kinh_di else 0.0, dang_di)
	var R := Basis(Vector3.UP, yaw)
	var base := pos
	var Rh := Basis(Vector3.UP, head.yaw)
	for nd in [toc, mat]:
		nd.pos = base + R * DN_NECK - Rh * DN_NECK
		nd.Rm = Rh
		nd.visible = kinh_di and not mat_dau
	bung.pos = base
	bung.Rm = R
	bung.visible = kinh_di
	cut.pos = base
	cut.Rm = R
	cut.visible = mat_dau
	head.visible = not mat_dau
	var dung := state == "im"
	for i in tent2.size():
		var nd: NutP = tent2[i]
		var off: Vector3 = DN_TENT2[i]
		nd.pos = base + R * off
		var s := 0.0 if dung else sway
		nd.Rm = Basis(Vector3.UP, yaw + (-.5 if off.x < 0 else .5) + .6 * sin(s * 2.1 + i * 1.7)) \
				* Basis(Vector3.RIGHT, -.35 + .5 * sin(s * 1.6 + i * 2.3))
		nd.visible = kinh_di
	if dung:
		for nd in tents:
			nd.yaw = yaw
	if nga > 0:
		_nga()


static func sm(x: float) -> float:
	x = clampf(x, 0, 1)
	return x * x * (3 - 2 * x)


func _nga() -> void:
	var Rf := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, -1.45 * sm(nga)) * Basis(Vector3.UP, -yaw)
	var pv := Vector3(pos.x, 0, pos.z)
	for nd in nodes:
		if nd == shadow:
			continue
		var M = nd.Rm
		if M == null or nd in ve_nodes:
			M = Basis(Vector3.UP, nd.yaw) * Basis(Vector3.RIGHT, nd.pitch)
		nd.Rm = Rf * M
		nd.pos = pv + Rf * (nd.pos - pv)
