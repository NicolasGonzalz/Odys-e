class_name Toast
extends PanelContainer
## Une notification : une icône d'objet s'il y en a une, un texte court. Elle s'efface seule.

const SECONDS := 4.0
const FADE := 0.5

var text := ""
var _times := 1
var _left := SECONDS
var _label := UiStyle.label("", 18, UiStyle.PAPER)


func _init(shown := "", icon := "") -> void:
	text = shown
	size_flags_horizontal = SIZE_SHRINK_END
	mouse_filter = MOUSE_FILTER_IGNORE
	var style := StyleBoxFlat.new()
	style.bg_color = UiStyle.SHADE
	style.border_color = Color(UiStyle.PAPER, 0.5)
	style.border_width_right = 3
	style.set_content_margin_all(6)
	style.content_margin_left = 12.0
	style.content_margin_right = 14.0
	add_theme_stylebox_override("panel", style)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var texture := UiStyle.icon(icon)
	if texture:
		var picture := TextureRect.new()
		picture.texture = texture
		picture.custom_minimum_size = Vector2(28, 28)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		row.add_child(picture)
	_label.text = shown
	row.add_child(_label)
	add_child(row)


## Le même message encore une fois : on le compte au lieu de l'empiler.
func repeat() -> void:
	_times += 1
	retell("%s  ×%d" % [text, _times])


func retell(shown: String) -> void:
	_label.text = shown
	_left = SECONDS


func _process(delta: float) -> void:
	_left -= delta
	modulate.a = clampf(_left / FADE, 0.0, 1.0)
	if _left <= 0.0:
		queue_free()
