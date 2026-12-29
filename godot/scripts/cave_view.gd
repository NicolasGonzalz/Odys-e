class_name CaveView
## Habillage des grottes autour de leurs volumes de collision (qui, eux, ne changent pas) :
## parois de roche irrégulières en voûte, sol de terre, arche de pierres taillées à l'entrée
## encadrée de gros rochers, champignons luminescents, lumière chaude dans la salle.
##
## Repère local d'une grotte (comme tools/worldgen/odyssee_world/blockout.py) : x vers le dehors
## (l'entrée est en x = 0, le tunnel va vers -x), z sur le côté, y vers le haut depuis le sol.
## Les parois visibles restent toujours derrière les murs de collision jusqu'à WALL_SAFE_M de
## haut : le joueur ne passe jamais « dans » la roche qu'il voit.

const ROCK := preload("res://shaders/cave_rock.gdshader")
const FLAT := preload("res://shaders/flat.gdshader")
const VISIBLE_M := 180.0
const RING_STEP_M := 1.0
const WALL_SAFE_M := 1.9 # jusque-là, la paroi visible est derrière le mur de collision
const ROCK_COLOR := Color(0.36, 0.33, 0.30)
const FLOOR_COLOR := Color(0.30, 0.25, 0.19)
const STONE_COLOR := Color(0.58, 0.55, 0.50)
const SHROOM_COLOR := Color(0.45, 0.95, 0.85)
const LAMP_COLOR := Color(1.0, 0.72, 0.42)
## La mine de glace (arène du Foreur, en-tête « ice »).
const ICE_ROCK := Color(0.40, 0.52, 0.66)
const ICE_FLOOR := Color(0.62, 0.74, 0.86)
const ICE_LAMP := Color(0.45, 0.78, 1.0)
const PROP_STEP_M := 4.0 # entre deux étais du tunnel


## `caves` : voir DecorFile (en-tête « caves »).
static func build(caves: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "Caves"
	for cave: Dictionary in caves:
		var node := BunkerView.build(cave) if cave.get("bunker", false) else _cave(cave)
		_add_steps(root, cave)
		root.add_child(node)
	return root


## Transformation du repère local d'une grotte vers le monde Godot.
static func frame(cave: Dictionary) -> Transform3D:
	var basis := Basis(Vector3.UP, -deg_to_rad(cave.yaw_deg))
	return Transform3D(basis, Vector3(cave.pos[0], cave.floor_m, cave.pos[1]))


static func _cave(cave: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.name = cave.id
	node.transform = frame(cave)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cave.id)
	node.add_child(_lining(cave, rng))
	node.add_child(_floor(cave))
	node.add_child(_arch(cave, rng))
	add_facade(node, cave, rng)
	if cave.get("ice", false):
		_add_mine(node, cave, rng)
	else:
		_add_life(node, cave, rng)
	return node


# --- Parois -----------------------------------------------------------------------------------

## Tunnel puis salle : des profils en voûte tous les mètres, reliés entre eux ; le fond est fermé.
static func _lining(cave: Dictionary, rng: RandomNumberGenerator) -> MeshInstance3D:
	var tunnel: Array = cave.tunnel
	var chamber: Array = cave.chamber
	var rings: Array[PackedVector3Array] = []
	var x := 0.8
	while x > -tunnel[0]:
		rings.append(_ring(x, tunnel[1] / 2.0, tunnel[2], rng, x > -1.0))
		x -= RING_STEP_M
	rings.append(_ring(-tunnel[0], tunnel[1] / 2.0, tunnel[2], rng, false))
	var back: float = -tunnel[0] - chamber[0] - 0.15
	x = -tunnel[0] - cave.wall_m
	while x > back:
		rings.append(_ring(x, _half_width(cave, x), chamber[2], rng, false))
		x -= RING_STEP_M
	rings.append(_ring(back, _half_width(cave, back), chamber[2], rng, false))
	var tool := _sweep(rings)
	_cap(tool, rings[rings.size() - 1], Vector3(back - 0.8, chamber[2] * 0.45, 0))
	return _view(tool, _cave_material(cave, ROCK_COLOR, ICE_ROCK))


## Demi-largeur de la salle en x : ses quatre coins sont coupés à 45° (« corner_m »).
static func _half_width(cave: Dictionary, x: float) -> float:
	var from_end := minf(-cave.tunnel[0] - x, x + cave.tunnel[0] + cave.chamber[0])
	return cave.chamber[1] / 2.0 - maxf(0.0, cave.get("corner_m", 0) - maxf(from_end, 0.0))


## Un profil de paroi en x : murs droits (juste derrière les murs de collision) jusqu'à
## WALL_SAFE_M, puis une voûte jusqu'au plafond. `flared` : l'entrée, un peu plus évasée.
static func _ring(x: float, half_width: float, height: float, rng: RandomNumberGenerator,
		flared: bool) -> PackedVector3Array:
	var out := 0.35 if flared else 0.0
	var points := PackedVector3Array()
	for y: float in [0.0, 0.95, WALL_SAFE_M]:
		points.append(Vector3(x, y, -(half_width + out + rng.randf_range(0.05, 0.3))))
	var top := height + rng.randf_range(-0.1, 0.25)
	for k in range(1, 6):
		var angle := PI * (1.0 - k / 6.0)
		var reach := half_width + out + rng.randf_range(-0.2, 0.25)
		points.append(Vector3(x + rng.randf_range(-0.15, 0.15),
			WALL_SAFE_M + (top - WALL_SAFE_M) * sin(angle), reach * cos(angle)))
	for y: float in [WALL_SAFE_M, 0.95, 0.0]:
		points.append(Vector3(x, y, half_width + out + rng.randf_range(0.05, 0.3)))
	return points


## Relie chaque profil au suivant par des quadrilatères.
static func _sweep(rings: Array[PackedVector3Array]) -> SurfaceTool:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(1, rings.size()):
		var a := rings[i - 1]
		var b := rings[i]
		for k in a.size() - 1:
			for vertex in [a[k], b[k + 1], a[k + 1], a[k], b[k], b[k + 1]]:
				tool.add_vertex(vertex)
	return tool


## Ferme le fond de la salle : un éventail du dernier profil vers un point en retrait.
static func _cap(tool: SurfaceTool, ring: PackedVector3Array, center: Vector3) -> void:
	for k in ring.size():
		for vertex in [ring[k], ring[(k + 1) % ring.size()], center]:
			tool.add_vertex(vertex)


## Sol de terre battue : tunnel et salle, juste au-dessus du sol de collision (+5 cm).
static func _floor(cave: Dictionary) -> MeshInstance3D:
	var tunnel: Array = cave.tunnel
	var chamber: Array = cave.chamber
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Devant l'arche, jusqu'au bout du trou percé dans le relief (cave_hole : +2 m, et 1 m de
	# triangles retirés autour).
	_quad(tool, Vector2(3.2, -tunnel[0] - cave.wall_m), tunnel[1] / 2.0 + 1.2)
	_quad(tool, Vector2(-tunnel[0] - 0.5, -tunnel[0] - chamber[0] - 1.0), chamber[1] / 2.0 + 0.7)
	return _view(tool, _cave_material(cave, FLOOR_COLOR, ICE_FLOOR))


## Les marches de pierre du seuil au relief (mêmes volumes que la collision, blockout.py entrance_steps).
static func _add_steps(root: Node3D, cave: Dictionary) -> void:
	var stone := flat_material(ICE_ROCK if cave.get("ice", false) else STONE_COLOR, 0.08)
	for step: Array in cave.get("steps", []):
		var box := BoxMesh.new()
		box.size = Vector3(step[1], 2.0, cave.tunnel[1] + 2.0)
		var view := MeshInstance3D.new()
		view.mesh = box
		view.material_override = stone
		view.transform = frame(cave) * Transform3D(Basis(), Vector3(step[0] + step[1] / 2.0, step[2] - 1.0, 0))
		root.add_child(view)


static func _quad(tool: SurfaceTool, along: Vector2, half_width: float) -> void:
	var y := 0.06
	var a := Vector3(along.x, y, -half_width)
	var b := Vector3(along.x, y, half_width)
	var c := Vector3(along.y, y, half_width)
	var d := Vector3(along.y, y, -half_width)
	for vertex in [a, c, b, a, d, c]:
		tool.add_vertex(vertex)


# --- Entrée -----------------------------------------------------------------------------------

## Arche de pierres taillées : deux piédroits de blocs empilés, puis des claveaux en demi-cercle
## et une clé de voûte plus grosse.
static func _arch(cave: Dictionary, rng: RandomNumberGenerator) -> Node3D:
	var node := Node3D.new()
	var tunnel: Array = cave.tunnel
	var radius: float = tunnel[1] / 2.0 + 0.55
	var spring := WALL_SAFE_M
	var stone := flat_material(STONE_COLOR, 0.08)
	for side: float in [-1.0, 1.0]:
		for row in 3:
			var size := Vector3(1.1, spring / 3.0 - 0.04, rng.randf_range(0.75, 0.95))
			node.add_child(_block(size, Vector3(0.9, (row + 0.5) * spring / 3.0, side * radius), 0.0, stone, rng))
	var count := 9
	for k in count:
		var angle := PI * (k + 0.5) / count
		var keystone := k == count / 2
		var size := Vector3(1.2 if keystone else 1.1, PI * radius / count - 0.05, 0.95 if keystone else 0.8)
		var at := Vector3(0.9, spring + radius * sin(angle), radius * cos(angle))
		node.add_child(_block(size, at, -angle, stone, rng))
	return node


## Un bloc de pierre légèrement de travers ; `roll` le tourne dans le plan de l'arche.
static func _block(size: Vector3, at: Vector3, roll: float, material: Material,
		rng: RandomNumberGenerator) -> MeshInstance3D:
	var box := BoxMesh.new()
	box.size = size
	var view := MeshInstance3D.new()
	view.mesh = box
	view.material_override = material
	view.position = at + Vector3(rng.randf_range(-0.05, 0.05), 0, 0)
	view.rotation = Vector3(roll + rng.randf_range(-0.04, 0.04), rng.randf_range(-0.05, 0.05), 0)
	view.visibility_range_end = VISIBLE_M
	return view


## Gros rochers moussus de part et d'autre et au-dessus de l'arche : ils cachent les blocs de
## collision de l'auvent et donnent sa silhouette naturelle à l'entrée.
static func add_facade(node: Node3D, cave: Dictionary, rng: RandomNumberGenerator) -> void:
	var tunnel: Array = cave.tunnel
	var half: float = tunnel[1] / 2.0 + cave.wall_m
	var spots := [Vector3(0.6, 0.6, -half - 1.4), Vector3(0.6, 0.6, half + 1.4),
		Vector3(-0.4, tunnel[2] + 2.8, 0.2)]
	for z: float in [-half - 0.4, -half * 0.35, half * 0.35, half + 0.4]: # au-dessus de l'arche
		spots.append(Vector3(0.3, tunnel[2] + 1.5 + rng.randf_range(0.0, 0.5), z))
	for at: Vector3 in spots:
		var rock := Models.instantiate("vegetation/rocher_mousse")
		if rock == null:
			continue
		rock.scale = Vector3.ONE * rng.randf_range(1.5, 2.0)
		rock.position = at
		rock.rotation.y = rng.randf() * TAU
		node.add_child(rock)


# --- Mine de glace ------------------------------------------------------------------------------

static func _cave_material(cave: Dictionary, plain: Color, ice: Color) -> ShaderMaterial:
	if not cave.get("ice", false):
		return rock_material(plain)
	var material := rock_material(ice)
	material.set_shader_parameter("darkest", 0.45) # la glace laisse passer un peu de jour
	material.set_shader_parameter("stains", 0.15)
	return material


## Étais dans le tunnel, piliers de glace, wagonnets renversés, lampes froides au fond et chaudes à l'entrée.
static func _add_mine(node: Node3D, cave: Dictionary, rng: RandomNumberGenerator) -> void:
	var length: float = cave.tunnel[0]
	var x := -2.5
	while x > -length:
		_put(node, "ruines/etai_mine", Vector3(x, 0.05, 0.0), 0.0)
		x -= PROP_STEP_M
	node.add_child(lamp(Vector3(-length * 0.35, 3.0, 0.0), 1.2, 9.0))
	node.add_child(lamp(Vector3(-length * 0.85, 3.0, 0.0), 1.2, 9.0))
	for pillar: Array in cave.pillars:
		_put(node, "ruines/pilier_glace", Vector3(pillar[0], -0.6, pillar[1]), rng.randf() * TAU)
		node.add_child(_cold_lamp(Vector3(pillar[0] + 1.6, 1.4, pillar[1] - signf(pillar[1]) * 2.0), 1.6, 11.0))
	var middle: float = -length - cave.chamber[0] / 2.0
	node.add_child(_cold_lamp(Vector3(middle, cave.chamber[2] - 2.0, 0.0), 2.2, 24.0))
	for spot: Array in [[4.0, -12.0, 0.6], [-9.0, 11.5, 2.4]]:
		_put(node, "ruines/wagonnet", Vector3(middle + spot[0], 0.05, spot[1]), spot[2])


static func _put(node: Node3D, model: String, at: Vector3, turn: float) -> void:
	var view := Models.instantiate(model)
	if view == null:
		return
	view.position = at
	view.rotation.y = turn
	node.add_child(view)


static func _cold_lamp(at: Vector3, energy: float, reach: float) -> OmniLight3D:
	var light := lamp(at, energy, reach)
	light.light_color = ICE_LAMP
	return light


# --- Vie --------------------------------------------------------------------------------------

## Champignons luminescents au pied des parois, et une lanterne chaude près de la caisse.
static func _add_life(node: Node3D, cave: Dictionary, rng: RandomNumberGenerator) -> void:
	var tunnel: Array = cave.tunnel
	var chamber: Array = cave.chamber
	for i in 14:
		var in_chamber := i >= 5
		var x: float = (-tunnel[0] - rng.randf_range(1.5, chamber[0] - 1.5)) if in_chamber \
			else -rng.randf_range(3.0, tunnel[0] - 1.0)
		var half: float = (chamber[1] if in_chamber else tunnel[1]) / 2.0
		var side := -1.0 if rng.randf() < 0.5 else 1.0
		node.add_child(_shrooms(Vector3(x, 0.06, side * (half - 0.25)), rng))
	var back: float = -tunnel[0] - chamber[0] + 2.5
	node.add_child(lamp(Vector3(back + 1.2, 1.4, 0.0), 1.3, max(chamber[0], chamber[1]) * 1.1))
	node.add_child(lamp(Vector3(-tunnel[0] * 0.5, tunnel[2] - 0.8, 0.0), 0.35, tunnel[0] * 0.7))


## Une touffe de 3 à 5 champignons à chapeau lumineux.
static func _shrooms(at: Vector3, rng: RandomNumberGenerator) -> Node3D:
	var group := Node3D.new()
	group.position = at
	var cap := flat_material(SHROOM_COLOR, 0.0, 2.5)
	var stem := flat_material(Color(0.80, 0.82, 0.74))
	for i in rng.randi_range(3, 5):
		var height := rng.randf_range(0.08, 0.22)
		var offset := Vector3(rng.randf_range(-0.2, 0.2), 0, rng.randf_range(-0.2, 0.2))
		group.add_child(_cylinder(0.018, 0.018, height, stem, offset + Vector3.UP * height / 2.0))
		group.add_child(_cylinder(0.0, rng.randf_range(0.05, 0.09), 0.05, cap, offset + Vector3.UP * height))
	return group


static func _cylinder(top: float, bottom: float, height: float, material: Material,
		at: Vector3) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	mesh.height = height
	mesh.radial_segments = 6
	mesh.rings = 1
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.material_override = material
	view.position = at
	view.visibility_range_end = 60.0
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return view


static func lamp(at: Vector3, energy: float, reach: float) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.position = at
	light.light_color = LAMP_COLOR
	light.light_energy = energy
	light.omni_range = reach
	light.omni_attenuation = 1.4
	light.distance_fade_enabled = true
	light.distance_fade_begin = 60.0
	light.distance_fade_length = 20.0
	return light


# --- Outils -----------------------------------------------------------------------------------

static func _view(tool: SurfaceTool, material: Material) -> MeshInstance3D:
	var view := MeshInstance3D.new()
	view.mesh = tool.commit()
	view.material_override = material
	view.visibility_range_end = VISIBLE_M
	return view


## Roche (ou terre) qui s'assombrit vers le fond : voir cave_rock.gdshader.
static func rock_material(color: Color) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = ROCK
	material.set_shader_parameter("albedo", color)
	return material


static func flat_material(color: Color, speckle := 0.0, emission := 0.0) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = FLAT
	material.set_shader_parameter("albedo", color)
	material.set_shader_parameter("speckle", speckle)
	material.set_shader_parameter("emission", emission)
	return material
