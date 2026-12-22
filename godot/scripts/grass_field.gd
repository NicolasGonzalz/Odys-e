extends Node3D
## Herbe dense autour de la caméra, générée sur place par carrés de CELL mètres (même tirage à
## chaque passage : le hasard dépend du carré). Chaque touffe prend la couleur du sol sous elle ;
## rien sur les chemins, la terre nue ni dans l'eau. Seulement de l'affichage.

const CELL := 16.0
const RADIUS := 60.0
const PER_SQUARE_METER := 3.2
const BUILDS_PER_FRAME := 2
const BLADES := 7
const MATERIAL := preload("res://shaders/grass.gdshader")

var _cells := {} # Vector2i -> MultiMeshInstance3D
var _ground: Image
var _pixels_per_meter := 1.0
var _mesh: ArrayMesh
var _material := ShaderMaterial.new()


func _ready() -> void:
	_material.shader = MATERIAL
	_mesh = _tuft_mesh()


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not Game.world.is_loaded() or Game.colormap == null:
		return
	if _ground == null:
		_ground = Game.colormap.get_image()
		_ground.clear_mipmaps()
		_pixels_per_meter = _ground.get_width() / Game.world.get_size().x
	var center := Vector2i(floori(camera.global_position.x / CELL), floori(camera.global_position.z / CELL))
	_drop_far_cells(center)
	var built := 0
	for cell in _wanted_cells(center):
		if not _cells.has(cell):
			_cells[cell] = _build_cell(cell)
			add_child(_cells[cell])
			built += 1
			if built >= BUILDS_PER_FRAME:
				return


## Les carrés dans le rayon, du plus proche au plus loin.
func _wanted_cells(center: Vector2i) -> Array[Vector2i]:
	var reach := ceili(RADIUS / CELL)
	var cells: Array[Vector2i] = []
	for dy in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			if Vector2(dx, dy).length() * CELL <= RADIUS + CELL:
				cells.append(center + Vector2i(dx, dy))
	cells.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return (a - center).length_squared() < (b - center).length_squared())
	return cells


func _drop_far_cells(center: Vector2i) -> void:
	var limit := ceili(RADIUS / CELL) + 2
	for cell: Vector2i in _cells.keys():
		if absi(cell.x - center.x) > limit or absi(cell.y - center.y) > limit:
			_cells[cell].queue_free()
			_cells.erase(cell)


func _build_cell(cell: Vector2i) -> MultiMeshInstance3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell)
	var tufts: Array[Transform3D] = []
	var colors: Array[Color] = []
	for i in int(CELL * CELL * PER_SQUARE_METER):
		var x := (cell.x + rng.randf()) * CELL
		var z := (cell.y + rng.randf()) * CELL
		var ground := _ground_color(x, z)
		if ground.a == 0.0 or Game.world.is_under_decor(Vector3(x, 0.0, z)):
			continue # pas de chemin, ni sous une voiture, dans une maison, sur une dalle
		var height := Game.world.ground_below_without_decor(Vector3(x, 400.0, z))
		if height < 0.3:
			continue
		var size := rng.randf_range(0.7, 1.3)
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(size, size * rng.randf_range(0.8, 1.3), size))
		tufts.append(Transform3D(basis, Vector3(x, height - 0.03, z)))
		colors.append(ground.lerp(Color(0.55, 0.75, 0.3), rng.randf() * 0.2))
	return _cell_view(tufts, colors)


## Couleur du sol, alpha 0 là où l'herbe ne pousse pas (chemins, terre nue, sable, roche).
func _ground_color(x: float, z: float) -> Color:
	var pixel := Vector2i(clampi(int(x * _pixels_per_meter), 0, _ground.get_width() - 1),
		clampi(int(z * _pixels_per_meter), 0, _ground.get_height() - 1))
	var color := _ground.get_pixelv(pixel)
	if color.r > color.g * 0.95 or color.g < color.b * 1.1:
		return Color(0, 0, 0, 0)
	return color


func _cell_view(tufts: Array[Transform3D], colors: Array[Color]) -> MultiMeshInstance3D:
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true # couleur du sol (INSTANCE_CUSTOM dans le shader)
	multimesh.mesh = _mesh
	multimesh.instance_count = tufts.size()
	for i in tufts.size():
		multimesh.set_instance_transform(i, tufts[i])
		multimesh.set_instance_custom_data(i, colors[i])
	var view := MultiMeshInstance3D.new()
	view.multimesh = multimesh
	view.material_override = _material
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return view


## Une touffe : BLADES lames triangulaires inclinées en éventail, UV.y = 0 au pied, 1 à la pointe.
func _tuft_mesh() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in BLADES:
		var angle := TAU * i / BLADES + 0.4
		var out := Vector3(cos(angle), 0, sin(angle))
		var side := Vector3(-out.z, 0, out.x) * 0.07
		var height := 0.34 + 0.1 * (i % 3)
		var top := out * 0.2 + Vector3.UP * height
		var base := out * 0.05
		for vertex: Array in [[base - side, 0.0], [base + side, 0.0], [top, 1.0]]:
			tool.set_uv(Vector2(0, vertex[1]))
			tool.add_vertex(vertex[0])
	return tool.commit()
