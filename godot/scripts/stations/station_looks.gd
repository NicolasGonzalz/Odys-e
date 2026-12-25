class_name StationLooks
## L'apparence d'un poste posé (établi, forge, coffre…) : son modèle, plus le feu de ceux qui brûlent.

## Le devant des modèles regarde +Z ; un poste se pose tourné vers le joueur.
const FRONT_DEG := 180.0
## Clé -> [hauteur des flammes (m), largeur (m), portée de la lumière (m)].
const FIRES := {
	"campfire": [0.18, 0.22, 9.0],
	"forge": [0.95, 0.20, 5.0],
}


## `key` : clé d'objet (data/items.txt).
static func build(key: String) -> Node3D:
	var holder := Node3D.new()
	var model := body(key)
	holder.add_child(model)
	if FIRES.has(key):
		var fire := StationFire.new(FIRES[key][1], FIRES[key][2])
		fire.position.y = FIRES[key][0]
		model.add_child(fire)
	return holder


## Le modèle seul, tourné comme il faut (aussi pour l'aperçu).
static func body(key: String) -> Node3D:
	var turned := Node3D.new()
	turned.rotation_degrees.y = FRONT_DEG
	turned.add_child(model_of(key))
	return turned


## Le modèle 3D de n'importe quel objet, ou une boîte s'il n'en a pas.
static func model_of(key: String) -> Node3D:
	var path: String = _item(key).get("model", "")
	var model := Models.instantiate(path) if path != "" else null
	return model if model else Models.shape("box", Vector3.ONE * 0.5, Color8(150, 146, 138))


static func name_of(key: String) -> String:
	return _item(key).get("name", key)


static func _item(key: String) -> Dictionary:
	for item: Dictionary in Game.catalog.get_items():
		if item.key == key:
			return item
	return {}
