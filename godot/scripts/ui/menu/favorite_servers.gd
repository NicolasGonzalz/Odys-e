class_name FavoriteServers
## Les serveurs retenus par le joueur : nom, adresse, code d'invitation (gardés sur ce PC seulement).

const KEY := "favoris"


static func list() -> Array:
	var kept: Variant = JSON.parse_string(PlayerSettings.get_value(KEY, "[]"))
	return kept if kept is Array else []


## Ajoute, ou remplace celui de la même adresse.
static func keep(name: String, address: String, invite: String) -> void:
	var servers := list().filter(func(server: Dictionary) -> bool: return server.address != address)
	servers.append({"name": name if name != "" else address, "address": address, "invite": invite})
	_write(servers)


static func forget(address: String) -> void:
	_write(list().filter(func(server: Dictionary) -> bool: return server.address != address))


static func _write(servers: Array) -> void:
	PlayerSettings.set_values({KEY: JSON.stringify(servers)})
