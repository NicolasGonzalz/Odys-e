class_name PlacesKnown
## Les lieux nommés de la carte : leur nom, ceux qu'on a déjà vus, et celui vers lequel pointe la boussole.

static var target := "" # identifiant du lieu visé, ou « »
static var _names := {} # identifiant -> nom affiché


## Retient les noms (en-tête « names » de decor.bin).
static func learn(decor: Dictionary) -> void:
	_names = decor.get("names", {})


static func name_of(id: String) -> String:
	return _names.get(id, id.replace("_", " "))


## [{id, position}] : les lieux dont le carré de carte est connu (carte commune ou souvenirs).
static func seen() -> Array[Dictionary]:
	var known := _chunks()
	var found: Array[Dictionary] = []
	for marker: Dictionary in Game.world.get_markers():
		if marker.kind == 1 and known.has(_chunk_of(marker.position)):
			found.append(marker)
	return found


## Ce point est-il dans un carré de carte connu ?
static func is_seen(place: Vector3) -> bool:
	return place.is_finite() and _chunks().has(_chunk_of(place))


static func _chunks() -> Dictionary:
	var known := {}
	for shared: bool in [true, false]:
		for cell: Vector2i in Game.session.get_map_chunks(shared):
			known[cell] = true
	return known


static func _chunk_of(place: Vector3) -> Vector2i:
	var chunk := float(OdysseeSession.get_map_chunk_meters())
	return Vector2i(floori(place.x / chunk), floori(place.z / chunk))


static func position_of(id: String) -> Vector3:
	for marker: Dictionary in Game.world.get_markers():
		if marker.kind == 1 and marker.id == id:
			return marker.position
	return Vector3.INF
