extends Node
## Les sons des événements annoncés par le serveur : fabrication, mort, réveil, indices.


func _ready() -> void:
	Game.session.craft_changed.connect(_on_craft)
	Game.session.player_died.connect(func(_left_bag: bool) -> void: Sounds.play_ui("mort"))
	Game.session.survivors_changed.connect(_on_survivors)
	Game.session.clue_read.connect(_on_clue)
	Game.session.clue_locked.connect(func(_clue: int, _owner: int) -> void: Sounds.play_ui("refus"))


## Les gestes, eux, s'entendent à chaque coup (CraftHands).
func _on_craft(_recipe: String, outcome: int, _seconds: float) -> void:
	match outcome:
		OdysseeSession.CRAFT_STARTED:
			pass
		OdysseeSession.CRAFT_DONE:
			Sounds.play_ui("fabrique_fini")
		_:
			Sounds.play_ui("refus")


func _on_survivors(awakening: bool) -> void:
	if awakening and Game.session.get_my_survivor() >= 0:
		Sounds.play_ui("reveil")


func _on_clue(_clue: int, fresh: bool) -> void:
	if fresh:
		Sounds.play_ui("indice")
