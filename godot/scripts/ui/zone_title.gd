extends Control
## En haut à gauche : le nom de la zone, quand on y entre puis bracelet ouvert (Tab). En haut à droite : le but du moment.
## (référence : art/concepts/ambiances/zone-2-ville-engloutie.jpg)

const MARGIN := Vector2(30.0, 22.0)
const LISTEN_SECONDS := 0.5
const FADE_PER_SECOND := 1.6
const NAME_SECONDS := 5.0
const BOX := 17.0

## Provisoire : le but propre à chaque zone, sans suivi, en attendant les quêtes.
const GOALS := {
	"abri": "Rejoindre la ville engloutie",
	"ville": "Trouver la clé d'accès",
	"centrale": "Entrer dans la grande serre",
	"portes": "Trouver la clé de Porte",
	"coeur": "Atteindre le Cœur",
}

var _zone := {}
var _wanted := {}
var _shown := 0.0 # le but
var _named := 0.0 # le nom
var _name_left := 0.0
var _bracelet_shown := false
var _until_listen := 0.0

@onready var _bracelet: Control = $"../Bracelet"


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE


func _process(delta: float) -> void:
	visible = not Game.menu_open or _bracelet.visible
	_until_listen -= delta
	if _until_listen <= 0.0:
		_until_listen = LISTEN_SECONDS
		_wanted = Zones.at(Game.motion.get_feet_position())
	_name_left -= delta
	var here := _zone == _wanted
	var before := Vector2(_shown, _named)
	_shown = move_toward(_shown, 1.0 if here else 0.0, FADE_PER_SECOND * delta)
	_named = move_toward(_named, 1.0 if here and (_name_left > 0.0 or _bracelet.visible) else 0.0, FADE_PER_SECOND * delta)
	if not here and _shown == 0.0 and _named == 0.0:
		_zone = _wanted
		_name_left = NAME_SECONDS
	if before != Vector2(_shown, _named) or _bracelet.visible != _bracelet_shown:
		_bracelet_shown = _bracelet.visible
		queue_redraw()


func _draw() -> void:
	if _zone.is_empty():
		return
	_draw_name()
	if not _bracelet.visible: # il passerait dessous
		_draw_goal(GOALS.get(_zone.id, ""))


func _draw_name() -> void:
	_shaded(UiStyle.BOLD, MARGIN + Vector2(0, 36), _zone.name, 42)
	_shaded(UiStyle.PLAIN, MARGIN + Vector2(1, 64), "(%s)" % _zone.number, 21)


func _draw_goal(goal: String) -> void:
	if goal == "":
		return
	var wide := UiStyle.PLAIN.get_string_size(goal, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
	var panel := Rect2(size.x - wide - 92.0, MARGIN.y + 36.0, wide + 92.0, 38.0)
	draw_rect(panel, Color(UiStyle.SHADE, UiStyle.SHADE.a * _shown))
	var box := Rect2(panel.position + Vector2(16.0, (panel.size.y - BOX) / 2.0), Vector2(BOX, BOX))
	draw_rect(box, Color(UiStyle.GOAL, _shown), false, 2.5)
	draw_string(UiStyle.PLAIN, panel.position + Vector2(50.0, 26.0), goal, HORIZONTAL_ALIGNMENT_LEFT, -1, 21, Color(UiStyle.PAPER, _shown))


func _shaded(font: Font, at: Vector2, text: String, font_size: int) -> void:
	draw_string(font, at + Vector2(1.5, 2.0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(0, 0, 0, 0.45 * _named))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(UiStyle.PAPER, _named))
