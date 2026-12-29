class_name Models
## Les modèles 3D du jeu (art/exports, recopiés dans res://assets par scripts/godot_assets.py),
## avec une forme simple de secours quand un modèle manque.

## Modèles aux formes naturelles : bombés en plus d'être lissés.
const ROUNDED := ["vegetation/arbre_mort", "vegetation/cocon", "vegetation/souche",
	"vegetation/tronc_couche", "vegetation/rocher_mousse", "vegetation/rocher_neige",
	"ressources/pierre", "ressources/filon", "ressources/minerai", "ressources/buche"]
const ROUNDED_SHARP_ANGLE := 100.0

## Constructions de plus de WEATHERED_M : murs salis en dégradés (weathered.gdshader).
const WEATHERED_FOLDER := "ruines/"
const WEATHERED_M := 6.0
const WEATHERED := preload("res://shaders/weathered.gdshader")

static var _cache := {}


## Le modèle `chemin` (relatif à art/exports, sans extension : « vegetation/sapin »), ou null.
static func instantiate(path: String) -> Node3D:
	if not _cache.has(path):
		var file := "res://assets/%s.fbx" % path
		_cache[path] = _load_smoothed(file, path) if ResourceLoader.exists(file) else null
	var scene: PackedScene = _cache[path]
	return scene.instantiate() if scene else null


## Charge un modèle et adoucit ses maillages, une seule fois par modèle (voir MeshSmoother).
static func _load_smoothed(file: String, path: String) -> PackedScene:
	var model: Node = load(file).instantiate()
	var rounded := ROUNDED.has(path)
	var sharp_angle := ROUNDED_SHARP_ANGLE if rounded else MeshSmoother.SHARP_ANGLE_DEG
	for view: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if view.mesh and LeafLods.has_leaves(view.mesh):
			view.mesh = LeafLods.build(view.mesh) # déjà éclairé en douceur par Blender
		elif view.mesh:
			view.mesh = MeshSmoother.smooth(view.mesh, sharp_angle, rounded)
		if path.begins_with(WEATHERED_FOLDER) and view.mesh and view.mesh.get_aabb().get_longest_axis_size() * view.scale.x > WEATHERED_M:
			_weather(view.mesh)
	var scene := PackedScene.new()
	scene.pack(model)
	model.free()
	return scene


## Remplace les matériaux du maillage, sauf les feuilles, par leur version usée.
static func _weather(mesh: Mesh) -> void:
	for surface in mesh.get_surface_count():
		var plain := mesh.surface_get_material(surface) as BaseMaterial3D
		if plain == null or plain.albedo_texture == null or plain.emission_enabled or plain.resource_name.ends_with(LeafLods.SUFFIX):
			continue
		var worn := ShaderMaterial.new()
		worn.shader = WEATHERED
		worn.set_shader_parameter("palette", plain.albedo_texture)
		mesh.surface_set_material(surface, worn)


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
