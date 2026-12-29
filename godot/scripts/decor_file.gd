class_name DecorFile
## Lecture de decor.bin (écrit par tools/worldgen/export_decor.py) : les éléments du décor et leurs
## instances. Format décrit dans export_decor.py.

const MAGIC := "ODEC"
const VERSION := 1


## { "elements": [{name, mesh, cull_m, parts, instances: PackedFloat32Array}…] }, ou {} si absent
## ou illisible. Chaque instance tient 7 nombres : x, y, z (m, repère de la carte), cap (°),
## échelle x, y, z.
static func read(path: String) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_buffer(4).get_string_from_ascii() != MAGIC:
		push_warning("Décor introuvable ou illisible : %s" % path)
		return {}
	if file.get_16() != VERSION:
		push_warning("Décor d'une autre version : %s" % path)
		return {}
	var head: Dictionary = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	for element: Dictionary in head.elements:
		var count := file.get_32()
		element.instances = file.get_buffer(count * 28).to_float32_array()
	return head
