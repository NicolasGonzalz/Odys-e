class_name ItemGains
extends Node
## Ce qui vient d'entrer dans le sac, en comparant l'inventaire d'avant et d'après. Silencieux à l'arrivée dans la
## partie, coffre ouvert (on range), et pour ce qu'on vient de fabriquer (déjà annoncé).

signal gained(item: Dictionary, count: int)

const CRAFT_SECONDS := 0.6

var _before := {} # clé -> nombre
var _known := false
var _crafted := ""
var _crafted_left := 0.0


func _ready() -> void:
	Game.session.inventory_changed.connect(_compare)
	Game.session.craft_changed.connect(_on_craft)


func _process(delta: float) -> void:
	_crafted_left -= delta


func _compare() -> void:
	var now := {}
	var shown := {}
	for slot: Dictionary in Game.session.get_inventory():
		if slot.get("count", 0) > 0 and slot.has("key"):
			now[slot.key] = now.get(slot.key, 0) + slot.count
			shown[slot.key] = slot
	if _known and Game.session.get_chest().is_empty():
		for key: String in now:
			var more: int = now[key] - _before.get(key, 0)
			if more > 0 and not (key == _crafted and _crafted_left > 0.0):
				gained.emit(shown[key], more)
	_before = now
	_known = true


func _on_craft(recipe_key: String, outcome: int, _seconds: float) -> void:
	if outcome == OdysseeSession.CRAFT_DONE:
		_crafted = CraftStyle.recipe(recipe_key).output.get("key", "")
		_crafted_left = CRAFT_SECONDS
