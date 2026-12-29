class_name Timeline
extends Control
## La frise du bracelet (docs/BRACELET.md § 4) : de 2071 à 2074, un point par indice lu à sa
## date. Les périodes sans point sont les trous de l'histoire qu'il reste à combler.

const FIRST_YEAR := 2071
const LAST_YEAR := 2074

var dates: PackedStringArray = []:
	set(value):
		dates = value
		queue_redraw()
var accent := UiStyle.ACCENT


func _init() -> void:
	custom_minimum_size = Vector2(680, 54)
	mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	var left := 20.0
	var right := size.x - 20.0
	var y := 22.0
	draw_line(Vector2(left, y), Vector2(right, y), UiStyle.DIM, 2.0)
	for year in range(FIRST_YEAR, LAST_YEAR + 2):
		var x := _x_of(year * 12.0, left, right)
		draw_line(Vector2(x, y - 6), Vector2(x, y + 6), UiStyle.DIM, 1.0)
		if year <= LAST_YEAR:
			draw_string(get_theme_default_font(), Vector2(x + 4, y + 26), str(year),
				HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UiStyle.DIM)
	for date in dates:
		var month := _month_of(date)
		if month >= 0.0:
			draw_circle(Vector2(_x_of(month, left, right), y), 5.0, accent)


func _x_of(month: float, left: float, right: float) -> float:
	var span := (LAST_YEAR + 1 - FIRST_YEAR) * 12.0
	return left + (right - left) * clampf((month - FIRST_YEAR * 12.0) / span, 0.0, 1.0)


## « 2073 », « 2073-10 » ou « 2074-10-17 » → mois depuis l'an 0 (milieu de la période).
static func _month_of(date: String) -> float:
	var parts := date.split("-")
	if parts.is_empty() or not parts[0].is_valid_int():
		return -1.0
	var month := int(parts[0]) * 12.0
	if parts.size() >= 2 and parts[1].is_valid_int():
		month += int(parts[1]) - 1 + (int(parts[2]) / 31.0 if parts.size() >= 3 else 0.5)
	else:
		month += 6.0
	return month
