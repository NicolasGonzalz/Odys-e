class_name Gauge
extends Control
## Une jauge de besoin vital : icône teintée dans sa case (cœur, viande, goutte, éclair), barre
## en segments et valeur. Elle pulse quand elle passe sous LOW.

const SIZE := Vector2(270, 36)
const SEGMENTS := 10
const LOW := 0.25

var icon_name := ""
var color := UiStyle.ACCENT
var value := 1.0:
	set(fraction):
		value = clampf(fraction, 0.0, 1.0)
		queue_redraw()


func _init(shown_icon := "", shown_color := UiStyle.ACCENT) -> void:
	icon_name = shown_icon
	color = shown_color
	custom_minimum_size = SIZE
	mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	var alert := _alert_strength()
	_draw_icon(Rect2(Vector2.ZERO, Vector2(size.y, size.y)), alert)
	_draw_bar(Rect2(Vector2(size.y + 8, 9), Vector2(size.x - size.y - 46, size.y - 18)))
	draw_string(get_theme_default_font(), Vector2(size.x - 32, size.y - 12), str(roundi(value * 100)),
		HORIZONTAL_ALIGNMENT_RIGHT, 32, 16, color.lerp(Color.WHITE, 0.65))


## 0 en temps normal ; de 0 à 1, au rythme d'un battement, quand la jauge est basse.
func _alert_strength() -> float:
	if value >= LOW:
		return 0.0
	return 0.5 + 0.5 * sin(Time.get_ticks_msec() / 150.0)


func _draw_icon(area: Rect2, alert: float) -> void:
	var edge := color.lerp(Color(1, 0.3, 0.3), alert)
	draw_style_box(UiStyle.box(Color(0.02, 0.10, 0.12, 0.85), edge, 7, 2), area)
	var texture := UiStyle.hud_icon(icon_name)
	if texture:
		draw_texture_rect(texture, area.grow(-6.0), false, color.lerp(Color.WHITE, 0.25 + 0.5 * alert))


func _draw_bar(area: Rect2) -> void:
	draw_style_box(UiStyle.box(Color(0.02, 0.10, 0.12, 0.75), Color(color, 0.45), 5), area)
	var inner := area.grow(-3.0)
	var gap := 2.0
	var width := (inner.size.x - gap * (SEGMENTS - 1)) / SEGMENTS
	for i in SEGMENTS:
		var fill := clampf(value * SEGMENTS - i, 0.0, 1.0)
		if fill <= 0.0:
			break
		var segment := Rect2(inner.position + Vector2(i * (width + gap), 0), Vector2(width * fill, inner.size.y))
		draw_rect(segment, color.darkened(0.25).lerp(color, float(i) / SEGMENTS))
