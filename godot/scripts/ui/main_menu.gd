extends Control
## Menu principal : jouer seul (serveur local), rejoindre une partie (adresse et code
## d'invitation), quitter. Les options d'essai de la ligne de commande le sautent.

var _name: LineEdit
var _address: LineEdit
var _invite: LineEdit
var _join_form: VBoxContainer
var _status: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if LaunchOptions.skips_menu():
		_start_from_options.call_deferred()
		return
	_build()


func _draw() -> void:
	var top := Color(0.02, 0.10, 0.13)
	var bottom := Color(0.05, 0.24, 0.26)
	for i in 32:
		var band := Rect2(0, size.y * i / 32.0, size.x, size.y / 32.0 + 1.0)
		draw_rect(band, top.lerp(bottom, i / 31.0))


func _start_from_options() -> void:
	var options := LaunchOptions.all()
	var player_name: String = options.get("name", PlayerSettings.get_value("name", "Survivant"))
	if options.has("solo"):
		Game.play_solo(player_name, options.get("trial", ""))
	elif options.has("connect"):
		Game.join_game(options.connect, player_name, options.get("invite", ""))
	else:
		get_tree().change_scene_to_file(Game.GAME_SCENE) # seul, sans serveur


func _build() -> void:
	var column := VBoxContainer.new()
	column.set_anchors_and_offsets_preset(PRESET_CENTER)
	column.grow_horizontal = GROW_DIRECTION_BOTH
	column.grow_vertical = GROW_DIRECTION_BOTH
	column.custom_minimum_size = Vector2(420, 0)
	column.add_theme_constant_override("separation", 14)
	var title := UiStyle.label("Odyssée", 64, UiStyle.ACCENT)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(title)
	_name = _field(column, "Votre nom", PlayerSettings.get_value("name", "Survivant"))
	column.add_child(_menu_button("Jouer seul", _on_solo))
	column.add_child(_menu_button("Rejoindre une partie", func() -> void: _join_form.visible = not _join_form.visible))
	column.add_child(_build_join_form())
	column.add_child(_menu_button("Quitter", func() -> void: get_tree().quit()))
	_status = UiStyle.label("", 15, UiStyle.WARNING)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(_status)
	add_child(column)


func _build_join_form() -> Control:
	_join_form = VBoxContainer.new()
	_join_form.visible = false
	_address = _field(_join_form, "Adresse du serveur (ip ou ip:port)", PlayerSettings.get_value("address"))
	_invite = _field(_join_form, "Code d'invitation (s'il y en a un)", PlayerSettings.get_value("invite"))
	_join_form.add_child(_menu_button("Se connecter", _on_join))
	return _join_form


func _field(parent: Control, hint: String, value: String) -> LineEdit:
	parent.add_child(UiStyle.label(hint, 14, UiStyle.DIM))
	var field := LineEdit.new()
	field.text = value
	field.add_theme_stylebox_override("normal", UiStyle.box(UiStyle.SLOT, UiStyle.SLOT_EDGE))
	field.add_theme_color_override("font_color", UiStyle.TEXT)
	parent.add_child(field)
	return field


func _menu_button(text: String, action: Callable) -> Button:
	var shown := UiStyle.button(text)
	shown.custom_minimum_size = Vector2(0, 48)
	shown.add_theme_font_size_override("font_size", 20)
	shown.pressed.connect(action)
	return shown


func _player_name() -> String:
	var shown := _name.text.strip_edges()
	return shown if shown != "" else "Survivant"


func _on_solo() -> void:
	PlayerSettings.set_values({"name": _player_name()})
	if not Game.play_solo(_player_name()):
		_status.text = "Impossible de lancer le serveur local (odyssee_server introuvable ?)."


func _on_join() -> void:
	PlayerSettings.set_values({"name": _player_name(), "address": _address.text.strip_edges(),
		"invite": _invite.text.strip_edges()})
	if not Game.join_game(_address.text, _player_name(), _invite.text):
		_status.text = Game.connection.get_status()
