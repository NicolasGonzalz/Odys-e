extends Node
## Les sons des événements annoncés par le serveur : fabrication, mort, réveil, indices.

const CRAFT_GESTURE_SECONDS := 0.62

var _craft_left := 0.0
var _until_gesture := 0.0


func _ready() -> void:
	Game.session.craft_changed.connect(_on_craft)
	Game.session.player_died.connect(func(_left_bag: bool) -> void: Sounds.play_ui("mort"))
	Game.session.survivors_changed.connect(_on_survivors)
	Game.session.clue_read.connect(_on_clue)
	Game.session.clue_locked.connect(func(_clue: int, _owner: int) -> void: Sounds.play_ui("refus"))


## Pendant une fabrication, les gestes s'enchaînent.
func _process(delta: float) -> void:
	_craft_left -= delta
	_until_gesture -= delta
	if _craft_left > 0.2 and _until_gesture <= 0.0:
		_until_gesture = CRAFT_GESTURE_SECONDS * randf_range(0.75, 1.3)
		Sounds.play_self("fabrique", -3.0)


func _on_craft(_recipe: String, outcome: int, seconds: float) -> void:
	match outcome:
		OdysseeSession.CRAFT_STARTED:
			_craft_left = seconds
		OdysseeSession.CRAFT_DONE:
			_craft_left = 0.0
			Sounds.play_ui("fabrique_fini")
		_:
			Sounds.play_ui("refus")


func _on_survivors(awakening: bool) -> void:
	if awakening and Game.session.get_my_survivor() >= 0:
		Sounds.play_ui("reveil")


func _on_clue(_clue: int, fresh: bool) -> void:
	if fresh:
		Sounds.play_ui("indice")
