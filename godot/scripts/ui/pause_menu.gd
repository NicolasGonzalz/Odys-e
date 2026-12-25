extends Control
## Menu pause (Échap) : le monde continue (partie en ligne), mais on peut reprendre, revenir au
## menu principal ou quitter le jeu.


func _ready() -> void:
	var column := OverlayPanel.build(self, 380.0)
	var title := UiStyle.label("Pause", 26, UiStyle.ACCENT)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(title)
	column.add_child(_entry("Reprendre", close))
	column.add_child(VolumeSliders.new())
	column.add_child(_entry("Retour au menu", func() -> void: Game.leave_game()))
	column.add_child(_entry("Quitter le jeu", func() -> void: get_tree().quit()))
	visible = false


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("release_mouse"):
		return
	if visible:
		close()
	elif not Game.menu_open:
		open()
	else:
		return
	get_viewport().set_input_as_handled()


func open() -> void:
	visible = true
	Game.menu_open = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func close() -> void:
	visible = false
	Game.menu_open = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _entry(text: String, action: Callable) -> Button:
	var shown := UiStyle.button(text)
	shown.custom_minimum_size = Vector2(0, 44)
	shown.pressed.connect(action)
	return shown
