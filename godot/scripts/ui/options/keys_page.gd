extends VBoxContainer
## Options, touches : cliquer sur une touche puis presser la nouvelle (Échap annule). Déjà prise : les deux s'échangent.

var _buttons := {} # action -> Button
var _waiting := ""
var _hint := UiStyle.label("", 14, UiStyle.DIM)


func _init() -> void:
	add_theme_constant_override("separation", 8)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 26)
	grid.add_theme_constant_override("v_separation", 5)
	for spec: Array in KeyBindings.ACTIONS:
		grid.add_child(_row(spec[0], spec[1]))
	scroll.add_child(grid)
	add_child(scroll)
	var foot := HBoxContainer.new()
	_hint.size_flags_horizontal = SIZE_EXPAND_FILL
	foot.add_child(_hint)
	var reset := UiStyle.button("Touches de départ")
	reset.pressed.connect(_reset)
	foot.add_child(reset)
	add_child(foot)
	_say("Cliquez sur une touche pour la changer.")


func _input(event: InputEvent) -> void:
	if _waiting == "" or not event.is_pressed() or not (event is InputEventKey or event is InputEventMouseButton):
		return
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.physical_keycode == KEY_ESCAPE:
		_say("Rien n'a changé.")
	elif KeyBindings.can_use(event):
		var swapped := KeyBindings.rebind(_waiting, event)
		_say("Échangée avec « %s »." % swapped if swapped != "" else "Touche changée.")
	else:
		return
	_waiting = ""
	_show_keys()


func _row(action: String, text: String) -> Control:
	var row := HBoxContainer.new()
	row.size_flags_horizontal = SIZE_EXPAND_FILL
	var name := UiStyle.label(text, 16, UiStyle.DIM)
	name.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(name)
	var key := UiStyle.button(KeyBindings.text(action))
	key.custom_minimum_size = Vector2(120, 30)
	key.pressed.connect(func() -> void: _listen_for(action))
	_buttons[action] = key
	row.add_child(key)
	return row


func _listen_for(action: String) -> void:
	_show_keys()
	_waiting = action
	_buttons[action].text = "…"
	_say("Pressez la nouvelle touche (Échap annule).")


func _show_keys() -> void:
	for action: String in _buttons:
		_buttons[action].text = KeyBindings.text(action)


func _reset() -> void:
	_waiting = ""
	KeyBindings.reset()
	_show_keys()
	_say("Touches de départ remises.")


func _say(text: String) -> void:
	_hint.text = text
