extends Control
## Menu pause (Échap, docs/GAMEPLAY.md § 5). Seul, le monde s'arrête vraiment ; à plusieurs il continue.

const WIDTH := 400.0

var _shade := ColorRect.new()
var _main: Control
var _options: OptionsPanel
var _note := UiStyle.label("", 15, Color(UiStyle.PAPER, 0.75))
var _save: Button
var _load: Button
## Ouvert pendant le choix du survivant : on y revient, souris libre.
var _over_choice := false


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_shade.color = Color(0.0, 0.03, 0.04, 0.68)
	_shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_shade)
	_main = _build_main()
	add_child(_main)
	visible = false
	if LaunchOptions.all().has("pause"): # essais de rendu
		_open_later.call_deferred(LaunchOptions.all().pause)


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("release_mouse"):
		return
	if _options:
		_close_options()
	elif visible:
		close()
	elif not Game.menu_open or _is_choosing_survivor():
		open()
	else:
		return
	get_viewport().set_input_as_handled()


func _is_choosing_survivor() -> bool:
	return Game.session.knows_survivors() and Game.session.get_my_survivor() < 0


func open() -> void:
	_over_choice = _is_choosing_survivor()
	visible = true
	_shade.color.a = 0.92 if _over_choice else 0.68
	Game.menu_open = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Game.set_paused(true)
	_save.visible = Game.owns_world()
	_load.visible = Game.owns_world()
	_note.text = _explain()


func close() -> void:
	visible = false
	Game.menu_open = _over_choice
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if _over_choice else Input.MOUSE_MODE_CAPTURED
	Game.set_paused(false)


func _build_main() -> Control:
	var column := VBoxContainer.new()
	column.set_anchors_and_offsets_preset(PRESET_CENTER_LEFT, PRESET_MODE_MINSIZE, 90)
	column.grow_vertical = GROW_DIRECTION_BOTH
	column.position.y -= 50.0 # au-dessus des signes vitaux
	column.add_theme_constant_override("separation", 2)
	var title := UiStyle.label("PAUSE", 54, UiStyle.PAPER)
	title.add_theme_font_override("font", UiStyle.BOLD)
	column.add_child(title)
	_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_note.custom_minimum_size = Vector2(WIDTH, 70)
	column.add_child(_note)
	column.add_child(MenuParts.entry("Reprendre", close))
	_save = MenuParts.entry("Sauvegarder", Game.save_now)
	column.add_child(_save)
	column.add_child(MenuParts.entry("Options", _open_options))
	_load = MenuParts.entry("Charger une autre partie", func() -> void: Game.leave_game(true, "solo"))
	column.add_child(_load)
	column.add_child(MenuParts.entry("Retour au menu", func() -> void: Game.leave_game()))
	column.add_child(MenuParts.entry("Quitter le jeu", func() -> void: get_tree().quit()))
	return column


func _explain() -> String:
	if Game.is_hosting():
		return "Vos amis vous rejoignent avec :\n%s   code %s\nLe monde continue pendant ce menu." % [" ou ".join(Game.host_addresses()), Game.host_code()]
	if Game.owns_world():
		return "Le monde est arrêté. Il est sauvegardé toutes les cinq minutes, et quand vous quittez."
	return "Partie en ligne : le monde continue pendant ce menu, et le serveur sauvegarde."


func _open_options() -> void:
	_main.visible = false
	var parts := MenuParts.panel(760.0)
	var glass: Control = parts[0]
	_options = OptionsPanel.new()
	_options.closed.connect(_close_options)
	parts[1].add_child(_options)
	add_child(glass)
	glass.set_anchors_and_offsets_preset(PRESET_CENTER)
	glass.grow_horizontal = GROW_DIRECTION_BOTH
	glass.grow_vertical = GROW_DIRECTION_BOTH


func _close_options() -> void:
	_options.get_parent().get_parent().get_parent().queue_free()
	_options = null
	_main.visible = true


func _open_later(page: String) -> void:
	await get_tree().create_timer(2.5, true).timeout
	open()
	if page != "":
		_open_options()
		_options.show_page(int(page))
