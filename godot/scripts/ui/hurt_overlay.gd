extends Control
## Un coup reçu : les bords de l'écran rougissent, un arc montre d'où il vient, la vue tremble.

const FADE_SECONDS := 0.9
const FULL_AT := 45.0 # PV perdus d'un coup pour l'effet le plus fort
const EDGE := Color(0.75, 0.05, 0.02)
const ARC_RADIUS := 130.0

var _pain := 0.0
var _from := 0.0 # cap de l'attaquant


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	Game.session.player_hurt.connect(_on_hurt)


func _process(delta: float) -> void:
	if _pain > 0.0:
		_pain = maxf(0.0, _pain - delta / FADE_SECONDS)
		queue_redraw()


func _draw() -> void:
	if _pain <= 0.0:
		return
	var depth := size.y * 0.22
	var red := Color(EDGE, 0.6 * _pain)
	var clear := Color(EDGE, 0.0)
	var a := Vector2.ZERO
	var b := Vector2(size.x, 0)
	var c := size
	var d := Vector2(0, size.y)
	var inner := [Vector2(depth, depth), Vector2(size.x - depth, depth), size - Vector2(depth, depth), Vector2(depth, size.y - depth)]
	for side: Array in [[a, b, inner[1], inner[0]], [b, c, inner[2], inner[1]], [c, d, inner[3], inner[2]], [d, a, inner[0], inner[3]]]:
		draw_polygon(PackedVector2Array(side), PackedColorArray([red, red, clear, clear]))
	_draw_direction()


## En haut de l'arc : devant soi. L'angle tourne avec la vue.
func _draw_direction() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var angle := camera.global_rotation.y - _from - PI / 2.0
	draw_arc(size / 2.0, ARC_RADIUS, angle - 0.35, angle + 0.35, 16, Color(1.0, 0.25, 0.15, 0.9 * _pain), 6.0, true)


func _on_hurt(damage: int, from: float) -> void:
	_pain = clampf(_pain + damage / FULL_AT, 0.25, 1.0)
	_from = from
	Game.shake.emit(Game.motion.get_feet_position(), clampf(damage / 40.0, 0.2, 1.2))
