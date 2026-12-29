class_name FloodView
## L'eau dormante des rues de la ville et des marais : une nappe posée sur la grille calculée avec la carte
## (tools/worldgen/odyssee_world/flood.py). Affichage seulement : on y marche comme sur le sol.

const SHADER := preload("res://shaders/flood.gdshader")
const CHUNK := 32 # cases par morceau : seuls ceux qu'on voit sont dessinés
const SEEN_M := 420.0
const PADS := {"centrale": 1.0} # zones où flottent des nénuphars

static var _materials: Array[ShaderMaterial] = []


## `flood` : une entrée de « floods » (en-tête de decor.bin).
static func build(flood: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "Flood_%s" % flood.zone
	var levels := Marshalls.base64_to_raw(flood.levels)
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("pads", PADS.get(flood.zone, 0.0))
	_materials.append(material)
	for row in range(0, int(flood.rows) - 1, CHUNK):
		for col in range(0, int(flood.cols) - 1, CHUNK):
			var mesh := _sheet(flood, levels, Vector2i(col, row))
			if mesh:
				root.add_child(_view(mesh, material))
	return root


## La couleur de la brume, que l'eau reflète quand elle ne voit rien d'autre.
static func reflect_mist(color: Color) -> void:
	for material in _materials:
		material.set_shader_parameter("mist", color)


static func _view(mesh: ArrayMesh, material: ShaderMaterial) -> MeshInstance3D:
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.material_override = material
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	view.visibility_range_end = SEEN_M
	return view


## Un morceau : les cases dont les quatre coins ont de l'eau. `levels` : hauteurs en cm (u16), 0 sans eau.
static func _sheet(flood: Dictionary, levels: PackedByteArray, from: Vector2i) -> ArrayMesh:
	var points := PackedVector3Array()
	for r in range(from.y, mini(from.y + CHUNK, int(flood.rows) - 1)):
		for c in range(from.x, mini(from.x + CHUNK, int(flood.cols) - 1)):
			var corners: Array[Vector3] = []
			for at: Vector2i in [Vector2i(c, r), Vector2i(c + 1, r), Vector2i(c + 1, r + 1), Vector2i(c, r + 1)]:
				var level := levels.decode_u16((at.y * int(flood.cols) + at.x) * 2) / 100.0
				if level > 0.0:
					corners.append(Vector3(flood.origin[0] + at.x * flood.cell_m, level, flood.origin[1] + at.y * flood.cell_m))
			if corners.size() == 4:
				points.append_array([corners[0], corners[1], corners[2], corners[0], corners[2], corners[3]])
	if points.is_empty():
		return null
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh
