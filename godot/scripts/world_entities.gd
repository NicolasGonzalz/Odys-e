extends Node3D
## Les entités fixes du monde, telles que le dernier snapshot les donne : ressources, sacs laissés
## à la mort, indices à lire, postes (table de cartographie). Rien à interpoler : elles ne
## bougent pas, on ne relit le snapshot que quand il change.

enum Kind { PLAYER = 1, RESOURCE = 2, BAG = 3, CLUE = 4, STATION = 5 }

const RESOURCE_TYPE_MASK := 0x7F
const RESOURCE_DEPLETED := 0x80
const CLUE_READ := 0x01

const MODELS := {
	Kind.BAG: "objets/sac_a_dos",
	Kind.CLUE: "objets/journal",
	Kind.STATION: "postes/table_cartographie",
}

var _views := {} # id d'entité -> Node3D
var _looks := {} # id d'entité -> [kind, flags] affichés
var _shown_version := -1
var _resource_types: Array[Dictionary] = []
var _striker_from := {} # id d'entité -> d'où est venu le dernier coup


func _ready() -> void:
	for type: Dictionary in Game.catalog.get_resource_types():
		_resource_types.append(type)
	Game.session.resource_struck.connect(_on_struck)


func _process(_delta: float) -> void:
	var version := Game.connection.get_snapshot_version()
	if version == _shown_version:
		return
	_shown_version = version
	var seen := {}
	for entity: Dictionary in Game.connection.get_fixed_entities():
		seen[entity.id] = true
		_show(entity)
	for id: int in _views.keys():
		if not seen.has(id):
			_remove(id)


func _show(entity: Dictionary) -> void:
	var look := [entity.kind, entity.flags]
	var before: Array = _looks.get(entity.id, [])
	if before != look:
		var old: Node3D = _views.get(entity.id)
		_views[entity.id] = _build(entity)
		_looks[entity.id] = look
		add_child(_views[entity.id])
		if old:
			_change(entity, old, before)
	var view: Node3D = _views[entity.id]
	view.position = entity.position
	view.rotation.y = entity.heading


## Une entité déjà visible change : la ressource épuisée joue sa fin, celle qui repousse grandit.
func _change(entity: Dictionary, old: Node3D, before: Array) -> void:
	if entity.kind != Kind.RESOURCE or before[0] != Kind.RESOURCE:
		old.queue_free()
	elif entity.flags & RESOURCE_DEPLETED:
		ResourceFx.finish(old, _shape_of(entity.flags), _striker_from.get(entity.id, old.position + Vector3.BACK))
	else:
		old.queue_free()
		_views[entity.id].position = entity.position
		ResourceFx.grow(_views[entity.id])


func _on_struck(id: int, player: int) -> void:
	var view: Node3D = _views.get(id)
	if view == null or _looks[id][0] != Kind.RESOURCE:
		return
	var type := _type_of(_looks[id][1])
	var hand := _hand_of(player)
	_striker_from[id] = hand.call()
	if not type.is_empty():
		ResourceFx.strike(view, type.shape, hand.call(), _tool_of(player))
		if player == Game.connection.get_player_id():
			HarvestSounds.pick_up()
		ResourceFx.fly_to(self, type.item_model, view.position + Vector3.UP * 0.6, hand)


## Où est la main de ce joueur, à tout moment (il bouge pendant que l'objet vole).
func _hand_of(player: int) -> Callable:
	if player == Game.connection.get_player_id():
		return func() -> Vector3: return Game.motion.get_feet_position() + Vector3.UP * 1.1
	return func() -> Vector3:
		for other: Dictionary in Game.connection.get_remote_players():
			if other.id == player:
				return other.position + Vector3.UP * 1.1
		return Vector3.ZERO


## Ce que ce joueur tient en main (clé d'objet, ou « »).
func _tool_of(player: int) -> String:
	if player == Game.connection.get_player_id():
		return Game.held_key()
	return Game.session.get_player_look(player).get("item", "")


func _type_of(flags: int) -> Dictionary:
	var type := flags & RESOURCE_TYPE_MASK
	return _resource_types[type] if type < _resource_types.size() else {}


func _shape_of(flags: int) -> String:
	return _type_of(flags).get("shape", "")


func _remove(id: int) -> void:
	if _views.has(id):
		_views[id].queue_free()
		_views.erase(id)
		_looks.erase(id)
		_striker_from.erase(id)


func _build(entity: Dictionary) -> Node3D:
	if entity.kind == Kind.RESOURCE:
		return ResourceLooks.build(_shape_of(entity.flags), entity.flags & RESOURCE_DEPLETED != 0)
	var view := Models.instantiate(MODELS.get(entity.kind, ""))
	if view == null:
		view = Models.shape("box", Vector3(0.5, 0.5, 0.5), Color8(200, 122, 255))
	if entity.kind == Kind.CLUE and entity.flags & CLUE_READ:
		view.scale = Vector3.ONE * 0.8 # déjà dans le journal
	return view
