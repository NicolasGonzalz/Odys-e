class_name Models
## Les modèles 3D du jeu (art/exports, recopiés dans res://assets par scripts/godot_assets.py),
## avec une forme simple de secours quand un modèle manque.

static var _cache := {}


## Le modèle `chemin` (relatif à art/exports, sans extension : « vegetation/sapin »), ou null.
static func instantiate(path: String) -> Node3D:
	if not _cache.has(path):
		var file := "res://assets/%s.fbx" % path
		_cache[path] = load(file) if ResourceLoader.exists(file) else null
	var scene: PackedScene = _cache[path]
	return scene.instantiate() if scene else null


## Les maillages du modèle `chemin` et leur placement dans le modèle : [[Mesh, Transform3D]…].
## Pour le dessiner par milliers (MultiMesh) sans instancier sa scène.
static func meshes(path: String) -> Array:
	var model := instantiate(path)
	if model == null:
		return []
	var found := []
	_collect_meshes(model, Transform3D.IDENTITY, found)
	model.free()
	return found


static func _collect_meshes(node: Node, parent: Transform3D, found: Array) -> void:
	var here: Transform3D = parent * (node as Node3D).transform if node is Node3D else parent
	if node is MeshInstance3D and node.mesh:
		found.append([node.mesh, here])
	for child in node.get_children():
		_collect_meshes(child, here, found)


## Une forme de base : `kind` « box », « cylinder », « sphere » ou « capsule », taille en mètres,
## posée sur le sol (son bas à y = 0).
static func shape(kind: String, size: Vector3, color: Color) -> Node3D:
	var view := MeshInstance3D.new()
	match kind:
		"cylinder":
			view.mesh = CylinderMesh.new()
		"sphere":
			view.mesh = SphereMesh.new()
		"capsule":
			view.mesh = CapsuleMesh.new()
		_:
			view.mesh = BoxMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	view.material_override = material
	view.scale = size if kind != "sphere" else size * 0.5
	if kind == "sphere":
		view.mesh.radius = 1.0
		view.mesh.height = 2.0
	view.position.y = size.y / 2.0
	var anchor := Node3D.new()
	anchor.add_child(view)
	return anchor
