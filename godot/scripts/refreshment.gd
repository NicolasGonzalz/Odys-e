class_name Refreshment
## Boire, manger, remplir la gourde (touche E) : ce que le joueur en voit et en entend. Le serveur décide et
## change l'inventaire (GameWorld::useHeldItem) ; ici, le geste et le bruit partent tout de suite.

const SICKENING := 5 # points de vie : au-delà, on prévient


## Ce que propose l'eau devant soi avec cet objet en main ; « » s'il n'y a pas d'eau.
static func offer(held: String) -> String:
	if not _at_water():
		return ""
	var item := StationLooks.item(held)
	if item.get("fillable", false):
		return "Remplir la gourde"
	if _is_food(item):
		return "Boire la gourde" if item.eat == 0 and item.drink > 0 else ""
	return "Boire dans ses mains"


## E est pressé : même ordre que le serveur (l'objet tenu, puis la gourde, puis les mains).
static func take(player: Node3D) -> void:
	var item := StationLooks.item(Game.held_key())
	if _is_food(item):
		_swallow(player, "mange" if item.eat > 0 or item.drink == 0 else "boit")
		if item.hurt >= SICKENING:
			Game.notify("Eau sale : à purifier sur un feu de camp" if item.eat == 0 else "Viande crue : à cuire sur un feu de camp")
	elif _at_water() and item.get("fillable", false):
		_splash(player)
		Sounds.play_self("remplit")
		Game.notify("Gourde remplie d'eau sale : faites-la bouillir")
	elif _at_water():
		_splash(player)
		_swallow(player, "boit")


static func _is_food(item: Dictionary) -> bool:
	return item.get("eat", 0) + item.get("drink", 0) + item.get("heal", 0) > 0


## L'eau d'un lac gelé est sous la glace : rien à y puiser.
static func _at_water() -> bool:
	return Game.motion.is_water_ahead() and not Places.on_ice(Game.motion.get_feet_position())


static func _swallow(player: Node3D, sound: String) -> void:
	Sounds.play_self(sound)
	player.bring_to_mouth()


static func _splash(player: Node3D) -> void:
	var at := player.position + Vector3(-sin(player.heading()), 0.0, -cos(player.heading())) * 1.1
	Burst.spawn(player.get_parent(), "drops", Vector3(at.x, 0.05, at.z), Vector3.UP, 0.12)
