class_name Gauge
extends Control
## Une jauge horizontale avec son nom : vie, faim, soif, endurance.

const SIZE := Vector2(180, 18)

var title := ""
var color := UiStyle.ACCENT
var value := 1.0:
	set(fraction):
		value = clampf(fraction, 0.0, 1.0)
		queue_redraw()


func _init(shown_title := "", shown_color := UiStyle.ACCENT) -> void:
	title = shown_title
	color = shown_color
	custom_minimum_size = SIZE
	mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	var area := Rect2(Vector2.ZERO, size)
	draw_style_box(UiStyle.box(UiStyle.SLOT, UiStyle.SLOT_EDGE, 4), area)
	var filled := Rect2(area.position + Vector2(2, 2), Vector2((area.size.x - 4) * value, area.size.y - 4))
	draw_rect(filled, Color(color, 0.85))
	draw_string(get_theme_default_font(), Vector2(6, size.y - 4), title, HORIZONTAL_ALIGNMENT_LEFT,
		-1, 12, UiStyle.TEXT)
