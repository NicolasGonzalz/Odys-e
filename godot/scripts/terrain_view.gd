extends Node3D
## Le relief de la carte, par blocs de 64 m : détaillé près de la caméra, simplifié au loin.
## Seulement l'affichage : la simulation lit le relief du fichier monde dans l'extension.

## Pas des points (en cases de 1 m) selon la distance du bloc à la caméra.
const LEVELS := [[180.0, 1], [450.0, 4], [INF, 16]]
const REBUILDS_PER_FRAME := 6
const RESCAN_DISTANCE := 16.0
## Couleurs du relief : réduites pour tenir en mémoire (la carte fait 4 × 3 km).
const COLORMAP_WIDTH := 2048

var _chunks := {} # Vector2i -> MeshInstance3D
var _steps := {} # Vector2i -> pas affiché
var _queue: Array[Vector2i] = []
var _scanned_at := Vector3.INF
var _material := StandardMaterial3D.new()


func _ready() -> void:
	_material.cull_mode = BaseMaterial3D.CULL_DISABLED # jupes vues des deux côtés
	_material.albedo_texture = _load_colormap()
	_material.roughness = 1.0


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not Game.world.is_loaded():
		return
	var focus := camera.global_position
	if focus.distance_to(_scanned_at) > RESCAN_DISTANCE:
		_scanned_at = focus
		_queue = _chunks_to_rebuild(focus)
	for i in mini(REBUILDS_PER_FRAME, _queue.size()):
		_rebuild(_queue.pop_front(), focus)


func _load_colormap() -> Texture2D:
	var image := Image.load_from_file(GamePaths.colormap_file())
	if image == null:
		return null
	image.resize(COLORMAP_WIDTH, COLORMAP_WIDTH * image.get_height() / image.get_width())
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## Les blocs dont la résolution doit changer, du plus proche au plus loin.
func _chunks_to_rebuild(focus: Vector3) -> Array[Vector2i]:
	var count := Game.world.get_chunk_count()
	var stale: Array[Vector2i] = []
	for y in count.y:
		for x in count.x:
			var chunk := Vector2i(x, y)
			if _steps.get(chunk, 0) != _step_for(chunk, focus):
				stale.append(chunk)
	stale.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return _distance(a, focus) < _distance(b, focus))
	return stale


func _rebuild(chunk: Vector2i, focus: Vector3) -> void:
	var step := _step_for(chunk, focus)
	if _steps.get(chunk, 0) == step:
		return
	var view: MeshInstance3D = _chunks.get(chunk)
	if view == null:
		view = MeshInstance3D.new()
		view.material_override = _material
		add_child(view)
		_chunks[chunk] = view
	view.mesh = Game.world.build_chunk_mesh(chunk.x, chunk.y, step)
	_steps[chunk] = step


func _step_for(chunk: Vector2i, focus: Vector3) -> int:
	var distance := _distance(chunk, focus)
	for level: Array in LEVELS:
		if distance < level[0]:
			return level[1]
	return LEVELS[-1][1]


## Distance horizontale de la caméra au bord le plus proche du bloc.
func _distance(chunk: Vector2i, focus: Vector3) -> float:
	var size := Game.world.get_chunk_meters()
	var area := Rect2(Vector2(chunk) * size, Vector2(size, size))
	var point := Vector2(focus.x, focus.z)
	return point.distance_to(point.clamp(area.position, area.end))
