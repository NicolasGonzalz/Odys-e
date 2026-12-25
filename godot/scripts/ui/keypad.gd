extends Control
## Le pavé à code d'un bunker : quatre chiffres, au clavier ou à la souris. Le serveur dit si c'est le bon.

const LENGTH := 4
const KEYS := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "Effacer", "0", "Quitter"]
const RED := Color(1.0, 0.45, 0.38)

var _mechanism := {}
var _typed := ""
var _title: Label
var _screen: Label


func _ready() -> void:
	var column := OverlayPanel.build(self, 300.0)
	_title = UiStyle.label("", 18, UiStyle.ACCENT)
	_screen = UiStyle.label("", 40)
	for shown: Label in [_title, _screen]:
		shown.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		column.add_child(shown)
	column.add_child(_build_keys())
	visible = false
	Game.session.code_refused.connect(_on_refused)
	Game.session.quest_changed.connect(_on_changed)


func open(mechanism: Dictionary) -> void:
	_mechanism = mechanism
	_title.text = Quest.title_of(mechanism)
	_clear()
	visible = true
	Game.menu_open = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func close() -> void:
	visible = false
	Game.menu_open = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _build_keys() -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = 3
	for key: String in KEYS:
		var button := UiStyle.button(key)
		button.custom_minimum_size = Vector2(88, 48)
		button.pressed.connect(_press.bind(key))
		grid.add_child(button)
	return grid


## La place de la touche, pas son signe : les chiffres du haut marchent sans Maj sur un clavier français.
func _input(event: InputEvent) -> void:
	if not visible or not event is InputEventKey or not event.pressed or event.echo:
		return
	var key: Key = event.physical_keycode
	if key >= KEY_0 and key <= KEY_9:
		_press(str(key - KEY_0))
	elif key >= KEY_KP_0 and key <= KEY_KP_9:
		_press(str(key - KEY_KP_0))
	elif key == KEY_BACKSPACE:
		_press("Effacer")
	elif key == KEY_ESCAPE:
		close()
	else:
		return
	get_viewport().set_input_as_handled()


func _press(key: String) -> void:
	match key:
		"Quitter": close()
		"Effacer": _clear()
		_ when _typed.length() < LENGTH: _type(key)


func _type(digit: String) -> void:
	_typed += digit
	_show(UiStyle.TEXT)
	Sounds.play_ui("clic")
	if _typed.length() == LENGTH:
		Game.session.request_enter_code(_mechanism.rank, int(_typed))


func _clear() -> void:
	_typed = ""
	_show(UiStyle.TEXT)


func _show(color: Color) -> void:
	_screen.text = " ".join((_typed + "____").left(LENGTH).split(""))
	_screen.add_theme_color_override("font_color", color)


func _on_refused(rank: int) -> void:
	if not visible or rank != _mechanism.rank:
		return
	_show(RED)
	Sounds.play_ui("refus")
	await get_tree().create_timer(0.7).timeout
	_clear()


func _on_changed(news: String, _player: int) -> void:
	if visible and news == _mechanism.grants:
		close()
