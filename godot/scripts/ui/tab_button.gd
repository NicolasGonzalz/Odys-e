class_name TabButton
extends Control
## Un onglet du bracelet : son icône, et son nom souligné quand il est ouvert.

signal pressed(index: int)

var index := 0
var title := ""
var icon_name := ""
var accent := UiStyle.ACCENT
var active := false:
	set(value):
		active = value
		custom_minimum_size.x = 150.0 if active else 56.0
		queue_redraw()


func _init(shown_index := 0, shown_title := "", shown_icon := "") -> void:
	index = shown_index
	title = shown_title
	icon_name = shown_icon
	tooltip_text = shown_title
	custom_minimum_size = Vector2(56, 52)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Sounds.play_ui("onglet")
		pressed.emit(index)
		accept_event()


func _draw() -> void:
	var texture := UiStyle.icon(icon_name)
	var icon_area := Rect2(Vector2(8, 6), Vector2(38, 38))
	if texture:
		draw_texture_rect(texture, icon_area, false, Color(1, 1, 1, 1.0 if active else 0.55))
	if not active:
		return
	draw_string(get_theme_default_font(), Vector2(52, 32), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 17,
		UiStyle.TEXT)
	draw_line(Vector2(6, size.y - 2), Vector2(size.x - 6, size.y - 2), accent, 3.0)
