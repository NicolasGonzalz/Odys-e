class_name Zones
## Les cinq zones de la carte (en-tête « zones » de decor.bin) : dans laquelle on est, et de combien.

static var _all: Array[Dictionary] = [] # {id, number, name, polygon}


static func learn(decor: Dictionary) -> void:
	_all.clear()
	for zone: Dictionary in decor.get("zones", []):
		var outline := PackedVector2Array()
		for corner: Array in zone.polygon:
			outline.append(Vector2(corner[0], corner[1]))
		var title: PackedStringArray = zone.name.split(" — ")
		_all.append({"id": zone.id, "number": title[0], "name": title[-1].get_slice(" (", 0), "polygon": outline})


## La zone qui contient ce point, ou {}.
static func at(feet: Vector3) -> Dictionary:
	for zone in _all:
		if Geometry2D.is_point_in_polygon(Vector2(feet.x, feet.z), zone.polygon):
			return zone
	return {}


## id -> part de chaque zone ici (somme 1) : elles se fondent sur `blend_m` mètres à leurs frontières.
static func shares(feet: Vector3, blend_m: float) -> Dictionary:
	var found := {}
	var total := 0.0
	for zone in _all:
		var share := clampf(0.5 + _depth(Vector2(feet.x, feet.z), zone.polygon) / blend_m, 0.0, 1.0)
		if share > 0.0:
			found[zone.id] = share
			total += share
	for id: String in found:
		found[id] /= total
	return found


## Distance au bord, positive à l'intérieur.
static func _depth(point: Vector2, outline: PackedVector2Array) -> float:
	var nearest := INF
	for i in outline.size():
		var on_edge := Geometry2D.get_closest_point_to_segment(point, outline[i], outline[(i + 1) % outline.size()])
		nearest = minf(nearest, point.distance_to(on_edge))
	return nearest if Geometry2D.is_point_in_polygon(point, outline) else -nearest
