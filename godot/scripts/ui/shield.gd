class_name Shield
extends MarginContainer
## L'écusson de verre turquoise du bracelet : un corps à coins arrondis, étiré à son contenu,
## et une pointe qui descend vers la lentille (vers la barre d'outils).

const TIP_HEIGHT := 46.0
const TIP_WIDTH := 150.0
const RADIUS := 18
const PADDING := 22


func _init() -> void:
	add_theme_constant_override("margin_left", PADDING)
	add_theme_constant_override("margin_right", PADDING)
	add_theme_constant_override("margin_top", PADDING - 6)
	add_theme_constant_override("margin_bottom", int(TIP_HEIGHT) + 8)


func _draw() -> void:
	var body := Rect2(Vector2.ZERO, Vector2(size.x, size.y - TIP_HEIGHT))
	var style := UiStyle.box(UiStyle.GLASS, UiStyle.GLASS_EDGE, RADIUS, 2)
	style.corner_radius_bottom_left = 4
	style.corner_radius_bottom_right = 4
	style.shadow_color = Color(UiStyle.ACCENT, 0.18)
	style.shadow_size = 10
	draw_style_box(style, body)
	var mid := size.x / 2.0
	var tip := PackedVector2Array([
		Vector2(mid - TIP_WIDTH / 2.0, body.end.y - 2.0),
		Vector2(mid + TIP_WIDTH / 2.0, body.end.y - 2.0),
		Vector2(mid, size.y),
	])
	draw_colored_polygon(tip, UiStyle.GLASS)
	draw_line(tip[0], tip[2], UiStyle.GLASS_EDGE, 2.0, true)
	draw_line(tip[1], tip[2], UiStyle.GLASS_EDGE, 2.0, true)
	_draw_scanlines(body)


## Fines lignes de balayage : l'image est projetée, pas posée sur un écran.
func _draw_scanlines(body: Rect2) -> void:
	var y := body.position.y + RADIUS
	while y < body.end.y - 6.0:
		draw_line(Vector2(body.position.x + 8.0, y), Vector2(body.end.x - 8.0, y), Color(1, 1, 1, 0.025))
		y += 4.0
