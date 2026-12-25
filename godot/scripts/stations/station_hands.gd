extends Node3D
## Ce que le joueur fait des postes : l'aperçu de celui qu'il tient, celui qu'il regarde, E pour s'en servir,
## clic droit tenu pour le reprendre. Le serveur décide ; ici, on montre et on demande.

const REACH_M := 2.5 # comme isWithinReach (HarvestReach.hpp)
const CONE_COS := 0.707
const POINT_BLANK_M := 0.4
const HOLD_SECONDS := 1.0
## Postes dont on se sert : clé -> ce que dit l'invite.
const USES := {
	"workbench": "Fabriquer", "forge": "Forger", "campfire": "Cuire", "chest": "Ouvrir", "metal_chest": "Ouvrir",
	"sleeping_bag": "Se reposer ici", "cartography_table": "Voir la carte",
}
const NIGHT_USES := {
	"workbench": "Fabriquer", "forge": "Forger", "campfire": "Cuire", "chest": "Ouvrir", "metal_chest": "Ouvrir",
	"sleeping_bag": "Dormir jusqu'au matin", "cartography_table": "Voir la carte",
}
const NOTICES := {
	OdysseeSession.STATION_NO_SPOT: "Pas de place ici",
	OdysseeSession.STATION_TOO_MANY: "Trop de postes dans ce monde",
	OdysseeSession.STATION_NOT_EMPTY: "Videz le coffre avant de le reprendre",
	OdysseeSession.STATION_BAG_FULL: "Votre sac est plein",
	OdysseeSession.STATION_REST_SET: "Vous réapparaîtrez ici",
	OdysseeSession.STATION_WAITING: "Vous dormez : il manque les autres",
}

var _ghost := StationGhost.new()
var _held_seconds := 0.0
var _spent := false # ce clic droit a déjà servi

@onready var _prompt: Control = get_node("../Hud/StationPrompt")
@onready var _keypad: Control = get_node("../Hud/Keypad")
@onready var _bracelet: Control = get_node("../Hud/Bracelet")


func _ready() -> void:
	add_child(_ghost)
	Game.session.station_changed.connect(_on_changed)


func _process(delta: float) -> void:
	if Game.menu_open:
		_ghost.visible = false
		Game.aimed_station = {}
		_prompt.hide_all()
		return
	var held := Game.held_key()
	if _ghost.follow(held):
		Game.aimed_station = {}
		_spent = true
		_prompt.show_placing(StationLooks.name_of(held))
		return
	Game.aimed_station = _aimed()
	_hold(delta)
	if Game.crafting and _held_seconds == 0.0:
		_prompt.hide_all() # la vue reste libre sur ses mains
	else:
		_prompt.show_station(Game.aimed_station, NIGHT_USES if Game.sky.is_night() else USES, _held_seconds / HOLD_SECONDS)
		if Game.aimed_station.is_empty() and not _show_mechanism() and not _show_carcass():
			_show_water(held)


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("use") or Game.menu_open:
		return
	var mechanism := _aimed_mechanism()
	if Game.aimed_station.is_empty() and not mechanism.is_empty():
		_use_mechanism(mechanism)
	elif Game.aimed_station.is_empty():
		Refreshment.take(get_node("../Player"))
	else:
		_use(Game.aimed_station)
	get_viewport().set_input_as_handled()


## Un morceau de clé, un disjoncteur, un levier : ce que E y ferait (Quest).
func _show_mechanism() -> bool:
	var mechanism := _aimed_mechanism()
	if not mechanism.is_empty():
		_prompt.show_use(Quest.title_of(mechanism), Quest.use_of(mechanism))
	return not mechanism.is_empty()


func _aimed_mechanism() -> Dictionary:
	return Quest.aimed(Game.motion.get_feet_position(), get_node("../Player").heading())


func _use_mechanism(mechanism: Dictionary) -> void:
	if mechanism.keypad:
		_keypad.open(mechanism)
	elif mechanism.missing.is_empty() and Quest.lacking(mechanism) == "":
		Game.session.request_use_mechanism(mechanism.rank)
	else:
		Sounds.play_ui("refus")


## Un animal mort à ses pieds.
func _show_carcass() -> bool:
	var name := Carcass.aimed_name(Game.motion.get_feet_position(), get_node("../Player").heading())
	if get_node("../Player").is_carving():
		_prompt.hide_all() # la vue reste libre sur ses mains
	elif name != "":
		_prompt.show_use(name, "Dépecer", "primary")
	return name != ""


## Au bord de l'eau : ce que ferait E.
func _show_water(held: String) -> void:
	var offer := Refreshment.offer(held)
	if offer != "":
		_prompt.show_use("Eau", offer)


func _use(station: Dictionary) -> void:
	match station.station:
		"workbench", "forge", "campfire":
			_bracelet.open_crafting(station.station)
		"cartography_table":
			_bracelet.open_tab(_bracelet.MAP_TAB)
		"chest", "metal_chest", "sleeping_bag":
			Game.session.request_use_station(station.id)


## Le temps passé à tenir le clic droit sur un poste (le serveur compte de son côté).
func _hold(delta: float) -> void:
	if not Input.is_action_pressed("secondary"):
		_spent = false
		_held_seconds = 0.0
	elif Game.aimed_station.is_empty() or Game.aimed_station.id == OdysseeConnection.SHELTER_TABLE or _spent:
		_held_seconds = 0.0
	else:
		_held_seconds = minf(_held_seconds + delta, HOLD_SECONDS)


## Le poste le plus proche devant le joueur.
func _aimed() -> Dictionary:
	var feet := Game.motion.get_feet_position()
	var heading: float = get_node("../Player").heading()
	var ahead := Vector2(-sin(heading), -cos(heading))
	var best := {}
	var nearest := REACH_M
	for entity: Dictionary in Game.connection.get_fixed_entities():
		if not entity.has("station") or absf(entity.position.y - feet.y) > REACH_M:
			continue
		var toward := Vector2(entity.position.x - feet.x, entity.position.z - feet.z)
		var distance := toward.length()
		var in_front := distance < POINT_BLANK_M or toward.normalized().dot(ahead) > CONE_COS
		if distance < nearest and in_front:
			nearest = distance
			best = entity
	return best


func _on_changed(item: String, outcome: int) -> void:
	_held_seconds = 0.0
	_spent = true
	match outcome:
		OdysseeSession.STATION_PLACED:
			pass # le bruit et la poussière viennent du poste (StationFx)
		OdysseeSession.STATION_PICKED_UP:
			Sounds.play_self("ramasse")
		OdysseeSession.STATION_REST_SET, OdysseeSession.STATION_WAITING, OdysseeSession.STATION_SLEPT:
			Sounds.play_ui("message")
		_:
			Sounds.play_ui("refus")
	if NOTICES.has(outcome):
		Game.notify(NOTICES[outcome])
