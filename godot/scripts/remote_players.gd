extends Node3D
## Les autres joueurs, interpolés par l'extension à partir des snapshots (un léger retard).
## Une silhouette provisoire par joueur, en attendant le survivant animé (T015).

const BODY_HEIGHT := 1.8

var _players := {} # id -> Node3D


func _process(_delta: float) -> void:
	var seen := {}
	for player: Dictionary in Game.connection.get_remote_players():
		seen[player.id] = true
		var view: Node3D = _players.get(player.id)
		if view == null:
			view = _spawn(player.id)
		view.position = player.position
		view.rotation.y = player.heading
	for id: int in _players.keys():
		if not seen.has(id):
			_players[id].queue_free() # parti, ou hors de vue
			_players.erase(id)


func _spawn(id: int) -> Node3D:
	var view := Node3D.new()
	var body := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.height = BODY_HEIGHT
	capsule.radius = 0.35
	body.mesh = capsule
	body.position.y = BODY_HEIGHT / 2.0
	view.add_child(body)
	var label := Label3D.new()
	label.text = "Joueur %d" % id
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.position.y = BODY_HEIGHT + 0.3
	view.add_child(label)
	add_child(view)
	_players[id] = view
	return view
