extends ColorRect
## La nuit passée dans son sac de couchage : l'écran s'éteint, puis se rouvre sur le jour nouveau.

const HOLD_SECONDS := 1.6
const OPEN_SECONDS := 1.8

var _title := UiStyle.label("", 44, UiStyle.PAPER)
var _left := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	color = Color(0.01, 0.015, 0.03)
	_title.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(_title)
	visible = false
	Game.sky.slept.connect(_on_slept)


func _process(delta: float) -> void:
	if _left <= 0.0:
		return
	_left -= delta
	modulate.a = clampf(_left / OPEN_SECONDS, 0.0, 1.0)
	visible = _left > 0.0


func _on_slept(day: int) -> void:
	_title.text = "Jour %d" % day
	_left = HOLD_SECONDS + OPEN_SECONDS
	modulate.a = 1.0
	visible = true
