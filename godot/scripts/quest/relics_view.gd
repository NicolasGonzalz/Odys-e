class_name RelicsView
extends Node3D
## Les morceaux de la Grande Clé tombés des boss : ils tournent lentement au-dessus du sol, dans leur propre lueur.

const MODELS := {"city_shard": "objets/fragment_ville", "marsh_shard": "objets/fragment_marais", "snow_shard": "objets/fragment_plateau"}
const GLOWS := {"city_shard": Color(1.0, 0.66, 0.2), "marsh_shard": Color(0.35, 1.0, 0.45), "snow_shard": Color(0.45, 0.85, 1.0)}
const HEIGHT_M := 0.75
const SCALE := 2.0 # un peu plus grand que nature : on doit le voir à côté d'une carcasse de boss
const TURN := 0.9 # radian par seconde
const BOB_M := 0.06

var _shown := {} # étape -> Node3D
var _time := 0.0


func _ready() -> void:
	Game.session.relic_changed.connect(func(_id: String, _lying: bool) -> void: _refresh())
	_refresh()


func _process(delta: float) -> void:
	_time += delta
	for step: String in _shown:
		_shown[step].get_child(0).rotation.y = _time * TURN
		_shown[step].get_child(0).position.y = HEIGHT_M + sin(_time * 1.6) * BOB_M


func _refresh() -> void:
	var lying := {}
	for mechanism: Dictionary in Game.session.get_mechanisms():
		if mechanism.has("position"):
			lying[mechanism.grants] = mechanism.position
	for step: String in _shown.keys():
		if not lying.has(step):
			Burst.spawn(self, "metal", _shown[step].position + Vector3.UP * HEIGHT_M, Vector3.UP, 0.2, 1.0)
			_shown[step].queue_free()
			_shown.erase(step)
	for step: String in lying:
		if not _shown.has(step):
			_shown[step] = _build(step)
			_shown[step].position = lying[step]
			add_child(_shown[step])


func _build(step: String) -> Node3D:
	var relic := Node3D.new()
	var model := Models.instantiate(MODELS[step])
	if model == null:
		model = Models.shape("box", Vector3(0.3, 0.3, 0.05), GLOWS[step])
	model.scale *= SCALE
	relic.add_child(model)
	var light := OmniLight3D.new()
	light.light_color = GLOWS[step]
	light.light_energy = 1.6
	light.omni_range = 4.0
	light.position.y = HEIGHT_M + 0.3
	relic.add_child(light)
	return relic
