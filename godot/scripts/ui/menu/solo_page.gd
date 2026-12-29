extends VBoxContainer
## Jouer seul : ses mondes, en créer un, en effacer un (deux clics).

signal chosen(path: String)

const LIST_HEIGHT := 260.0

var button_text := "Jouer"
var _list := VBoxContainer.new()
var _name: LineEdit
var _status := UiStyle.label("", 14, UiStyle.WARNING)


func _ready() -> void:
	add_theme_constant_override("separation", 10)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = LIST_HEIGHT
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list.size_flags_horizontal = SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 6)
	scroll.add_child(_list)
	add_child(scroll)
	_name = MenuParts.field(self, "Nouveau monde", SoloWorlds.free_name())
	add_child(MenuParts.action("Créer et jouer", _create))
	add_child(_status)
	_show_worlds()


func _show_worlds() -> void:
	for child in _list.get_children():
		child.queue_free()
	var worlds := SoloWorlds.list()
	if worlds.is_empty():
		_list.add_child(UiStyle.label("Aucun monde pour l'instant : créez le premier.", 16, UiStyle.DIM))
	for world in worlds:
		_list.add_child(_row(world))


func _row(world: Dictionary) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var text := VBoxContainer.new()
	text.size_flags_horizontal = SIZE_EXPAND_FILL
	text.add_theme_constant_override("separation", -2)
	text.add_child(UiStyle.label(world.name, 19))
	text.add_child(UiStyle.label("Joué %s" % SoloWorlds.when(world.played), 13, UiStyle.DIM))
	row.add_child(text)
	row.add_child(MenuParts.action(button_text, func() -> void: chosen.emit(world.path), 110.0))
	var delete := MenuParts.action("Effacer", func() -> void: pass, 110.0)
	delete.pressed.connect(func() -> void: _ask_delete(delete, world))
	row.add_child(delete)
	return row


## Le premier clic demande, le second efface pour de bon.
func _ask_delete(button: Button, world: Dictionary) -> void:
	if button.text == "Effacer":
		button.text = "Sûr ?"
		button.add_theme_color_override("font_color", UiStyle.WARNING)
		_status.text = "« %s » sera effacé pour toujours." % world.name
		return
	SoloWorlds.delete(world.path)
	_status.text = "« %s » effacé." % world.name
	_name.text = SoloWorlds.free_name()
	_show_worlds()


func _create() -> void:
	var path := SoloWorlds.path_for_new(_name.text)
	if path == "":
		_status.text = "Ce nom est vide ou déjà pris."
		return
	chosen.emit(path)
