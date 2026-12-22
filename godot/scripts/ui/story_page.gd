extends VBoxContainer
## Onglet Histoire : la frise des indices lus, la liste (par date) et le texte de celui qu'on
## choisit, les étapes du fil comprises et les souvenirs retrouvés.

var _timeline: Timeline
var _list: VBoxContainer
var _reading: Label
var _summary: Label


func _ready() -> void:
	add_theme_constant_override("separation", 8)
	_timeline = Timeline.new()
	add_child(_timeline)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	row.add_child(_scrolling(250.0, _new_list()))
	_reading = OverlayPanel.paragraph("Choisissez un indice.", 15, UiStyle.DIM)
	_reading.custom_minimum_size = Vector2(400, 0)
	row.add_child(_scrolling(440.0, _reading))
	add_child(row)
	_summary = UiStyle.label("", 14, UiStyle.DIM)
	add_child(_summary)
	Game.session.clue_read.connect(func(_clue: int, _fresh: bool) -> void:
		if is_visible_in_tree():
			refresh())


func refresh() -> void:
	var entries := _read_clues()
	_timeline.dates = PackedStringArray(entries.map(func(e: Dictionary) -> String: return e.clue.date))
	for child in _list.get_children():
		child.queue_free()
	for entry: Dictionary in entries:
		var shown := UiStyle.button("%s  %s" % [entry.clue.date, entry.clue.title])
		shown.alignment = HORIZONTAL_ALIGNMENT_LEFT
		shown.clip_text = true
		shown.pressed.connect(func() -> void: _read(entry))
		_list.add_child(shown)
	if entries.is_empty():
		_list.add_child(UiStyle.label("Aucun indice lu.", 14, UiStyle.DIM))
	_summary.text = "Fil de l'histoire : %d étape(s) comprise(s) sur %d   ·   souvenirs retrouvés : %d" % [
		Game.session.get_understood_steps().size(), Game.catalog.get_steps().size(),
		Game.session.get_memories().size()]


func set_accent(color: Color) -> void:
	_timeline.accent = color


func _new_list() -> VBoxContainer:
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = SIZE_EXPAND_FILL
	return _list


func _scrolling(width: float, content: Control) -> ScrollContainer:
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(width, 250)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.add_child(content)
	return scroll


## Les indices du journal avec leur définition, triés par date.
func _read_clues() -> Array:
	var entries := []
	for entry: Dictionary in Game.session.get_journal():
		entries.append({"entry": entry, "clue": Game.catalog.get_clue(entry.clue)})
	entries.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.clue.date < b.clue.date)
	return entries


func _read(entry: Dictionary) -> void:
	_reading.text = "%s\n\n%s" % [entry.clue.title, ClueText.of(entry.clue, entry.entry)]
	_reading.add_theme_color_override("font_color", UiStyle.TEXT)
