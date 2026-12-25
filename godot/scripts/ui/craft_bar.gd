extends Control
## La fabrication en cours, en haut de l'écran : icône, nom, avancement. Cachée quand le bracelet
## est ouvert (l'onglet Fabrication le montre déjà).

const FROM_TOP := 120
const BAR := Vector2(210.0, 5.0)

var _icon := TextureRect.new()
var _name := UiStyle.label("", 15)
var _bar := ProgressBar.new()
var _left := 0.0
var _total := 1.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiStyle.box(UiStyle.SLOT, UiStyle.SLOT_EDGE, 8))
	panel.set_anchors_and_offsets_preset(PRESET_CENTER_TOP, PRESET_MODE_MINSIZE, FROM_TOP)
	panel.grow_horizontal = GROW_DIRECTION_BOTH
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	_icon.custom_minimum_size = Vector2(30, 30)
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var column := VBoxContainer.new()
	_bar.custom_minimum_size = BAR
	_bar.max_value = 1.0
	_bar.show_percentage = false
	_bar.add_theme_stylebox_override("background", _flat(Color(1, 1, 1, 0.12)))
	_bar.add_theme_stylebox_override("fill", _flat(UiStyle.ACCENT))
	column.add_child(_name)
	column.add_child(_bar)
	row.add_child(_icon)
	row.add_child(column)
	panel.add_child(row)
	add_child(panel)
	Game.session.craft_changed.connect(_on_craft)
	Game.session.player_died.connect(func(_left_bag: bool) -> void: _left = 0.0)


func _process(delta: float) -> void:
	_left -= delta
	visible = _left > 0.0 and not Game.menu_open
	_bar.value = 1.0 - maxf(_left, 0.0) / _total


func _on_craft(recipe_key: String, outcome: int, seconds: float) -> void:
	if outcome == OdysseeSession.CRAFT_DONE:
		_left = 0.0
	elif outcome == OdysseeSession.CRAFT_STARTED:
		var recipe := CraftStyle.recipe(recipe_key)
		_name.text = recipe.name
		_icon.texture = UiStyle.icon(recipe.output.get("icon", ""))
		_left = seconds
		_total = maxf(seconds, 0.01)


func _flat(color: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = color
	return box
