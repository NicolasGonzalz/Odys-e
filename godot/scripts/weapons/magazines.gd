class_name Magazines
extends RefCounted
## Ce qui reste dans le chargeur des armes du joueur local, d'après ce que le serveur annonce (server/src/Magazines.hpp) :
## chaque tir en retire un, un rechargement fini le remplit. Les munitions restent dans le sac jusqu'au tir.

signal changed

var _spent := {} # clé d'arme -> tirs depuis le dernier rechargement
var _guns := {} # clé d'arme -> description (OdysseeCatalog.get_items)


func watch(session: OdysseeSession, connection: OdysseeConnection, catalog: OdysseeCatalog) -> void:
	for item: Dictionary in catalog.get_items():
		if item.magazine > 0:
			_guns[item.key] = item
	session.weapon_fired.connect(func(player: int, key: String) -> void:
		if player == connection.get_player_id():
			_set_spent(key, _spent.get(key, 0) + 1))
	session.weapon_reloading.connect(func(player: int, key: String, seconds: float) -> void:
		if player == connection.get_player_id() and seconds == 0.0:
			_set_spent(key, 0))


## Nouvelle partie : le serveur repart de chargeurs pleins.
func forget() -> void:
	_spent.clear()
	changed.emit()


func has(key: String) -> bool:
	return _guns.has(key)


## Tirs prêts à partir.
func loaded(key: String, inventory: Array) -> int:
	return mini(maxi(0, _guns[key].magazine - _spent.get(key, 0)), _carried(key, inventory))


## Munitions en plus de celles du chargeur.
func reserve(key: String, inventory: Array) -> int:
	return _carried(key, inventory) - loaded(key, inventory)


func _set_spent(key: String, count: int) -> void:
	_spent[key] = count
	changed.emit()


func _carried(key: String, inventory: Array) -> int:
	var total := 0
	for slot: Dictionary in inventory:
		if slot.get("count", 0) > 0 and slot.get("key", "") == _guns[key].ammo:
			total += slot.count
	return total
