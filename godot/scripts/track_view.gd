class_name TrackView
## Les voies ferrées, construites d'un seul tenant : un remblai de ballast, des traverses et deux
## rails rouillés posés mètre par mètre sur le relief. Le tracé brut (quelques points, voir
## export_decor.py) est d'abord arrondi en grandes courbes, comme une vraie voie.
## Seulement de l'affichage : aucune collision.

const FLAT := preload("res://shaders/flat.gdshader")
const STEP_M := 1.0 # un profil de remblai par mètre
const ROUNDING_PASSES := 4
const CHUNK_SAMPLES := 160 # un morceau de mesh (et de traverses) tous les 160 m
const VISIBLE_M := 900.0
const SLEEPERS_VISIBLE_M := 350.0

const BED_SMOOTH := 8 # demi-fenêtre du lissage de la hauteur du remblai (en échantillons)
const BED_RISE := 0.25 # le ballast dépasse un peu du sol
const MIN_BED := 0.6 # au-dessus de l'eau : une digue
const TOP_HALF := 1.7
const FOOT_HALF := 3.0
const FOOT_BURIED := 0.3 # le pied du remblai rentre dans le sol : pas de jour en dessous

const SLEEPER_EVERY := 0.65
const SLEEPER_SIZE := Vector3(0.26, 0.12, 2.5) # x le long de la voie, z en travers
const SLEEPER_MISSING := 0.05
const RAIL_HALF_GAUGE := 0.72
const RAIL_WIDTH := 0.08
const RAIL_HEIGHT := 0.13

const BALLAST_COLOR := Color(0.47, 0.43, 0.38)
const BALLAST_SPECKLE := 0.22
const RAIL_COLOR := Color(0.40, 0.24, 0.15)
const SLEEPER_COLOR := Color(0.28, 0.21, 0.16)


## `tracks` : [{points: [[x, y]…], width_m}…] en mètres, repère de la carte (voir DecorFile).
static func build(tracks: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "Tracks"
	for track: Dictionary in tracks:
		var line := _resample(_rounded(track.points))
		var bed := _bed_heights(line)
		for start in range(0, line.size() - 1, CHUNK_SAMPLES):
			var end := mini(start + CHUNK_SAMPLES + 1, line.size())
			root.add_child(_chunk(line.slice(start, end), bed.slice(start, end)))
	return root


## Arrondit les angles du tracé (Chaikin), en gardant ses deux extrémités.
static func _rounded(points: Array) -> PackedVector2Array:
	var line := PackedVector2Array()
	for point: Array in points:
		line.append(Vector2(point[0], point[1]))
	for _pass in ROUNDING_PASSES:
		var smoother := PackedVector2Array([line[0]])
		for i in line.size() - 1:
			smoother.append(line[i].lerp(line[i + 1], 0.25))
			smoother.append(line[i].lerp(line[i + 1], 0.75))
		smoother.append(line[line.size() - 1])
		line = smoother
	return line


## Un point tous les STEP_M mètres le long de la ligne.
static func _resample(line: PackedVector2Array) -> PackedVector2Array:
	var samples := PackedVector2Array([line[0]])
	var carried := STEP_M
	for i in line.size() - 1:
		var length := line[i].distance_to(line[i + 1])
		while carried <= length:
			samples.append(line[i].lerp(line[i + 1], carried / length))
			carried += STEP_M
		carried -= length
	return samples


## Hauteur du dessus du ballast : le sol lissé, jamais sous le sol, jamais dans l'eau.
static func _bed_heights(line: PackedVector2Array) -> PackedFloat32Array:
	var ground := PackedFloat32Array()
	for i in line.size():
		var side := _side(line, i) * TOP_HALF
		ground.append(maxf(_ground(line[i]), maxf(_ground(line[i] - side), _ground(line[i] + side))))
	var bed := PackedFloat32Array()
	for i in ground.size():
		bed.append(maxf(maxf(_average(ground, i), ground[i]) + BED_RISE, MIN_BED))
	return bed


static func _average(values: PackedFloat32Array, center: int) -> float:
	var first := maxi(center - BED_SMOOTH, 0)
	var last := mini(center + BED_SMOOTH, values.size() - 1)
	var total := 0.0
	for i in range(first, last + 1):
		total += values[i]
	return total / (last - first + 1)


static func _chunk(line: PackedVector2Array, bed: PackedFloat32Array) -> Node3D:
	var mesh := ArrayMesh.new()
	_add_surface(mesh, _ballast(line, bed), _material(BALLAST_COLOR, BALLAST_SPECKLE))
	_add_surface(mesh, _rails(line, bed), _material(RAIL_COLOR))
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.visibility_range_end = VISIBLE_M
	view.add_child(_sleepers(line, bed))
	return view


## Le remblai : un trapèze (pied, bord du dessus, bord du dessus, pied) tiré le long de la voie.
static func _ballast(line: PackedVector2Array, bed: PackedFloat32Array) -> SurfaceTool:
	var shapes: Array[PackedVector3Array] = []
	for i in line.size():
		var center := Vector3(line[i].x, bed[i], line[i].y)
		var side := _side3(line, i)
		shapes.append(PackedVector3Array([_foot(center, -side), center - side * TOP_HALF,
			center + side * TOP_HALF, _foot(center, side)]))
	return _sweep(shapes)


## Pied du remblai d'un côté : sous le dessus, et toujours un peu enterré.
static func _foot(center: Vector3, side: Vector3) -> Vector3:
	var foot := center + side * FOOT_HALF
	foot.y = minf(center.y - 0.5, _ground(Vector2(foot.x, foot.z)) - FOOT_BURIED)
	return foot


## Les deux rails : un profil plein (bas, haut, haut, bas) posé sur les traverses.
static func _rails(line: PackedVector2Array, bed: PackedFloat32Array) -> SurfaceTool:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for gauge: float in [-RAIL_HALF_GAUGE, RAIL_HALF_GAUGE]:
		var shapes: Array[PackedVector3Array] = []
		for i in line.size():
			var side := _side3(line, i)
			var base := Vector3(line[i].x, bed[i] + SLEEPER_SIZE.y - 0.04, line[i].y) + side * gauge
			var half := side * RAIL_WIDTH / 2.0
			var top := Vector3.UP * RAIL_HEIGHT
			shapes.append(PackedVector3Array([base - half, base - half + top, base + half + top, base + half]))
		_sweep(shapes, tool)
	return tool


## Relie chaque profil au suivant par des quadrilatères.
static func _sweep(shapes: Array[PackedVector3Array], tool: SurfaceTool = null) -> SurfaceTool:
	if tool == null:
		tool = SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(1, shapes.size()):
		var a := shapes[i - 1]
		var b := shapes[i]
		for k in a.size() - 1:
			for vertex in [a[k], b[k + 1], a[k + 1], a[k], b[k], b[k + 1]]:
				tool.add_vertex(vertex)
	return tool


## Les traverses : un MultiMesh, quelques-unes de travers, d'autres disparues.
static func _sleepers(line: PackedVector2Array, bed: PackedFloat32Array) -> MultiMeshInstance3D:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(line[0])
	var transforms: Array[Transform3D] = []
	var distance := 0.0
	while distance < (line.size() - 1) * STEP_M:
		if rng.randf() > SLEEPER_MISSING:
			transforms.append(_sleeper_at(line, bed, distance / STEP_M, rng.randf_range(-0.07, 0.07)))
		distance += SLEEPER_EVERY
	return _multimesh(transforms)


static func _sleeper_at(line: PackedVector2Array, bed: PackedFloat32Array, at: float, skew: float) -> Transform3D:
	var i := int(at)
	var weight := at - i
	var point := line[i].lerp(line[i + 1], weight)
	var height := lerpf(bed[i], bed[i + 1], weight) + SLEEPER_SIZE.y / 2.0 - 0.04
	var side := _side3(line, i).rotated(Vector3.UP, skew)
	var along := Vector3.UP.cross(side)
	return Transform3D(Basis(along, Vector3.UP, side), Vector3(point.x, height, point.y))


static func _multimesh(transforms: Array[Transform3D]) -> MultiMeshInstance3D:
	var box := BoxMesh.new()
	box.size = SLEEPER_SIZE
	box.material = _material(SLEEPER_COLOR)
	var multimesh := MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = box
	multimesh.instance_count = transforms.size()
	for i in transforms.size():
		multimesh.set_instance_transform(i, transforms[i])
	var view := MultiMeshInstance3D.new()
	view.multimesh = multimesh
	view.visibility_range_end = SLEEPERS_VISIBLE_M
	return view


static func _add_surface(mesh: ArrayMesh, tool: SurfaceTool, material: Material) -> void:
	tool.commit(mesh)
	mesh.surface_set_material(mesh.get_surface_count() - 1, material)


static func _material(color: Color, speckle := 0.0) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = FLAT
	material.set_shader_parameter("albedo", color)
	material.set_shader_parameter("speckle", speckle)
	return material


## Perpendiculaire à la voie au point i, dans le repère de la carte (x, y).
static func _side(line: PackedVector2Array, i: int) -> Vector2:
	var tangent := line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]
	return Vector2(-tangent.y, tangent.x).normalized()


## La même, dans le repère Godot (x, hauteur, z = y de la carte).
static func _side3(line: PackedVector2Array, i: int) -> Vector3:
	var side := _side(line, i)
	return Vector3(side.x, 0.0, side.y)


static func _ground(point: Vector2) -> float:
	return Game.world.ground_below(Vector3(point.x, 400.0, point.y))
