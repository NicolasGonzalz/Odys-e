extends Control
## À droite du viseur, « E - Fouiller » sur une ombre : ce qu'on peut faire du poste regardé, ou de celui qu'on tient.

const FROM_CROSSHAIR := Vector2(150.0, 70.0)
const BAR := Vector2(120.0, 4.0)

var _title := UiStyle.label("", 15, Color(UiStyle.PAPER, 0.7))
var _keys := VBoxContainer.new()
var _bar := ColorRect.new()
var _shown := ""


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	var column := VBoxContainer.new()
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", _shade())
	panel.set_anchors_and_offsets_preset(PRESET_CENTER)
	panel.position += FROM_CROSSHAIR
	_keys.add_theme_constant_override("separation", 0)
	_bar.color = UiStyle.GOAL
	_bar.custom_minimum_size = Vector2(0.0, BAR.y)
	_bar.size_flags_horizontal = SIZE_SHRINK_BEGIN
	for part: Control in [_title, _keys, _bar]:
		column.add_child(part)
	panel.add_child(column)
	add_child(panel)
	hide_all()


func hide_all() -> void:
	visible = false


## Un poste en main.
func show_placing(name: String) -> void:
	_show(name, [[KeyBindings.text("secondary"), "Poser"]], 0.0)


func show_use(title: String, use: String, action := "use") -> void:
	_show(title, [[KeyBindings.text(action), use]], 0.0)


## Le poste regardé ; `hold` : avancement de la reprise, de 0 à 1.
func show_station(station: Dictionary, uses: Dictionary, hold: float) -> void:
	if station.is_empty():
		hide_all()
		return
	var keys := []
	if uses.has(station.station):
		keys.append([KeyBindings.text("use"), uses[station.station]])
	if station.id != OdysseeConnection.SHELTER_TABLE:
		keys.append([KeyBindings.text("secondary") + " tenu", "Reprendre"])
	_show(StationLooks.name_of(station.station), keys, hold)


func _show(title: String, keys: Array, hold: float) -> void:
	visible = true
	_bar.custom_minimum_size.x = BAR.x * hold
	_bar.modulate.a = 1.0 if hold > 0.0 else 0.0
	if _shown == title + str(keys):
		return
	_shown = title + str(keys)
	_title.text = title
	for child in _keys.get_children():
		child.queue_free()
	for key: Array in keys:
		_keys.add_child(UiStyle.label("%s - %s" % key, 23, UiStyle.PAPER))


func _shade() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = UiStyle.SHADE
	style.content_margin_left = 16.0
	style.content_margin_right = 16.0
	style.content_margin_top = 5.0
	style.content_margin_bottom = 7.0
	return style
