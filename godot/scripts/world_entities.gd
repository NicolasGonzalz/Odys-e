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
var _resource_shapes: Array[String] = []


func _ready() -> void:
	for type: Dictionary in Game.catalog.get_resource_types():
		_resource_shapes.append(type.shape)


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
	if _looks.get(entity.id) != look:
		_remove(entity.id)
		_views[entity.id] = _build(entity)
		_looks[entity.id] = look
		add_child(_views[entity.id])
	var view: Node3D = _views[entity.id]
	view.position = entity.position
	view.rotation.y = entity.heading


func _remove(id: int) -> void:
	if _views.has(id):
		_views[id].queue_free()
		_views.erase(id)
		_looks.erase(id)


func _build(entity: Dictionary) -> Node3D:
	if entity.kind == Kind.RESOURCE:
		return _build_resource(entity.flags)
	var view := Models.instantiate(MODELS.get(entity.kind, ""))
	if view == null:
		view = Models.shape("box", Vector3(0.5, 0.5, 0.5), Color8(200, 122, 255))
	if entity.kind == Kind.CLUE and entity.flags & CLUE_READ:
		view.scale = Vector3.ONE * 0.8 # déjà dans le journal
	return view


func _build_resource(flags: int) -> Node3D:
	var type := flags & RESOURCE_TYPE_MASK
	var shape := _resource_shapes[type] if type < _resource_shapes.size() else ""
	var view := ResourceLooks.build(shape)
	if flags & RESOURCE_DEPLETED:
		view.scale = Vector3.ONE * ResourceLooks.DEPLETED_SCALE
	return view
