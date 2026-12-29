class_name AnimalBody
extends Node3D
## Un animal animé (art/blender/faune/) : son corps, l'allure qui va avec sa vitesse, son assise sur la
## pente, et les ailes d'un oiseau, pliées ou ouvertes. C'est le serveur qui décide de ce qu'il fait.

## net::AnimalHitKind : ce qui arrive à un animal frappé.
const KILLED := 2
const CARVED := 3
const GAITS: Array[String] = ["marche", "trot", "course"]
## Une allure s'étire ou se presse jusque-là ; au-delà, on passe à la suivante.
const STRETCH := 1.45
const SLOWEST_RATE := 0.55
const TILT_PER_SECOND := 6.0

var species := ""
var moves: SheetMoves
var _model: Node3D
var _wings := {} # « pliees » / « ouvertes » -> MeshInstance3D
var _half_length := 0.5
var _tall := 1.0


func _init(of_species: String) -> void:
	species = of_species


func _ready() -> void:
	_model = load("res://assets/faune/%s.glb" % species).instantiate()
	_model.rotation.y = PI / 2.0 # le modèle regarde vers +X
	add_child(_model)
	for view: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		if view.name.begins_with("ailes_"):
			_wings[String(view.name).trim_prefix("ailes_")] = view
		else:
			_half_length = view.get_aabb().size.x * 0.3
			_tall = view.get_aabb().end.y
	moves = SheetMoves.new("faune/" + species, _model.find_children("*", "AnimationPlayer", true, false)[0])
	play("repos")


func play(move: String) -> void:
	moves.rate = 1.0
	moves.play(move)
	_show_wings(moves.note(move, "wings", "pliees"))


## Avance à `speed` m/s : l'allure et sa cadence suivent, pour que les pieds ne glissent pas.
func travel(speed: float) -> void:
	var gait := _gait_for(speed)
	if moves.current != gait:
		play(gait)
	moves.rate = clampf(speed / moves.speed_of(gait), SLOWEST_RATE, STRETCH)


func flies() -> bool:
	return moves.has("vol")


## Là où portent les coups ; couché, au ras du sol.
func chest_height() -> float:
	return _tall * (0.15 if moves.current == "mort" else 0.6)


func _process(delta: float) -> void:
	moves.advance(delta)
	_lean_on_ground(delta)


func _gait_for(speed: float) -> String:
	for gait in GAITS:
		if moves.has(gait) and (speed <= moves.speed_of(gait) * STRETCH or gait == GAITS.back()):
			return gait
	return GAITS[0]


func _show_wings(open: String) -> void:
	for state: String in _wings:
		_wings[state].visible = state == open


## Penche le corps comme le terrain sous ses pattes avant et arrière.
func _lean_on_ground(delta: float) -> void:
	var wanted := 0.0
	if moves.note(moves.current, "wings", "pliees") == "pliees":
		var ahead := -global_basis.z * _half_length
		wanted = atan2(_ground_at(global_position + ahead) - _ground_at(global_position - ahead), 2.0 * _half_length)
	rotation.x = lerp_angle(rotation.x, wanted, 1.0 - exp(-TILT_PER_SECOND * delta))


func _ground_at(at: Vector3) -> float:
	return Game.world.ground_below(at + Vector3.UP * 1.5)
