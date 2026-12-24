class_name LeafLods
## Arbres et buissons à feuilles (lowpoly/foliage.py) : leurs feuilles sont une surface à part,
## dont le jeu dessine une partie de moins en moins grande avec la distance. Godot ne sait pas
## simplifier des feuilles séparées : on lui donne nous-mêmes les versions allégées.

const SUFFIX := "_feuilles" # fin du nom du matériau des feuilles
## Détail perdu à l'écran (m) -> part des feuilles gardée.
const KEPT := {0.05: 0.55, 0.14: 0.25, 0.40: 0.08}


static func has_leaves(mesh: Mesh) -> bool:
	for surface in mesh.get_surface_count():
		if _is_leaves(mesh.surface_get_material(surface)):
			return true
	return false


static func build(mesh: Mesh) -> ArrayMesh:
	var builder := ImporterMesh.new()
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var material := mesh.surface_get_material(surface)
		var leaves := _is_leaves(material)
		var lods := _thinned(arrays[Mesh.ARRAY_INDEX]) if leaves else _simplified(arrays)
		if leaves and material is BaseMaterial3D:
			material.cull_mode = BaseMaterial3D.CULL_DISABLED # une feuille se voit des deux côtés
		builder.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods, material)
	return builder.get_mesh()


static func _is_leaves(material: Material) -> bool:
	return material != null and material.resource_name.ends_with(SUFFIX)


## Tire au sort (toujours pareil) les triangles gardés à chaque distance.
static func _thinned(indices: PackedInt32Array) -> Dictionary:
	var order := range(indices.size() / 3)
	seed(1)
	order.shuffle()
	randomize()
	var lods := {}
	for error: float in KEPT:
		var kept := PackedInt32Array()
		for triangle: int in order.slice(0, int(order.size() * KEPT[error])):
			kept.append_array(indices.slice(triangle * 3, triangle * 3 + 3))
		lods[error] = kept
	return lods


## Versions allégées du bois, calculées par Godot.
static func _simplified(arrays: Array) -> Dictionary:
	var wood := ImporterMesh.new()
	wood.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	wood.generate_lods(MeshSmoother.LOD_MERGE_ANGLE, MeshSmoother.LOD_SPLIT_ANGLE, [])
	var lods := {}
	for i in wood.get_surface_lod_count(0):
		lods[wood.get_surface_lod_size(0, i)] = wood.get_surface_lod_indices(0, i)
	return lods
