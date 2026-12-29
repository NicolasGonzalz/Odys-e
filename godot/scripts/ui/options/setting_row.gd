class_name SettingRow
## Les lignes des options : un nom à gauche, le réglage à droite.

const NAME_WIDTH := 230.0


static func slider(text: String, value: float, limits: Vector2, step: float, shown: Callable, changed: Callable) -> Control:
	var row := _row(text)
	var bar := HSlider.new()
	bar.min_value = limits.x
	bar.max_value = limits.y
	bar.step = step
	bar.value = value
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.focus_mode = Control.FOCUS_NONE
	var number := UiStyle.label(shown.call(value), 16)
	number.custom_minimum_size.x = 64
	number.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	bar.value_changed.connect(func(moved: float) -> void:
		number.text = shown.call(moved)
		changed.call(moved))
	bar.drag_ended.connect(func(_moved: bool) -> void: Sounds.play_ui("onglet"))
	row.add_child(bar)
	row.add_child(number)
	return row


## Des boutons côte à côte, un seul choisi. `choices` : textes ; `changed` reçoit le rang.
static func choice(text: String, choices: Array, chosen: int, changed: Callable) -> Control:
	var row := _row(text)
	var buttons: Array[Button] = []
	for i in choices.size():
		var shown := UiStyle.button(choices[i])
		shown.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		buttons.append(shown)
		row.add_child(shown)
		shown.pressed.connect(func() -> void:
			mark(buttons, i)
			changed.call(i))
	mark(buttons, chosen)
	return row


static func toggle(text: String, on: bool, changed: Callable) -> Control:
	return choice(text, ["Non", "Oui"], 1 if on else 0, func(i: int) -> void: changed.call(i == 1))


static func mark(buttons: Array[Button], chosen: int) -> void:
	for i in buttons.size():
		var here := i == chosen
		buttons[i].add_theme_stylebox_override("normal", UiStyle.box(UiStyle.GLASS if here else UiStyle.SLOT, UiStyle.ACCENT if here else UiStyle.SLOT_EDGE, 6, 2 if here else 1))
		buttons[i].add_theme_color_override("font_color", UiStyle.TEXT if here else UiStyle.DIM)


static func _row(text: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var name := UiStyle.label(text, 16, UiStyle.DIM)
	name.custom_minimum_size = Vector2(NAME_WIDTH, 34)
	name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	row.add_child(name)
	return row
