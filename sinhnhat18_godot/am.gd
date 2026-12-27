class_name Am
extends Node
# Am thanh: cung ten voi ban Python (events.append('growl') ...). Mot tieng co the
# co vai ban thu that, choi ngau nhien mot ban. Nhac nen piano: im mot luc lau
# roi vang mot bai, co tieng lon thi nho dan roi tat (nhu NhacNen ben Python).

var bang := {}                # ten -> [AudioStream]
var lon := {}
var kenh: Array = []
var nhac_bai: Array = []
var nhac: AudioStreamPlayer
var cho := 45.0
var to := 0.8


func _ready() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://du_lieu/am.json"))
	for k in d["bang"]:
		var ds := []
		for f in d["bang"][k]:
			var s = _nap("res://du_lieu/am/" + f)
			if s:
				ds.append(s)
		bang[k] = ds
	for k in d["lon"]:
		lon[k] = true
	for f in d["nhac"]:
		var s = _nap("res://du_lieu/am/" + f)
		if s:
			nhac_bai.append(s)
	for i in 16:
		var p := AudioStreamPlayer.new()
		add_child(p)
		kenh.append(p)
	var dem := 0
	for k in bang:
		dem += bang[k].size()
	print("[am] nap ", bang.size(), " tieng (", dem, " file), ", nhac_bai.size(), " bai nhac")
	nhac = AudioStreamPlayer.new()
	add_child(nhac)
	cho = randf_range(30.0, 60.0)


# bo tieng rieng cua mot cua (am_c2.json ...): thay han bo tieng cua 1, giong ban Python
# (moi cua co bo tieng rieng: NgSfx, DnSfx ...).
func nap_bang(ten: String) -> void:
	var p := "res://du_lieu/am_%s.json" % ten
	if not FileAccess.file_exists(p):
		return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(p))
	bang = {}
	for k in d["bang"]:
		var ds := []
		for f in d["bang"][k]:
			var s = _nap("res://du_lieu/am/" + f)
			if s:
				ds.append(s)
		bang[k] = ds
	print("[am] bo tieng ", ten, ": ", bang.size(), " tieng")


func _nap(duong: String):
	if not ResourceLoader.exists(duong):
		return null
	return load(duong)


func play(ten: String, vol: float = 1.0) -> void:
	if ten == "ambience" or not bang.has(ten) or bang[ten].is_empty():
		return
	if lon.has(ten):
		im_lang()
	for p in kenh:
		if not p.playing:
			p.stream = bang[ten].pick_random()
			p.volume_db = linear_to_db(maxf(0.0001, vol * to))
			p.play()
			return


# tieng lap mai (nhac cang, nhac ki uc ...): vong(ten, vol) - vol = 0 thi im
var vong_kenh := {}


func vong(ten: String, vol: float) -> void:
	if not bang.has(ten) or bang[ten].is_empty():
		return
	var p: AudioStreamPlayer = vong_kenh.get(ten)
	if p == null:
		if vol <= 0.001:
			return
		p = AudioStreamPlayer.new()
		var s = bang[ten][0].duplicate()
		if "loop" in s:
			s.loop = true
		p.stream = s
		add_child(p)
		vong_kenh[ten] = p
		p.play()
	p.volume_db = linear_to_db(maxf(0.0001, vol * to))
	if vol <= 0.001 and p.playing:
		p.stop()
		vong_kenh.erase(ten)
		p.queue_free()


# tat dan mot tieng dang vang (sfx.s[ten].fadeout ben Python)
func tat(ten: String, giay: float = .5) -> void:
	if not bang.has(ten):
		return
	for p in kenh:
		if p.playing and p.stream in bang[ten]:
			var tw := create_tween()
			tw.tween_property(p, "volume_db", -60.0, giay)
			tw.tween_callback(p.stop)


func dung_het() -> void:
	for p in kenh:
		p.stop()


func im_lang(giay: float = 25.0) -> void:
	cho = maxf(cho, giay)
	if nhac.playing:
		var tw := create_tween()
		tw.tween_property(nhac, "volume_db", -60.0, 2.5)
		tw.tween_callback(nhac.stop)


func _process(dt: float) -> void:
	if nhac_bai.is_empty() or nhac.playing:
		return
	cho -= dt
	if cho > 0:
		return
	nhac.stream = nhac_bai.pick_random()
	nhac.volume_db = linear_to_db(0.55 * to)
	nhac.play()
	cho = randf_range(80.0, 160.0)
