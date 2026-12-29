extends Node3D
## Les autres joueurs, interpolés par l'extension à partir des snapshots (un léger retard).
## Chacun a son survivant animé (SurvivorBody) ; une silhouette provisoire si le modèle manque.

const BODY_HEIGHT := 1.8
const LABEL_M := 1.96
const LABEL_CROUCHED_M := 1.62
const DEFAULT_LOOK := "teo" # tant qu'il n'a pas choisi, ou que son modèle manque

var _players := {} # id -> Node3D


func _ready() -> void:
	Game.session.resource_struck.connect(_on_struck)
	Game.session.boss_hit.connect(func(_boss: int, player: int, _kind: int, _damage: int) -> void: _on_struck(0, player))
	Game.session.animal_hit.connect(_on_animal_hit)
	Game.session.player_look_changed.connect(_dress)
	Game.session.player_crafting.connect(_on_crafting)
	Game.session.weapon_reloading.connect(_on_reloading)


## Il frappe.
func _on_struck(_entity: int, player: int) -> void:
	if not _players.has(player):
		return
	var body := _players[player].get_node_or_null("Body") as SurvivorBody
	if body:
		body.strike()


## Il touche un animal, ou le dépèce, penché dessus.
func _on_animal_hit(_animal: int, player: int, kind: int, _damage: int) -> void:
	if kind != AnimalBody.CARVED:
		_on_struck(0, player)
		return
	var body := _players[player].get_node_or_null("Body") as SurvivorBody if _players.has(player) else null
	if body:
		body.craft(CraftStyle.CARVING, CarveGesture.SECONDS)


## Il recharge.
func _on_reloading(player: int, weapon: String, seconds: float) -> void:
	var body := _players[player].get_node_or_null("Body") as SurvivorBody if _players.has(player) else null
	if body and seconds > 0.0 and CraftStyle.RELOADS.has(weapon):
		body.craft(CraftStyle.for_reload(weapon), seconds)


## Il fabrique : à l'établi et à la forge, il prend un marteau le temps de l'ouvrage.
func _on_crafting(player: int, recipe_key: String, seconds: float) -> void:
	var body := _players[player].get_node_or_null("Body") as SurvivorBody if _players.has(player) else null
	if body == null:
		return
	var style := CraftStyle.for_recipe(CraftStyle.recipe(recipe_key))
	body.craft(style, seconds)
	body.hold(style.tool, "outils/marteau" if style.tool != "" else "")
	await get_tree().create_timer(seconds + 0.2).timeout
	if is_instance_valid(body) and not body.is_crafting():
		_dress(player)


func _process(delta: float) -> void:
	var seen := {}
	for player: Dictionary in Game.connection.get_remote_players():
		seen[player.id] = true
		var view: Node3D = _players.get(player.id)
		if view == null:
			view = _spawn(player.id)
		_move(view, player, delta)
	for id: int in _players.keys():
		if not seen.has(id):
			_players[id].queue_free() # parti, ou hors de vue
			_players.erase(id)


func _move(view: Node3D, player: Dictionary, delta: float) -> void:
	var step: Vector3 = player.position - view.position if view.has_meta("placed") else Vector3.ZERO
	view.set_meta("placed", true)
	view.position = player.position
	view.rotation.y = player.heading
	var body := view.get_node_or_null("Body") as SurvivorBody
	if body:
		var velocity := (view.global_basis.inverse() * step / maxf(delta, 0.001)).limit_length(9.0)
		body.animate(delta, velocity, player.crouched, player.grounded)
	var label: Label3D = view.get_node("Label")
	label.position.y = lerpf(label.position.y, LABEL_CROUCHED_M if player.crouched else LABEL_M, minf(1.0, delta * 9.0))


func _spawn(id: int) -> Node3D:
	var view := Node3D.new()
	view.add_child(_label())
	add_child(view)
	_players[id] = view
	_dress(id)
	return view


## Son survivant, son objet en main et son pseudo, tels que le serveur les annonce.
func _dress(id: int) -> void:
	if not _players.has(id):
		return
	var view: Node3D = _players[id]
	var look := Game.session.get_player_look(id)
	view.get_node("Label").text = look.get("name", "")
	var key := _survivor_key(look.get("survivor", -1))
	if view.get_meta("look", "") != key:
		view.set_meta("look", key)
		_replace_body(view, key)
	var body := view.get_node("Body") as SurvivorBody
	if body:
		body.drop_reload(look.get("item", ""))
		body.wear_mask(look.get("masked", false))
	if body and not body.is_crafting():
		body.hold(look.get("item", ""), look.get("item_model", ""))


func _survivor_key(rank: int) -> String:
	var all := Game.catalog.get_survivors()
	var key: String = all[rank].key if rank >= 0 and rank < all.size() else DEFAULT_LOOK
	return key if ResourceLoader.exists("res://assets/personnages/%s.glb" % key) else DEFAULT_LOOK


func _replace_body(view: Node3D, key: String) -> void:
	var old := view.get_node_or_null("Body")
	if old:
		view.remove_child(old)
		old.queue_free()
	var body: Node3D = SurvivorBody.create(key)
	if body == null:
		body = _silhouette()
	body.name = "Body"
	view.add_child(body)


func _silhouette() -> Node3D:
	var body := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.height = BODY_HEIGHT
	capsule.radius = 0.35
	body.mesh = capsule
	body.position.y = BODY_HEIGHT / 2.0
	return body


func _label() -> Label3D:
	var label := Label3D.new()
	label.name = "Label"
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.pixel_size = 0.0045
	label.position.y = LABEL_M
	return label
