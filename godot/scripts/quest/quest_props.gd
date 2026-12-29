class_name QuestProps
extends Node3D
## Ce que la trame fait bouger (docs/ZONES.md) : le disque de la Grande Porte et sa clé, la porte de la salle de contrôle,
## les racines du tunnel, le levier. Affichage seulement : les murs invisibles sont ceux de shared/src/quest/Barriers.cpp.
##
## Les places viennent de decor.bin (en-tête « story », tools/worldgen/odyssee_world/story_spots.py).

const DISC := "ruines/grande_porte_disque"
const DISC_AXLE := 6.86 # hauteur de son axe dans le modèle
const DISC_DOWN := 16.0
const KEY_AT := Vector3(0.10, 1.22, 0.0) # comme art/blender/modeles/objets/socle_cle.py
const KEY_LEAN := 50.0 # le plateau, par rapport au sol
const KEY_RADIUS := 0.17
const KEY_GROW := 1.6
const DOOR_UP := 2.9
const ROOTS_BACK := 4.8
const LEVER_UP := deg_to_rad(25.0) # il attend penché d'un côté, on le bascule de l'autre
const LEVER_DOWN := deg_to_rad(-60.0)
const POWERS := {"bunker_casernes": "barracks_power", "bunker_generateurs": "generators_power", "bunker_stase": "stasis_power", "groupe": "shelter_power"}
const CONTROL_NEEDS := ["barracks_power", "generators_power", "stasis_power"]
const LAMP_AT := Vector3(0.9, 2.3, 0.0)
const RED := Color(1.0, 0.25, 0.14)
const GREEN := Color(0.4, 1.0, 0.5)
const REACH := 90.0

var _disc: Node3D
var _key: Node3D
var _door: Node3D
var _lever: Node3D
var _roots: Node3D
var _lamps := {} # étape -> OmniLight3D


static func build(story: Dictionary) -> QuestProps:
	var props := QuestProps.new()
	props.name = "QuestProps"
	if not story.is_empty():
		props._place(story)
	return props


func _ready() -> void:
	Game.session.quest_changed.connect(_on_changed)
	if _disc:
		_settle()


# --- Les pièces ---------------------------------------------------------------------------------------

func _place(story: Dictionary) -> void:
	var spots: Dictionary = story.spots
	_disc = _put("", spots.disque)
	_disc.position.y += DISC_AXLE * story.scale
	_disc.scale = Vector3.ONE * story.scale
	var plate := _model(DISC)
	plate.position.y = -DISC_AXLE
	_disc.add_child(plate)
	var socket := _put("", spots.socle)
	_key = _put_key()
	socket.add_child(_key)
	_door = _put("objets/porte_controle", spots.porte)
	_lever = _put("objets/levier_muraille", spots.levier)
	_roots = _put("objets/racines_tunnel", spots.racines)
	for name: String in POWERS:
		_lamps[POWERS[name]] = CaveView.lamp(LAMP_AT, 0.3, 3.5)
		_put("", spots[name]).add_child(_lamps[POWERS[name]])


## Son modèle est posé debout, sa face vers +x : on la couche sur le plateau, tournée autour de son centre.
static func _put_key() -> Node3D:
	var key := Node3D.new()
	var model := _model("objets/grande_cle")
	model.position.y -= KEY_RADIUS
	key.add_child(model)
	key.transform = Transform3D(Basis(Vector3.BACK, deg_to_rad(90.0 - KEY_LEAN)).scaled(Vector3.ONE * KEY_GROW), KEY_AT)
	return key


## `spot` : [est, sud, hauteur, cap].
func _put(model: String, spot: Array) -> Node3D:
	var node := Node3D.new() if model == "" else _model(model)
	node.position = Vector3(spot[0], spot[2], spot[1])
	node.rotation.y = -deg_to_rad(spot[3])
	add_child(node)
	return node


static func _model(path: String) -> Node3D:
	var model := Models.instantiate(path)
	return model if model else Node3D.new()


# --- L'état du moment, sans mouvement ------------------------------------------------------------------

func _settle() -> void:
	var open := Quest.has("gate_open")
	_disc.visible = not open
	_key.visible = open
	_door.visible = not CONTROL_NEEDS.all(Quest.has)
	_roots.visible = not Quest.has("wall_down")
	_lever.rotation.z = LEVER_DOWN if Quest.has("wall_down") else LEVER_UP
	for step: String in _lamps:
		_lamps[step].light_color = GREEN if Quest.has(step) else RED


# --- Ce qui bouge quand le groupe avance ---------------------------------------------------------------

func _on_changed(news: String, _player: int) -> void:
	if _disc == null:
		return
	match news:
		"gate_open": _open_gate()
		"wall_down": _pull_lever()
		"": _settle()
	if _lamps.has(news):
		_lamps[news].light_color = GREEN
		Sounds.play_at(self, "disjoncteur", _lamps[news].global_position, REACH)
	if news in CONTROL_NEEDS and CONTROL_NEEDS.all(Quest.has):
		_raise_door()


## La clé entre dans l'empreinte, le disque tourne d'un quart de tour, puis descend dans le sol.
func _open_gate() -> void:
	_key.show()
	Sounds.play_at(self, "porte_disque", _disc.global_position, 260.0)
	var tween := create_tween()
	tween.tween_property(_key, "position", KEY_AT, 0.5).from(KEY_AT + Vector3(0.35, 0.3, 0.0))
	tween.tween_interval(0.4)
	tween.tween_property(_disc, "rotation:x", PI / 2.0, 4.0).as_relative().set_trans(Tween.TRANS_QUAD)
	tween.tween_callback(_rumble.bind(_disc.global_position, 0.9))
	tween.tween_property(_disc, "position:y", -DISC_DOWN, 6.0).as_relative().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tween.tween_callback(_disc.hide)


func _raise_door() -> void:
	Sounds.play_at(self, "arene_grille", _door.global_position, REACH)
	var tween := create_tween()
	tween.tween_interval(1.2)
	tween.tween_property(_door, "position:y", DOOR_UP, 2.4).as_relative().set_trans(Tween.TRANS_SINE)
	tween.tween_callback(_door.hide)


func _pull_lever() -> void:
	Sounds.play_at(self, "levier", _lever.global_position, REACH)
	var tween := create_tween()
	tween.tween_property(_lever, "rotation:z", LEVER_DOWN, 0.7).set_trans(Tween.TRANS_BACK)
	tween.tween_callback(_rumble.bind(_lever.global_position, 1.0))
	tween.tween_property(_roots, "position:y", -ROOTS_BACK, 5.0).as_relative().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tween.tween_callback(_roots.hide)


func _rumble(at: Vector3, strength: float) -> void:
	Game.shake.emit(at, strength)
