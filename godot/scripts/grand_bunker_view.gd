class_name GrandBunkerView
## Le grand bunker de la montagne : la pénombre de chaque salle et ses lampes. Murs et meubles sont des modèles du décor ;
## salles et lampes viennent du plan (tools/worldgen/odyssee_world/grand_bunker.py), en-tête « bunkers » de decor.bin.
##
## Le plan a z vers le haut et y vers la gauche ; ici y monte et z part vers la droite.

const GLOOM := Color(0.40, 0.44, 0.54)
const GLOOM_GAIA := Color(0.36, 0.48, 0.47)
const GAIA_ROOMS := ["porte", "tunnel"]
const FADE_M := 70.0
## Couleur, force et portée de chaque sorte de lampe du plan.
const LAMPS := {
	"neon": [Color(0.80, 0.90, 1.0), 2.2, 13.0],
	"alerte": [Color(1.0, 0.30, 0.16), 2.0, 11.0],
	"glace": [Color(0.60, 0.82, 1.0), 1.8, 13.0],
	"stase": [Color(0.38, 0.78, 0.95), 1.9, 14.0],
	"ecran": [Color(0.35, 0.85, 0.75), 1.0, 6.0],
	"wagon": [Color(0.86, 0.92, 1.0), 1.1, 7.0],
	"spores": [Color(0.50, 0.92, 0.78), 1.0, 11.0],
	"gaia": [Color(0.35, 1.0, 0.62), 2.2, 12.0],
}
const SPOT_COLOR := Color(0.86, 0.92, 1.0)

## Les ailes sans courant : leurs néons sont éteints et la pénombre y est plus noire, seules les alertes brillent.
const WINGS := {"casernes": "barracks_power", "generateurs": "generators_power", "stase": "stasis_power"}
const DARK := 0.25

static var _halls: Array[Dictionary] = [] # {frame: Transform3D (monde -> salle), size: Vector3}


## `bunkers` : voir DecorFile (en-tête « bunkers »).
static func build(bunkers: Array) -> Node3D:
	var root := Node3D.new()
	root.name = "GrandBunker"
	_halls.clear()
	for bunker: Dictionary in bunkers:
		root.add_child(_bunker(bunker))
	return root


## Ces pieds sont-ils dans une salle du bunker ? (lumière, neige, sons)
static func holds(feet: Vector3) -> bool:
	for hall: Dictionary in _halls:
		var at: Vector3 = (hall.frame * (feet + Vector3.UP)).abs()
		if at.x < hall.size.x / 2.0 and at.y < hall.size.y / 2.0 and at.z < hall.size.z / 2.0:
			return true
	return false


static func _bunker(bunker: Dictionary) -> Node3D:
	var node := Node3D.new()
	node.position = Vector3(bunker.pos[0], bunker.floor_m, bunker.pos[1])
	node.rotation.y = -deg_to_rad(bunker.yaw_deg)
	for room: Dictionary in bunker.rooms:
		var probe := _gloom(room)
		node.add_child(probe)
		if WINGS.has(room.name):
			PoweredLight.watch_gloom(probe, WINGS[room.name], DARK)
		_halls.append({"frame": (node.transform * probe.transform).affine_inverse(), "size": probe.size})
	for lamp: Array in bunker.lamps:
		var light := _light(Vector3(lamp[0], lamp[2], -lamp[1]), lamp[3])
		node.add_child(light)
		var wing := _wing_of(bunker.rooms, lamp)
		if wing != "" and lamp[3] != "alerte":
			PoweredLight.watch(light, wing)
			if lamp[3] == "neon":
				node.add_child(PoweredLight.dead_tube(light.position + Vector3.UP * 0.1, wing))
	return node


## L'étape qui rend le courant à la salle de cette lampe, ou « ».
static func _wing_of(rooms: Array, lamp: Array) -> String:
	for room: Dictionary in rooms:
		if WINGS.has(room.name) and lamp[0] > room.x[0] and lamp[0] < room.x[1] and lamp[1] > room.y[0] and lamp[1] < room.y[1]:
			return WINGS[room.name]
	return ""


## Aucun ciel ne descend ici : cette sonde donne à la salle sa propre lumière d'ambiance.
static func _gloom(room: Dictionary) -> ReflectionProbe:
	var probe := ReflectionProbe.new()
	probe.size = Vector3(room.x[1] - room.x[0] + 3.0, room.high + 5.0, room.y[1] - room.y[0] + 3.0)
	probe.position = Vector3((room.x[0] + room.x[1]) / 2.0, room.z + room.high / 2.0, -(room.y[0] + room.y[1]) / 2.0)
	probe.interior = true
	probe.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	probe.ambient_color = GLOOM_GAIA if room.name in GAIA_ROOMS else GLOOM
	probe.ambient_color_energy = 0.75
	probe.blend_distance = 1.0
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	return probe


static func _light(at: Vector3, kind: String) -> Light3D:
	if kind == "projecteur":
		return _spot(at)
	var light := CaveView.lamp(at, LAMPS[kind][1], LAMPS[kind][2])
	light.light_color = LAMPS[kind][0]
	light.distance_fade_begin = FADE_M
	return light


## Un projecteur du grand hall : il tombe droit et laisse les bords dans l'ombre.
static func _spot(at: Vector3) -> SpotLight3D:
	var light := SpotLight3D.new()
	light.position = at
	light.rotation.x = -PI / 2.0
	light.spot_range = 24.0
	light.spot_angle = 52.0
	light.light_color = SPOT_COLOR
	light.light_energy = 16.0
	light.light_volumetric_fog_energy = 1.2
	light.shadow_enabled = true
	light.distance_fade_enabled = true
	light.distance_fade_begin = FADE_M
	light.distance_fade_length = 20.0
	return light
