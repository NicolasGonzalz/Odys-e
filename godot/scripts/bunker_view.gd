class_name BunkerView
## Reste de bunker creusé dans le relief, à la place d'une grotte sur deux (world_layout.json,
## "bunker": true) : mêmes volumes de collision, mais tunnel de béton, portail à bandes de danger
## encadré de rochers, tuyaux et lampes grillagées, porte blindée à code au fond du tunnel ; derrière,
## la salle de stockage et ses caisses.
##
## Même repère local que CaveView. Le béton reste toujours derrière les murs de collision.

const CONCRETE := Color(0.50, 0.49, 0.46)
const CONCRETE_FLOOR := Color(0.40, 0.39, 0.37)
const STEEL := Color(0.38, 0.40, 0.41)
const RUST := Color(0.45, 0.26, 0.15)
const STRIPE := Color(0.85, 0.62, 0.12)
const STRIPE_DARK := Color(0.12, 0.12, 0.12)
const KEYPAD_LED := Color(1.0, 0.15, 0.1)
const CAGE_LIGHT := Color(1.0, 0.85, 0.65)
const SKIN := 0.02 # écart entre le béton visible et les murs de collision


static func build(cave: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.name = cave.id
	node.transform = CaveView.frame(cave)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cave.id)
	node.add_child(_shell(cave))
	node.add_child(_portal(cave))
	CaveView.add_facade(node, cave, rng)
	node.add_child(VaultDoor.build(cave.id, _door(cave), _keypad(_keypad_place(cave))))
	_add_fittings(node, cave, rng)
	return node


# --- Béton ------------------------------------------------------------------------------------

## Murs, plafonds et sols du tunnel et de la salle, en dalles juste derrière les collisions.
static func _shell(cave: Dictionary) -> MeshInstance3D:
	var tunnel: Array = cave.tunnel
	var chamber: Array = cave.chamber
	var wall: float = cave.wall_m
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var door_back: float = -tunnel[0] - wall
	_add_room(tool, Vector2(1.3, door_back), tunnel[1] / 2.0, tunnel[2])
	var back: float = door_back - chamber[0]
	_add_room(tool, Vector2(door_back, back - 2.0 * SKIN), chamber[1] / 2.0, chamber[2])
	_slab(tool, Vector3(back - 0.3, 0.0, -chamber[1] / 2.0), Vector3(back - SKIN, chamber[2], chamber[1] / 2.0))
	for side: float in [-1.0, 1.0]: # mur d'entrée de la salle, de part et d'autre de la porte
		var from: float = tunnel[1] / 2.0
		_slab(tool, Vector3(door_back + SKIN, 0.0, side * from), Vector3(door_back + 0.3, chamber[2],
			side * chamber[1] / 2.0))
	_slab(tool, Vector3(door_back + SKIN, tunnel[2], -tunnel[1] / 2.0), Vector3(door_back + 0.3, chamber[2],
		tunnel[1] / 2.0))
	var material := CaveView.rock_material(CONCRETE)
	material.set_shader_parameter("variation", 0.08)
	material.set_shader_parameter("moss", 0.4)
	material.set_shader_parameter("darkest", 0.2)
	var view := MeshInstance3D.new()
	view.mesh = tool.commit()
	view.material_override = material
	view.visibility_range_end = CaveView.VISIBLE_M
	return view


## Un couloir droit de `along.x` à `along.y` : deux murs, un plafond, un sol.
static func _add_room(tool: SurfaceTool, along: Vector2, half: float, height: float) -> void:
	for side: float in [-1.0, 1.0]:
		_slab(tool, Vector3(along.y, 0.0, side * (half + SKIN)), Vector3(along.x, height, side * (half + 0.3)))
	_slab(tool, Vector3(along.y, height + SKIN, -half - 0.3), Vector3(along.x, height + 0.3, half + 0.3))
	_slab(tool, Vector3(along.y, 0.0, -half - 0.3), Vector3(along.x, 0.06, half + 0.3))


## Pavé entre deux coins (dans n'importe quel ordre), six faces.
static func _slab(tool: SurfaceTool, a: Vector3, b: Vector3) -> void:
	var lo := a.min(b)
	var hi := a.max(b)
	var c := [Vector3(lo.x, lo.y, lo.z), Vector3(hi.x, lo.y, lo.z), Vector3(hi.x, lo.y, hi.z),
		Vector3(lo.x, lo.y, hi.z), Vector3(lo.x, hi.y, lo.z), Vector3(hi.x, hi.y, lo.z),
		Vector3(hi.x, hi.y, hi.z), Vector3(lo.x, hi.y, hi.z)]
	for face: Array in [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]:
		for k: int in [0, 1, 2, 0, 2, 3]:
			tool.add_vertex(c[face[k]])


# --- Entrée -----------------------------------------------------------------------------------

## Portail de béton épais devant la roche, bandes jaunes et noires sur les piédroits.
static func _portal(cave: Dictionary) -> Node3D:
	var node := Node3D.new()
	var tunnel: Array = cave.tunnel
	var half: float = tunnel[1] / 2.0
	var height: float = tunnel[2]
	var concrete := CaveView.flat_material(CONCRETE, 0.25)
	for side: float in [-1.0, 1.0]:
		node.add_child(_box(Vector3(1.4, height + 0.2, 0.9), Vector3(0.7, (height + 0.2) / 2.0, side * (half + 0.45)), concrete))
		for k in 5:
			var stripe := STRIPE if k % 2 == 0 else STRIPE_DARK
			var band := _box(Vector3(0.05, 0.35, 0.92), Vector3(1.42, 0.3 + k * 0.35, side * (half + 0.45)),
				CaveView.flat_material(stripe, 0.2))
			band.rotation.x = 0.5 * side
			node.add_child(band)
	node.add_child(_box(Vector3(1.6, 1.1, tunnel[1] + 2.0), Vector3(0.7, height + 0.55, 0.0), concrete))
	node.add_child(_box(Vector3(0.06, 0.4, 1.4), Vector3(1.52, height + 0.5, 0.0),
		CaveView.flat_material(RUST, 0.4))) # plaque rouillée, le nom effacé
	return node


# --- Porte ------------------------------------------------------------------------------------

## Porte blindée, avec cadre, renforts et volant ; VaultDoor l'ouvre (son mur invisible : shared/src/quest/Barriers.cpp).
static func _door(cave: Dictionary) -> Node3D:
	var tunnel: Array = cave.tunnel
	var node := Node3D.new()
	node.position = Vector3(-tunnel[0] - cave.wall_m / 2.0, 0.0, 0.0)
	var half: float = tunnel[1] / 2.0
	var height: float = tunnel[2]
	var steel := CaveView.flat_material(STEEL, 0.08)
	var dark := CaveView.flat_material(STEEL * 0.6, 0.08)
	node.add_child(_box(Vector3(0.36, height, tunnel[1]), Vector3(0.0, height / 2.0, 0.0), steel))
	for k in 4: # renforts horizontaux
		node.add_child(_box(Vector3(0.1, 0.18, tunnel[1] - 0.3), Vector3(0.22, 0.5 + k * (height - 1.0) / 3.0, 0.0), dark))
	node.add_child(_box(Vector3(0.1, height - 0.4, 0.2), Vector3(0.22, height / 2.0, 0.0), dark))
	node.add_child(_wheel(Vector3(0.3, height * 0.45, 0.0)))
	for k in 6: # bandes de danger au bas de la porte
		var band := _box(Vector3(0.04, 0.25, tunnel[1] / 6.0 - 0.02), Vector3(0.19, 0.13,
			-half + (k + 0.5) * tunnel[1] / 6.0), CaveView.flat_material(STRIPE if k % 2 == 0 else STRIPE_DARK))
		node.add_child(band)
	return node


static func _wheel(at: Vector3) -> Node3D:
	var node := Node3D.new()
	node.position = at
	var metal := CaveView.flat_material(RUST, 0.3)
	var ring := TorusMesh.new()
	ring.inner_radius = 0.3
	ring.outer_radius = 0.36
	ring.rings = 12
	ring.ring_segments = 4
	var view := MeshInstance3D.new()
	view.mesh = ring
	view.material_override = metal
	view.rotation.z = PI / 2.0
	node.add_child(view)
	for k in 3:
		var spoke := _box(Vector3(0.05, 0.62, 0.05), Vector3.ZERO, metal)
		spoke.rotation.x = k * PI / 3.0
		node.add_child(spoke)
	return node


## Sur le mur du tunnel, à droite de la porte.
static func _keypad_place(cave: Dictionary) -> Vector3:
	return Vector3(-cave.tunnel[0] - cave.wall_m / 2.0 + 0.45, 1.35, cave.tunnel[1] / 2.0 - 0.12)


## Boîtier du pavé à code, ses touches et son voyant (« Led » et « Glow » : VaultDoor en change la couleur).
static func _keypad(at: Vector3) -> Node3D:
	var node := Node3D.new()
	node.position = at
	node.add_child(_box(Vector3(0.12, 0.34, 0.24), Vector3.ZERO, CaveView.flat_material(STRIPE_DARK, 0.2)))
	var key := CaveView.flat_material(Color(0.55, 0.56, 0.55))
	for row in 4:
		for column in 3:
			node.add_child(_box(Vector3(0.03, 0.045, 0.045), Vector3(0.07, 0.07 - row * 0.06, -0.06 + column * 0.06), key))
	var led := _box(Vector3(0.03, 0.03, 0.12), Vector3(0.07, 0.13, 0.0), CaveView.flat_material(KEYPAD_LED, 0.0, 4.0))
	led.name = "Led"
	node.add_child(led)
	var glow := CaveView.lamp(Vector3(0.3, 0.1, 0.0), 0.35, 2.5)
	glow.name = "Glow"
	glow.light_color = KEYPAD_LED
	node.add_child(glow)
	return node


# --- Équipement -------------------------------------------------------------------------------

## Tuyaux au plafond du tunnel, lampes grillagées (la plupart mortes), étagères dans la salle.
static func _add_fittings(node: Node3D, cave: Dictionary, rng: RandomNumberGenerator) -> void:
	var tunnel: Array = cave.tunnel
	var chamber: Array = cave.chamber
	var half: float = tunnel[1] / 2.0
	var pipe := CaveView.flat_material(Color(0.33, 0.37, 0.38), 0.3)
	for i in 2:
		node.add_child(_pipe(0.08 - 0.02 * i, tunnel[0] + 1.0, Vector3(-tunnel[0] / 2.0, tunnel[2] - 0.2,
			half - 0.25 - 0.22 * i), pipe))
	var x := -3.0
	while x > -tunnel[0] + 1.0:
		var lit := rng.randf() < 0.5
		node.add_child(_box(Vector3(0.3, 0.12, 0.2), Vector3(x, tunnel[2] - 0.08, -half + 0.4),
			CaveView.flat_material(CAGE_LIGHT if lit else STEEL, 0.0, 2.5 if lit else 0.0)))
		if lit:
			var light := CaveView.lamp(Vector3(x, tunnel[2] - 0.5, -half + 0.6), 0.5, 5.0)
			light.light_color = CAGE_LIGHT
			node.add_child(light)
		x -= 4.0
	var inside := CaveView.lamp(Vector3(-tunnel[0] - cave.wall_m - chamber[0] / 2.0, chamber[2] - 0.6, 0.0),
		0.9, max(chamber[0], chamber[1]))
	inside.light_color = Color(0.8, 0.9, 1.0)
	node.add_child(inside)
	_add_shelves(node, cave)


static func _add_shelves(node: Node3D, cave: Dictionary) -> void:
	var tunnel: Array = cave.tunnel
	var chamber: Array = cave.chamber
	var back: float = -tunnel[0] - cave.wall_m - chamber[0] + 0.4
	var metal := CaveView.flat_material(STEEL, 0.08)
	for side: float in [-1.0, 1.0]:
		var z: float = side * (chamber[1] / 2.0 - 2.5)
		for level in 4:
			node.add_child(_box(Vector3(0.6, 0.04, 2.0), Vector3(back, 0.2 + level * 0.6, z), metal))
		for end: float in [-1.0, 1.0]:
			node.add_child(_box(Vector3(0.05, 2.1, 0.05), Vector3(back, 1.05, z + end * 0.98), metal))


# --- Outils -----------------------------------------------------------------------------------

static func _box(size: Vector3, at: Vector3, material: Material) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var view := MeshInstance3D.new()
	view.mesh = mesh
	view.material_override = material
	view.position = at
	view.visibility_range_end = CaveView.VISIBLE_M
	return view


## Tuyau couché le long de x.
static func _pipe(radius: float, length: float, at: Vector3, material: Material) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = length
	mesh.radial_segments = 8
	mesh.rings = 1
	var view := _box(Vector3.ONE, at, material)
	view.mesh = mesh
	view.rotation.z = PI / 2.0
	return view
