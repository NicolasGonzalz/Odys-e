extends Node3D
## Les animaux tels que le serveur les fait vivre : leur corps suit la position reçue (interpolée) et joue le
## mouvement annoncé ; poils, poussière et sons des coups qu'ils reçoivent.

const DEATH := "mort"
const STILL := 0.05 # m/s
const SPEED_EASE := 8.0 # par seconde : la vitesse mesurée d'une image à l'autre tremble
const SLOWEST_RATE := 0.5
const FASTEST_RATE := 1.6

var _models: Array[String] = [] # par espèce
var _bodies := {} # id -> AnimalBody
var _speeds := {} # id -> m/s


func _ready() -> void:
	for creature: Dictionary in Game.catalog.get_creatures():
		_models.append(creature.model)
	Game.session.animal_hit.connect(_on_hit)


func _process(delta: float) -> void:
	var seen := {}
	for animal: Dictionary in Game.connection.get_animals():
		if animal.species < _models.size():
			seen[animal.id] = true
			_follow(animal, delta)
	for id: int in _bodies.keys():
		if not seen.has(id):
			_bodies[id].queue_free() # trop loin, endormi ou dépecé
			_bodies.erase(id)
			_speeds.erase(id)


func _follow(animal: Dictionary, delta: float) -> void:
	var body: AnimalBody = _bodies.get(animal.id)
	var fresh := body == null
	if fresh:
		body = _welcome(animal)
	_measure(animal.id, body.position, animal.position, delta)
	body.position = animal.position
	body.rotation.y = animal.heading
	if body.moves.current != animal.move:
		body.play(animal.move)
		if fresh and animal.move == DEATH:
			body.moves.skip_to_end()
	_match_feet(body, _speeds[animal.id])


func _welcome(animal: Dictionary) -> AnimalBody:
	var body := AnimalBody.new(_models[animal.species])
	add_child(body)
	body.add_child(AnimalVoice.new(body))
	body.position = animal.position
	_bodies[animal.id] = body
	_speeds[animal.id] = 0.0
	return body


func _measure(id: int, from: Vector3, to: Vector3, delta: float) -> void:
	var speed := Vector2(to.x - from.x, to.z - from.z).length() / maxf(delta, 0.001)
	_speeds[id] = lerpf(_speeds[id], speed, 1.0 - exp(-SPEED_EASE * delta))


## La cadence des pas suit la vitesse vue, pour que les pieds ne glissent pas.
func _match_feet(body: AnimalBody, speed: float) -> void:
	var drawn := body.moves.speed_of(body.moves.current)
	if drawn > STILL and speed > STILL:
		body.moves.rate = clampf(speed / drawn, SLOWEST_RATE, FASTEST_RATE)


func _on_hit(animal: int, _player: int, kind: int, _damage: int) -> void:
	var body: AnimalBody = _bodies.get(animal)
	if body == null:
		return
	var at := body.position + Vector3.UP * body.chest_height()
	Burst.spawn(self, "fur", at, Vector3.UP, 0.12, 2.0 if kind == AnimalBody.KILLED else 1.0)
	if kind == AnimalBody.CARVED:
		Sounds.play_at(self, "depece", at, 20.0)
	else:
		Sounds.play_at(self, "bete_touchee", at, 45.0)
