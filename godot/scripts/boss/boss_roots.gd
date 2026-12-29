class_name BossRoots
## Des racines qui crèvent le sol : une file qui court devant la Mère, une couronne, une gerbe devant le fourgon. Elles
## jaillissent, restent un instant, puis rentrent sous terre.

const BARK := Color(0.16, 0.11, 0.07)
const STAY_SECONDS := 0.55
const STEP_M := 1.7

static var _shape: ArrayMesh


## Une file de `ahead` à `reach` mètres, au cap `toward`, en `seconds` : exactement celle qui blesse (HitShape::Runner).
static func run(world: Node, from: Vector3, toward: Vector3, ahead: float, reach: float, seconds: float) -> void:
	var count := int((reach - ahead) / STEP_M)
	for k in count:
		var at := from + toward * (ahead + STEP_M * k)
		_sprout(world, at, randf_range(1.1, 1.9), seconds * k / count, k % 3 == 0)


## `count` racines en rond, à `reach` mètres.
static func crown(world: Node, center: Vector3, reach: float, count: int, height: float) -> void:
	for k in count:
		var at := center + Vector3.FORWARD.rotated(Vector3.UP, TAU * k / count) * reach
		_sprout(world, at, height * randf_range(0.7, 1.2), randf_range(0.0, 0.1), k % 3 == 0)


static func _sprout(world: Node, at: Vector3, height: float, delay: float, dusty: bool) -> void:
	var root := MeshInstance3D.new()
	root.mesh = root_shape()
	world.add_child(root)
	var ground: float = Game.world.ground_below(at + Vector3.UP * 3.0)
	root.global_position = Vector3(at.x + randf_range(-0.4, 0.4), ground - 0.15, at.z + randf_range(-0.4, 0.4))
	root.rotation = Vector3(randf_range(-0.25, 0.25), randf() * TAU, randf_range(-0.25, 0.25))
	var width := randf_range(0.8, 1.3) * height * 0.55
	var full := Vector3(width, height, width)
	root.scale = Vector3(width, 0.01, width)
	root.visible = false
	var life := root.create_tween()
	life.tween_interval(maxf(delay, 0.001))
	life.tween_callback(root.show)
	if dusty:
		life.tween_callback(Burst.spawn.bind(world, "earth", root.global_position, Vector3.UP, 0.4))
	life.tween_property(root, "scale", full, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	life.tween_interval(STAY_SECONDS)
	life.tween_property(root, "scale", Vector3(width, 0.01, width), 0.5).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	life.tween_callback(root.queue_free)


## Une corne courbe à cinq pans, haute d'un mètre.
static func root_shape() -> ArrayMesh:
	if _shape:
		return _shape
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var rings := 6
	for ring in rings:
		for side in 5:
			var corners := [_skin(ring, side, rings), _skin(ring, side + 1, rings), _skin(ring + 1, side + 1, rings), _skin(ring + 1, side, rings)]
			for corner: int in [0, 2, 1, 0, 3, 2]:
				tool.add_vertex(corners[corner])
	tool.generate_normals()
	var paint := StandardMaterial3D.new()
	paint.albedo_color = BARK
	paint.roughness = 0.95
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	tool.set_material(paint)
	_shape = tool.commit()
	return _shape


static func _skin(ring: int, side: int, rings: int) -> Vector3:
	var up := float(ring) / rings
	var around := TAU * side / 5.0 + up * 0.8
	var bend := 0.45 * up * up
	return Vector3(cos(around), 0.0, sin(around)) * 0.26 * pow(1.0 - up, 0.8) + Vector3(bend, up, 0.0)
