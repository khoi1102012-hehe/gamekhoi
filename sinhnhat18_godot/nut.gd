class_name NutP
extends RefCounted
# Mot vat the giong Node cua ban Python: pos, yaw, pitch, Rm (ma tran xoay tuy y),
# gone (an han), visible (chi dung cho tay cam do). Moi khung goi ap() de dat vao Godot.

var mi: MeshInstance3D
var ten := ""
var pos := Vector3.ZERO
var yaw := 0.0
var pitch := 0.0
var Rm = null                 # Basis hoac null
var gone := false
var visible := true
var vm := false               # tay cam do / hai ban tay: theo co visible
var bc := Vector3.ZERO        # tam khoi (toa do rieng)
var br := 0.0
var _vat: ShaderMaterial = null
var khu                       # khu chua no (de dang ky vat lieu rieng)


func ap() -> void:
	# tay cam do: theo co visible; vat khac: chi can chua bi an (gone)
	mi.visible = (visible and not gone) if vm else not gone
	if not mi.visible:
		return
	if Rm != null:
		mi.transform = Transform3D(Rm, pos)
	elif pitch != 0.0:
		mi.transform = Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch), pos)
	else:
		mi.transform = Transform3D(Basis(Vector3.UP, yaw), pos)


func dat_em(v: float, chi_sang := false) -> void:
	# doi do tu sang cua ca vat (nhu N['gate_gl'].E[:] = v ben Python)
	if _vat == null:
		_vat = khu.vat_rieng()
		mi.mesh.surface_set_material(0, _vat)
	_vat.set_shader_parameter("em_dat", v)
	_vat.set_shader_parameter("em_chi_sang", chi_sang)


func R() -> Basis:
	if Rm != null:
		return Rm
	return Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
