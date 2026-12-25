class_name MenuParts
## Les pièces du menu principal et de la pause : entrées de liste, champs, titres.


## Une entrée du menu : du texte clair, un trait doré et un fond quand on passe dessus.
static func entry(text: String, action: Callable, font_size := 25) -> Button:
	var shown := Button.new()
	shown.text = text
	shown.alignment = HORIZONTAL_ALIGNMENT_LEFT
	shown.focus_mode = Control.FOCUS_NONE
	shown.custom_minimum_size = Vector2(330, font_size * 1.9)
	shown.add_theme_font_override("font", UiStyle.BOLD)
	shown.add_theme_font_size_override("font_size", font_size)
	shown.add_theme_color_override("font_color", Color(UiStyle.PAPER, 0.86))
	shown.add_theme_color_override("font_hover_color", Color.WHITE)
	shown.add_theme_color_override("font_pressed_color", UiStyle.GOAL)
	shown.add_theme_color_override("font_disabled_color", Color(UiStyle.PAPER, 0.3))
	shown.add_theme_stylebox_override("normal", _bar(Color.TRANSPARENT, Color.TRANSPARENT))
	shown.add_theme_stylebox_override("disabled", _bar(Color.TRANSPARENT, Color.TRANSPARENT))
	shown.add_theme_stylebox_override("hover", _bar(UiStyle.SHADE, UiStyle.GOAL))
	shown.add_theme_stylebox_override("pressed", _bar(UiStyle.SHADE, UiStyle.GOAL))
	shown.mouse_entered.connect(func() -> void: Sounds.play_ui("onglet", -8.0))
	shown.pressed.connect(func() -> void: Sounds.play_ui("clic"))
	shown.pressed.connect(action)
	return shown


static func field(parent: Control, hint: String, value: String) -> LineEdit:
	parent.add_child(UiStyle.label(hint, 14, Color(UiStyle.PAPER, 0.7)))
	var shown := LineEdit.new()
	shown.text = value
	shown.custom_minimum_size.y = 38
	shown.add_theme_stylebox_override("normal", UiStyle.box(UiStyle.SLOT, UiStyle.SLOT_EDGE))
	shown.add_theme_stylebox_override("focus", UiStyle.box(UiStyle.SLOT, UiStyle.ACCENT))
	shown.add_theme_color_override("font_color", UiStyle.TEXT)
	parent.add_child(shown)
	return shown


static func action(text: String, does: Callable, width := 0.0) -> Button:
	var shown := UiStyle.button(text)
	shown.custom_minimum_size = Vector2(width, 40)
	shown.add_theme_font_size_override("font_size", 17)
	shown.pressed.connect(does)
	return shown


## Un panneau de verre à remplir.
static func panel(width: float) -> Array:
	var glass := PanelContainer.new()
	glass.add_theme_stylebox_override("panel", UiStyle.box(Color(UiStyle.GLASS, 0.86), Color(UiStyle.GLASS_EDGE, 0.5), 14, 1))
	glass.custom_minimum_size.x = width
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	margin.add_child(column)
	glass.add_child(margin)
	return [glass, column]


static func _bar(fill: Color, edge: Color) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = fill
	style.border_color = edge
	style.border_width_left = 4
	style.content_margin_left = 18.0
	style.content_margin_right = 18.0
	return style
