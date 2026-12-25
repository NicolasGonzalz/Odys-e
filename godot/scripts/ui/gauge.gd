class_name Gauge
extends Control
## Une jauge de besoin vital : petite icône pleine (cœur, viande, goutte, éclair) et barre sombre
## à angles droits, bordée d'un filet clair. Elle pulse quand elle inquiète.

const SIZE := Vector2(214, 20)
const LOW := 0.25
const GROOVE := Color(0.07, 0.07, 0.07, 0.72)
const EDGE := Color(0.85, 0.87, 0.82, 0.42)

var icon_name := ""
var color := UiStyle.ACCENT
var bad_when_full := false # la toxine : c'est pleine qu'elle inquiète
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
	var texture := UiStyle.hud_icon(icon_name)
	if texture:
		draw_texture_rect(texture, Rect2(0.0, 0.0, size.y, size.y), false, color.lerp(Color.WHITE, 0.35 + 0.5 * alert))
	var bar := Rect2(size.y + 7.0, 0.0, size.x - size.y - 7.0, size.y)
	draw_rect(bar, GROOVE)
	var inner := bar.grow(-2.0)
	draw_rect(Rect2(inner.position, Vector2(inner.size.x * value, inner.size.y)), color.lerp(Color.WHITE, 0.4 * alert))
	draw_rect(bar, EDGE, false, 1.5)


## 0 en temps normal ; de 0 à 1, au rythme d'un battement, quand la jauge est basse.
func _alert_strength() -> float:
	if (value <= 1.0 - LOW) if bad_when_full else (value >= LOW):
		return 0.0
	return 0.5 + 0.5 * sin(Time.get_ticks_msec() / 150.0)
