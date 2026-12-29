class_name SoundBank
## Les sons de art/exports/audio, par nom : chaque nom a une ou plusieurs variantes (<nom>_1.ogg,
## <nom>_2.ogg…), tirées au hasard sans répéter la dernière.

const FOLDERS := ["pas", "recolte", "interface", "ambiances", "robot", "survie", "armes", "betes", "ciel", "monstres", "arenes", "trame"]

static var _variants := {} # nom -> Array[AudioStream]
static var _last := {} # nom -> rang de la dernière variante jouée


## Une variante du son, ou null s'il n'existe pas.
static func pick(name: String) -> AudioStream:
	var streams := _load(name)
	if streams.is_empty():
		return null
	var rank := randi() % streams.size()
	if streams.size() > 1 and rank == _last.get(name, -1):
		rank = (rank + 1) % streams.size()
	_last[name] = rank
	return streams[rank]


static func _load(name: String) -> Array:
	if _variants.has(name):
		return _variants[name]
	var streams := []
	for folder: String in FOLDERS:
		var base := "res://assets/audio/%s/%s_" % [folder, name]
		while ResourceLoader.exists(base + "%d.ogg" % (streams.size() + 1)):
			streams.append(load(base + "%d.ogg" % (streams.size() + 1)))
	if streams.is_empty():
		push_warning("Son introuvable : %s (scripts/godot_assets.py ?)" % name)
	_variants[name] = streams
	return streams
