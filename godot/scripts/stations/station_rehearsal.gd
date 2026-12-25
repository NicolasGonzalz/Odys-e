extends Node
## Essais automatiques des postes (`--camp`, ou `--camp forge` pour un seul, posé devant) : pose un établi, une forge, un feu et un coffre
## autour du joueur, puis garde en main ce que `--hold` demande. `--open clé` se sert d'un poste.

const HOTBAR_SLOT := 4
const STEP_SECONDS := 0.45
## Poste -> cap (°) où le poser, depuis celui de départ.
const CAMP := {"workbench": 0.0, "forge": 180.0, "campfire": -90.0, "chest": 90.0}

var player: Node3D
var hold := ""
var open := ""
var craft := ""
var uses := 0 # combien de fois presser E sur l'objet tenu ou l'eau
var camp := "-" # « - » : rien à poser ; vide : tout le camp


func _ready() -> void:
	await get_tree().create_timer(2.0).timeout
	var start: float = player.heading()
	if camp != "-":
		for key: String in CAMP.keys() if camp == "" else [camp]:
			player.look(start + deg_to_rad(CAMP[key] if camp == "" else 0.0), deg_to_rad(-14.0))
			await _take(key)
			await _press(OdysseeMotion.BUTTON_SECONDARY)
		player.look(start, deg_to_rad(-14.0))
	if hold != "":
		await _take(hold)
	if open != "":
		await _use_nearby()
	for i in uses:
		Refreshment.take(player)
		await _press(OdysseeMotion.BUTTON_USE)
		await get_tree().create_timer(1.2).timeout
	if craft != "":
		Game.session.request_craft(craft)


func _take(key: String) -> void:
	var inventory := Game.session.get_inventory()
	for slot in inventory.size():
		if inventory[slot].get("key", "") == key and inventory[slot].count > 0:
			Game.session.request_move_item(slot, HOTBAR_SLOT)
	Game.held_slot = HOTBAR_SLOT
	await get_tree().create_timer(STEP_SECONDS).timeout


func _press(button: int) -> void:
	player.auto_buttons |= button
	await get_tree().create_timer(0.15).timeout
	player.auto_buttons &= ~button
	await get_tree().create_timer(STEP_SECONDS).timeout


func _use_nearby() -> void:
	for entity: Dictionary in Game.connection.get_fixed_entities():
		if entity.get("station", "") == open:
			get_node("../StationHands")._use(entity)
	await get_tree().create_timer(STEP_SECONDS).timeout
