class_name StasisView
## Habillage du centre de stase autour de ses volumes de collision (qui ne changent pas) : vraies
## capsules (modèle Blender + vitre transparente), plafonniers, piliers et plinthes, tuyaux au
## plafond du couloir, gravats. La capsule du joueur est ouverte, sa vitre brisée au sol.
##
## Repère local (comme tools/worldgen/odyssee_world/blockout.py et CaveView) : x vers la sortie,
## z sur le côté, y vers le haut depuis le sol du lieu ; le sol intérieur est à `floor`.

const FLAT := preload("res://shaders/flat.gdshader")
const VISIBLE_M := 120.0
const CAPSULE := "ruines/capsule_stase"
const GLASS_RADIUS := 0.6
const GLASS_FROM := 0.28 # haut du socle de la capsule
const GLASS_TO := 2.15 # bas du capot
const OPEN_CAPSULE := 2 # celle du joueur (la plus proche du point d'apparition)
const DEAD_CAPSULE := 5 # éteinte depuis longtemps
const PANEL_COLOR := Color(0.85, 0.93, 1.0)
const PILLAR_COLOR := Color(0.40, 0.40, 0.39)
const SKIRT_COLOR := Color(0.22, 0.23, 0.24)
const PIPE_COLOR := Color(0.33, 0.37, 0.38)
const STRIPE_COLOR := Color(0.85, 0.62, 0.12)
const WALKWAY_COLOR := Color(0.46, 0.46, 0.45)
const RUBBLE_COLOR := Color(0.52, 0.51, 0.48)


## `stasis` : voir DecorFile (en-tête « stasis »). Rien si l'en-tête n'en a pas.
static func build(stasis: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "Stasis"
	if stasis.is_empty():
		return root
	root.transform = CaveView.frame(stasis)
	var rng := RandomNumberGenerator.new()
	rng.seed = 1903
	var index := 0
	for spot: Array in stasis.capsules:
		root.add_child(_capsule(Vector3(spot[0], stasis.floor, spot[1]), index, rng))
		index += 1
	_add_room(root, stasis)
	_add_corridor(root, stasis, rng)
	return root


# --- Capsules ---------------------------------------------------------------------------------

## Modèle tourné dos au mur, vitre, lueur bleue ; ouverte et vitre en éclats pour le joueur.
static func _capsule(at: Vector3, index: int, rng: RandomNumberGenerator) -> Node3D:
	var node := Node3D.new()
	node.position = at
	node.rotation.y = PI if at.z > 0.0 else 0.0
	var model := Models.instantiate(CAPSULE)
	if model:
		node.add_child(model)
	if index == OPEN_CAPSULE:
		_add_shards(node, rng)
	else:
		node.add_child(_glass(index == DEAD_CAPSULE))
	if index != DEAD_CAPSULE:
		node.add_child(_glow())
	return node


static func _glass(dead: bool) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = GLASS_RADIUS
	mesh.bottom_radius = GLASS_RADIUS
	mesh.height = GLASS_TO - GLASS_FROM
	mesh.radial_segments = 16
	mesh.rings = 1
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.albedo_color = Color(0.45, 0.50, 0.50, 0.45) if dead else Color(0.55, 0.85, 1.0, 0.16)
	material.roughness = 0.6 if dead else 0.05
	material.metallic_specular = 0.9
	if not dead:
		material.emission_enabled = true
		material.emission = Color(0.25, 0.55, 0.75)
		material.emission_energy_multiplier = 0.25
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.material_override = material
	view.position.y = (GLASS_FROM + GLASS_TO) / 2.0
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	view.visibility_range_end = VISIBLE_M
	return view


## Petite lumière bleue dans la capsule : elle éclaire le socle et le sol autour.
static func _glow() -> OmniLight3D:
	var light := OmniLight3D.new()
	light.position.y = 1.2
	light.light_color = Color(0.45, 0.8, 1.0)
	light.light_energy = 0.6
	light.omni_range = 2.6
	light.distance_fade_enabled = true
	light.distance_fade_begin = 40.0
	light.distance_fade_length = 10.0
	return light


## Éclats de vitre devant la capsule ouverte (vers le centre de la salle, -z une fois tournée).
static func _add_shards(node: Node3D, rng: RandomNumberGenerator) -> void:
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(0.6, 0.85, 1.0, 0.35)
	material.roughness = 0.05
	for i in 16:
		var size := Vector3(rng.randf_range(0.08, 0.3), 0.012, rng.randf_range(0.06, 0.22))
		var at := Vector3(rng.randf_range(-1.0, 1.0), 0.01, -rng.randf_range(0.7, 1.9))
		var shard := _box(size, at, material)
		shard.rotation = Vector3(rng.randf_range(-0.1, 0.1), rng.randf() * TAU, 0.0)
		node.add_child(shard)
	var rim := _box(Vector3(0.5, 0.25, 0.02), Vector3(-0.3, GLASS_FROM + 0.12, -GLASS_RADIUS), material)
	node.add_child(rim) # un reste de vitre accroché au socle


# --- Salle ------------------------------------------------------------------------------------

## Piliers et plinthes le long des murs, plafonniers, allée sombre au sol, bande de danger à la porte.
static func _add_room(root: Node3D, stasis: Dictionary) -> void:
	var floor_y: float = stasis.floor
	var room: Array = stasis.room
	var hx: float = room[0] / 2.0
	var hz: float = room[1] / 2.0
	var height: float = room[2]
	var pillar := _flat(PILLAR_COLOR, 0.35)
	for x in range(-6, 7, 3):
		for side: float in [-1.0, 1.0]:
			root.add_child(_box(Vector3(0.45, height, 0.3), Vector3(x, floor_y + height / 2.0,
				side * (hz - 0.15)), pillar))
	var skirt := _flat(SKIRT_COLOR, 0.2)
	for side: float in [-1.0, 1.0]:
		root.add_child(_box(Vector3(room[0], 0.35, 0.06), Vector3(0, floor_y + 0.175, side * (hz - 0.03)), skirt))
	root.add_child(_box(Vector3(0.06, 0.35, room[1]), Vector3(-hx + 0.03, floor_y + 0.175, 0), skirt))
	root.add_child(_box(Vector3(room[0] - 1.0, 0.01, 2.4), Vector3(0.5, floor_y + 0.005, 0), _flat(WALKWAY_COLOR, 0.12)))
	_add_panels(root, Vector3(0, floor_y + height, 0), [-4.5, 0.0, 4.5], [-2.0, 2.0], Vector3(1.6, 0.06, 0.5))
	var door_half: float = stasis.corridor[1] / 2.0
	var stripe := _flat(STRIPE_COLOR, 0.3, 0.0)
	for side: float in [-1.0, 1.0]:
		root.add_child(_box(Vector3(0.08, stasis.corridor[2], 0.12),
			Vector3(hx - 0.04, floor_y + stasis.corridor[2] / 2.0, side * (door_half - 0.06)), stripe))


## Plafonniers en grille ; l'un d'eux s'est décroché et pend, éteint.
static func _add_panels(root: Node3D, ceiling: Vector3, xs: Array, zs: Array, size: Vector3) -> void:
	var lit := _flat(PANEL_COLOR, 0.0, 2.2)
	ShelterPower.watch_panel(lit, 2.2)
	var dead := _flat(Color(0.30, 0.31, 0.32), 0.0)
	var count := 0
	for x: float in xs:
		for z: float in zs:
			var at := ceiling + Vector3(x, -size.y / 2.0, z)
			var broken := count == 3
			var panel := _box(size, at, dead if broken else lit)
			if broken:
				panel.position.y -= 0.45
				panel.rotation.z = 0.5
			root.add_child(panel)
			count += 1


# --- Couloir ----------------------------------------------------------------------------------

## Tuyaux le long du plafond, plafonniers (un sur trois éteint), bande peinte, gravats au pied des murs.
static func _add_corridor(root: Node3D, stasis: Dictionary, rng: RandomNumberGenerator) -> void:
	var floor_y: float = stasis.floor
	var corridor: Array = stasis.corridor
	var start: float = stasis.room[0] / 2.0 + 1.0
	var length: float = corridor[0]
	var half: float = corridor[1] / 2.0
	var top: float = floor_y + corridor[2]
	var mid := start + length / 2.0
	var pipe := _flat(PIPE_COLOR, 0.25)
	for i in 3:
		var radius := 0.09 - 0.02 * i
		var at := Vector3(mid, top - 0.18 - 0.05 * i, half - 0.2 - 0.24 * i)
		root.add_child(_pipe(radius, length + 2.0, at, pipe))
	for x in range(int(start + 2.0), int(start + length), 4):
		var lit := (x / 4) % 3 != 1
		var panel := _box(Vector3(1.2, 0.05, 0.35), Vector3(x, top - 0.025, -0.4),
			_corridor_light() if lit else _flat(Color(0.3, 0.31, 0.32)))
		root.add_child(panel)
	var stripe := _flat(STRIPE_COLOR, 0.4)
	for side: float in [-1.0, 1.0]:
		root.add_child(_box(Vector3(length, 0.1, 0.02), Vector3(mid, floor_y + 1.1, side * (half - 0.01)), stripe))
		root.add_child(_box(Vector3(length, 0.3, 0.05), Vector3(mid, floor_y + 0.15, side * (half - 0.025)),
			_flat(SKIRT_COLOR, 0.2)))
	_add_rubble(root, start, length, half, floor_y, rng)


static func _corridor_light() -> ShaderMaterial:
	var light := _flat(PANEL_COLOR, 0.0, 2.0)
	ShelterPower.watch_panel(light, 2.0)
	return light


static func _add_rubble(root: Node3D, start: float, length: float, half: float, floor_y: float,
		rng: RandomNumberGenerator) -> void:
	var rubble := _flat(RUBBLE_COLOR, 0.5)
	for i in 14:
		var side := -1.0 if rng.randf() < 0.5 else 1.0
		var size := Vector3.ONE * rng.randf_range(0.12, 0.4) * Vector3(1.0, 0.6, 0.9)
		var at := Vector3(start + rng.randf_range(1.0, length - 1.0), floor_y + size.y / 2.0,
			side * (half - rng.randf_range(0.2, 0.55)))
		var chunk := _box(size, at, rubble)
		chunk.rotation = Vector3(rng.randf_range(-0.3, 0.3), rng.randf() * TAU, rng.randf_range(-0.3, 0.3))
		root.add_child(chunk)


# --- Outils -----------------------------------------------------------------------------------

static func _box(size: Vector3, at: Vector3, material: Material) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.material_override = material
	view.position = at
	view.visibility_range_end = VISIBLE_M
	return view


## Tuyau couché le long de x.
static func _pipe(radius: float, length: float, at: Vector3, material: Material) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = length
	mesh.radial_segments = 8
	mesh.rings = 1
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.material_override = material
	view.position = at
	view.rotation.z = PI / 2.0
	view.visibility_range_end = VISIBLE_M
	return view


static func _flat(color: Color, speckle := 0.0, emission := 0.0) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = FLAT
	material.set_shader_parameter("albedo", color)
	material.set_shader_parameter("speckle", speckle)
	material.set_shader_parameter("emission", emission)
	return material
