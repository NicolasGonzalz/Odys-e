extends Node3D
## Essai : un animal qui répète tous ses mouvements, ou un seul (`-- --faune [espèce[:mouvement]]`). Quand il
## avance, il tourne en rond ; un oiseau s'élève au décollage et redescend pour se poser. Aucun serveur derrière.

const ALL: Array[String] = ["cerf", "biche", "sanglier", "loup", "loup_gaia", "chien", "lapin", "ecureuil", "corbeau", "aigle"]
const BEASTS: Array[String] = ["repos", "alerte", "broute", "marche", "trot", "course", "menace", "attaque", "hurle", "touche", "mort"]
const BIRDS: Array[String] = ["repos", "broute", "marche", "alerte", "envol", "vol", "plane", "atterrit", "repos", "mort"]
const LEAST_SECONDS := 3.5 # une boucle courte se répète jusque-là
const FLIGHT_M := 3.0
const WIDEST_TURN_M := 3.5 # rayon du cercle, pour qu'il reste sous les yeux

var only := ""
var _body: AnimalBody
var _home := Vector3.ZERO
var _heading := 0.0
var _rank := -1
var _left := 0.0
var _height := 0.0


## Les animaux demandés, côte à côte devant le joueur ; rien de demandé : tous.
static func line_up(wanted: String, from: Vector3, heading: float) -> Array[Node3D]:
	var parts := wanted.split(":")
	var names := ALL.duplicate()
	if parts[0] != "":
		names.assign([parts[0]])
	var line: Array[Node3D] = []
	for i in names.size():
		var demo: Node3D = new()
		var aside := (i - (names.size() - 1) / 2.0) * 2.4
		demo._body = AnimalBody.new(names[i])
		demo.only = parts[1] if parts.size() > 1 else ""
		demo._home = from + Vector3(aside, 0.0, -11.0 if names.size() > 1 else -4.0).rotated(Vector3.UP, heading)
		demo._heading = heading - PI / 2.0
		line.append(demo)
	return line


func _ready() -> void:
	add_child(_body)
	_body.add_child(AnimalVoice.new(_body))
	_go_home()


func _process(delta: float) -> void:
	_left -= delta
	if _left <= 0.0:
		_next()
	var speed := _body.moves.ground_speed()
	if speed > 0.0:
		_heading += maxf(0.6, speed / WIDEST_TURN_M) * delta
		position += Vector3.FORWARD.rotated(Vector3.UP, _heading) * speed * delta
	_rise(delta)
	rotation.y = _heading
	position.y = Game.world.ground_below(position + Vector3.UP * 4.0) + _height


func _next() -> void:
	var order := BIRDS if _body.flies() else BEASTS
	var move := only
	while move == "" or not _body.moves.has(move):
		_rank = (_rank + 1) % order.size()
		move = order[_rank]
	if _rank == 0:
		_go_home()
	_left = _body.moves.seconds(move)
	if _left < LEAST_SECONDS and _body.moves.speed_of(move) > 0.0:
		_left *= ceilf(LEAST_SECONDS / _left)
	elif move == "mort":
		_left += 3.0
	_body.play(move)


func _go_home() -> void:
	position = _home
	_height = 0.0


func _rise(delta: float) -> void:
	match _body.moves.current:
		"envol": _height = move_toward(_height, FLIGHT_M, delta * 2.6)
		"vol", "plane", "tombe": _height = move_toward(_height, FLIGHT_M, delta * 1.5)
		"atterrit": _height = move_toward(_height, 0.0, delta * FLIGHT_M / (_body.moves.seconds("atterrit") * 0.75))
		_: _height = 0.0
