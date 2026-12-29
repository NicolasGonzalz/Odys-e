class_name MetroView
## Les stations de métro inondées : l'eau, la pénombre et les lampes. Les murs sont un modèle du décor
## (art/blender/modeles/ruines/metro.py), les collisions viennent du fichier monde.
##
## Repère local : x le long des voies, y vers le haut depuis le quai, z vers le sud (dimensions :
## art/blender/lowpoly/metro/__init__.py).

const WATER := preload("res://shaders/water.gdshader")
const WATER_Y := 0.45 # aux genoux sur le quai, à la poitrine entre les voies
const HALL := Vector3(37.0, 6.4, 14.4) # salle et couloirs, sous la rue
const STAIR_Z := 4.0
const GLOOM := Color(0.20, 0.30, 0.30)
const EMERGENCY := Color(1.0, 0.70, 0.38)
const DEEP_GREEN := Color(0.35, 0.85, 0.75)


## `metros` : voir DecorFile (en-tête « metros »).
static func build(metros: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "Metros"
	for metro: Dictionary in metros:
		root.add_child(_station(metro))
	return root


static func _station(metro: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.position = Vector3(metro.pos[0], metro.floor_m, metro.pos[1])
	node.add_child(_water())
	node.add_child(_gloom())
	_add_lamps(node)
	return node


## Eau presque immobile, un peu verte ; elle monte sur les deux premières marches des escaliers.
static func _water() -> MeshInstance3D:
	var plane := PlaneMesh.new()
	plane.size = Vector2(HALL.x + 1.0, 14.0)
	plane.subdivide_width = 24
	plane.subdivide_depth = 10
	var material := ShaderMaterial.new()
	material.shader = WATER
	material.set_shader_parameter("shallow", Color(0.22, 0.46, 0.42))
	material.set_shader_parameter("deep", Color(0.05, 0.17, 0.18))
	material.set_shader_parameter("wave_height", 0.015)
	var view := MeshInstance3D.new()
	view.mesh = plane
	view.material_override = material
	view.position.y = WATER_Y
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	view.visibility_range_end = 120.0
	return view


## La lumière du ciel n'entre pas sous terre : cette sonde la remplace par une pénombre verte.
static func _gloom() -> ReflectionProbe:
	var probe := ReflectionProbe.new()
	probe.size = HALL
	probe.position.y = HALL.y / 2.0 - 1.4
	probe.interior = true
	probe.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	probe.ambient_color = GLOOM
	probe.ambient_color_energy = 0.55
	probe.blend_distance = 1.5
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	return probe


## Des lampes de secours encore allumées au plafond, et une lueur verte dans la fosse.
static func _add_lamps(node: Node3D) -> void:
	for x: float in [-10.0, 3.0]:
		node.add_child(_lamp(Vector3(x, 3.1, 3.0), EMERGENCY, 1.5, 13.0))
	node.add_child(_lamp(Vector3(-2.0, 2.2, -1.5), EMERGENCY, 0.7, 6.0)) # dans la rame
	node.add_child(_lamp(Vector3(12.0, 0.9, -4.6), DEEP_GREEN, 1.0, 9.0))


static func _lamp(at: Vector3, color: Color, energy: float, reach: float) -> OmniLight3D:
	var light := CaveView.lamp(at, energy, reach)
	light.light_color = color
	return light
