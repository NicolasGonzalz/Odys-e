extends Node
## Les conseils du bracelet sur l'air et l'heure : gaz sans masque, filtre changé ou vide, froid, nuit qui tombe.
## Chacun une fois par danger, pas à chaque seconde.

const LISTEN_SECONDS := 0.5
const GAS_IN_AIR := 0.02
const COLD := 0.6
const WARM_AGAIN := 0.85
const FILTER_LOW := 0.15

var _warned := {}
var _filter := 1.0
var _was_night := false
var _started := false
var _until_listen := 0.0


func _process(delta: float) -> void:
	_until_listen -= delta
	if _until_listen > 0.0 or Game.connection.get_state() != OdysseeConnection.CONNECTED or Game.session.get_my_survivor() < 0:
		return
	_until_listen = LISTEN_SECONDS
	var vitals := Game.connection.get_vitals()
	_watch_gas(vitals)
	_watch_filter(vitals)
	_once("cold", vitals.warmth < COLD, vitals.warmth > WARM_AGAIN,
		"Vous avez froid : trouvez un feu, un toit ou un manteau", "manteau")
	_watch_night()
	_started = true


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("mask") and not Game.menu_open and _count(func(item: Dictionary) -> bool: return item.mask) == 0:
		Game.notify("Vous n'avez pas de masque à gaz")
		Sounds.play_ui("refus")


func _watch_gas(vitals: Dictionary) -> void:
	var breathing: bool = vitals.gas > GAS_IN_AIR
	var advice := "Air toxique : sortez-en vite"
	if vitals.masked:
		advice = "Filtre vide : l'air toxique passe"
	elif _count(func(item: Dictionary) -> bool: return item.mask) > 0:
		advice = "Air toxique : mettez votre masque (%s)" % KeyBindings.text("mask")
	_once("gas", breathing, not breathing and vitals.toxin < 0.2, advice, "masque_gaz")


func _watch_filter(vitals: Dictionary) -> void:
	if _started and vitals.masked and vitals.filter > _filter + 0.3:
		Game.notify("Cartouche changée : il en reste %d" % _count(func(item: Dictionary) -> bool: return item.filter > 0),
			"cartouche_filtrante")
	_filter = vitals.filter
	var spare := _count(func(item: Dictionary) -> bool: return item.filter > 0)
	_once("filter", vitals.masked and vitals.filter < FILTER_LOW and spare == 0, vitals.filter > 0.3,
		"Filtre presque vide, et plus de cartouche", "cartouche_filtrante")


func _watch_night() -> void:
	var night := Game.sky.is_night()
	if _started and night and not _was_night:
		Game.notify("La nuit tombe : il fera plus froid", "torche")
	_was_night = night


## Prévient quand le danger arrive ; à nouveau seulement s'il est passé entre-temps.
func _once(key: String, danger: bool, over: bool, text: String, icon: String) -> void:
	if danger and not _warned.get(key, false):
		_warned[key] = true
		Game.notify(text, icon)
	elif over:
		_warned[key] = false


func _count(wanted: Callable) -> int:
	var total := 0
	for slot: Dictionary in Game.session.get_inventory():
		if slot.get("count", 0) > 0 and wanted.call(slot):
			total += slot.count
	return total
