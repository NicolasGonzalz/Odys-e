class_name RideView
extends Node3D
## Les deux wagons du grand bunker et leur trajet, vécu de l'intérieur : les portes se ferment, un tunnel arrive par l'avant et
## défile derrière les vitres, puis s'en va par l'arrière à l'arrivée. Le wagon lui-même ne bouge pas : en plein tunnel, le
## serveur dépose les passagers dans l'autre, au même endroit de la cabine (WagonRide.cpp), et le regard tourne avec lui.
##
## Repère d'un wagon : x vers le quai, z le long de la rame, y = 0 au plancher.

const WAGONS := ["wagon_quai", "wagon_coeur"]
const DOOR := "objets/wagon_porte"
const DOOR_X := 1.79
const LEAF := 0.76 # milieu d'un battant fermé
const SLIDE := 1.48

## Le trajet (secondes) : portes, accélération, vitesse, freinage, portes. quest::kRideTicks tombe au milieu.
const START := 1.3
const FULL := 4.3
const BRAKE := 6.8
const STOP := 9.8
const END := 10.9
const TOP_SPEED := 14.0

const TUNNEL_HALF := Vector2(1.93, 4.0) # demi-largeur, hauteur
const TUNNEL_LOW := -1.05
const GAP := 9.0 # du milieu du wagon à l'entrée du tunnel, au départ comme à l'arrivée
const LAMP_EVERY := 3.6
const ROCK := Color(0.085, 0.09, 0.11)
const RIB := Color(0.34, 0.20, 0.13)
const LAMP := Color(1.0, 0.80, 0.50)
const GLASS := Color(0.55, 0.70, 0.80, 0.13)
const JOLT_EVERY := 0.55

var _cabins: Array[Dictionary] = [] # {frame: Node3D, leaves: [Node3D, Node3D], tunnel: Node3D}
var _time := END
var _way := 1.0
var _aboard := 0
var _until_jolt := 0.0


static func build(story: Dictionary) -> RideView:
	var view := RideView.new()
	view.name = "Rides"
	for name: String in WAGONS:
		if story.get("spots", {}).has(name):
			view._add_cabin(story.spots[name])
	return view


func _ready() -> void:
	Game.session.ride_started.connect(_on_ride)


# --- Les wagons ----------------------------------------------------------------------------------------

func _add_cabin(spot: Array) -> void:
	var frame := Node3D.new()
	frame.position = Vector3(spot[0], spot[2], spot[1])
	frame.rotation.y = -deg_to_rad(spot[3])
	add_child(frame)
	var leaves := []
	for side: float in [-1.0, 1.0]:
		var leaf := Models.instantiate(DOOR)
		leaf = leaf if leaf else Models.shape("box", Vector3(0.06, 2.9, 1.5), Color(0.4, 0.43, 0.48))
		leaf.position = Vector3(DOOR_X, 0.02, side * (LEAF + SLIDE))
		leaf.rotation.y = PI if side > 0.0 else 0.0 # la poignée du côté où les deux battants se joignent
		frame.add_child(leaf)
		leaves.append(leaf)
	frame.add_child(_pane(Vector3(-1.64, 1.75, 0.0), 11.7))
	for side: float in [-1.0, 1.0]: # côté quai, la porte entre les deux
		frame.add_child(_pane(Vector3(1.64, 1.75, side * 3.9), 3.9))
	_cabins.append({"frame": frame, "leaves": leaves, "tunnel": null})


static func _pane(at: Vector3, long: float) -> Node3D:
	var pane := MeshInstance3D.new()
	pane.mesh = BoxMesh.new()
	pane.mesh.size = Vector3(0.01, 1.2, long)
	pane.position = at
	var glass := StandardMaterial3D.new()
	glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glass.albedo_color = GLASS
	glass.roughness = 0.08
	pane.material_override = glass
	pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return pane


# --- Le tunnel -----------------------------------------------------------------------------------------

## La distance parcourue depuis le départ.
static func traveled(time: float) -> float:
	var push := clampf(time - START, 0.0, FULL - START)
	var cruise := clampf(time - FULL, 0.0, BRAKE - FULL)
	var slow := clampf(time - BRAKE, 0.0, STOP - BRAKE)
	return TOP_SPEED * (push * push / (2.0 * (FULL - START)) + cruise + slow - slow * slow / (2.0 * (STOP - BRAKE)))


## Assez long pour couvrir tout le trajet : il commence GAP devant et finit GAP derrière.
static func _length() -> float:
	return traveled(STOP) - 2.0 * GAP


func _tunnel() -> Node3D:
	var tube := Node3D.new()
	var long := _length()
	var tall := TUNNEL_HALF.y - TUNNEL_LOW
	var middle := TUNNEL_LOW + tall / 2.0
	for side: float in [-1.0, 1.0]:
		tube.add_child(_slab(Vector3(0.05, tall, long), Vector3(side * TUNNEL_HALF.x, middle, 0.0), ROCK))
	tube.add_child(_slab(Vector3(2.0 * TUNNEL_HALF.x, 0.05, long), Vector3(0.0, TUNNEL_HALF.y, 0.0), ROCK))
	tube.add_child(_slab(Vector3(2.0 * TUNNEL_HALF.x, 0.05, long), Vector3(0.0, TUNNEL_LOW, 0.0), ROCK))
	for k in range(int(long / LAMP_EVERY)):
		var z := -long / 2.0 + LAMP_EVERY * (k + 0.5)
		for side: float in [-1.0, 1.0]:
			tube.add_child(_slab(Vector3(0.05, tall, 0.35), Vector3(side * (TUNNEL_HALF.x - 0.03), middle, z + LAMP_EVERY / 2.0), RIB))
			tube.add_child(_slab(Vector3(0.05, 0.14, 0.9), Vector3(side * (TUNNEL_HALF.x - 0.04), 2.05, z), LAMP, 2.5))
		if k % 3 == 0:
			tube.add_child(_glow(Vector3(1.0 if k % 2 else -1.0, 2.0, z)))
	return tube


static func _slab(size: Vector3, at: Vector3, color: Color, shine := 0.0) -> MeshInstance3D:
	var view := MeshInstance3D.new()
	view.mesh = BoxMesh.new()
	view.mesh.size = size
	view.position = at
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color
	paint.roughness = 0.95
	paint.emission_enabled = shine > 0.0
	paint.emission = color
	paint.emission_energy_multiplier = shine
	view.material_override = paint
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return view


## La lueur d'une lampe balaie la cabine au passage.
static func _glow(at: Vector3) -> OmniLight3D:
	var light := OmniLight3D.new()
	light.position = at
	light.light_color = LAMP
	light.light_energy = 1.3
	light.omni_range = 4.5
	return light


# --- Le trajet -----------------------------------------------------------------------------------------

func _on_ride(mechanism: int, _seconds: float) -> void:
	if _cabins.size() < 2:
		return
	var id: String = Game.session.get_mechanisms()[mechanism].id
	_way = 1.0 if id == WAGONS[0] else -1.0
	_aboard = _nearest()
	_time = 0.0
	_until_jolt = START
	Game.traveling = true
	Sounds.play_self("wagon_roule")
	for cabin in _cabins:
		cabin.tunnel = _tunnel()
		cabin.frame.add_child(cabin.tunnel)
	_place()


func _process(delta: float) -> void:
	if _time >= END:
		return
	_time += delta
	_change_wagon()
	_place()
	_jolt(delta)
	if _time >= END:
		_finish()


## Le serveur vient de nous déposer dans l'autre : même place, même regard dans la cabine.
func _change_wagon() -> void:
	var here := _nearest()
	if here != _aboard:
		var turned: float = _cabins[here].frame.rotation.y - _cabins[_aboard].frame.rotation.y
		get_node("/root/Main/Player").turn(turned)
		_aboard = here


func _nearest() -> int:
	var feet := Game.motion.get_feet_position()
	return 0 if feet.distance_squared_to(_cabins[0].frame.position) < feet.distance_squared_to(_cabins[1].frame.position) else 1


func _place() -> void:
	var closed := smoothstep(0.15, 1.1, _time) * (1.0 - smoothstep(STOP + 0.2, END, _time))
	var ahead := GAP + _length() / 2.0 - traveled(_time)
	for cabin in _cabins:
		cabin.leaves[0].position.z = -(LEAF + SLIDE * (1.0 - closed))
		cabin.leaves[1].position.z = LEAF + SLIDE * (1.0 - closed)
		cabin.tunnel.position.z = _way * ahead


## Les joints des rails, plus forts quand on démarre et qu'on freine.
func _jolt(delta: float) -> void:
	_until_jolt -= delta
	if _until_jolt > 0.0 or _time > STOP:
		return
	_until_jolt = JOLT_EVERY
	Game.shake.emit(Game.motion.get_feet_position(), 0.16 if _time > FULL and _time < BRAKE else 0.28)


func _finish() -> void:
	Game.traveling = false
	for cabin in _cabins:
		cabin.tunnel.queue_free()
		cabin.tunnel = null
