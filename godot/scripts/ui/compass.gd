extends Control
## La boussole du bracelet (docs/GAMEPLAY.md § 4) : en haut de l'écran, une flèche vers le lieu choisi sur la grande
## carte et sa distance ; sans lieu choisi, le but du moment (QuestGoal). Annonce aussi les lieux qu'on découvre.

const LISTEN_SECONDS := 1.0
const ARRIVED_M := 30.0
const NEAR_M := 6.0 # le but se voit : plus besoin de flèche
const FROM_TOP := 46.0

var _seen := {}
var _listened := false
var _until_listen := 0.0
var _goal := {}


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	PlacesKnown.target = ""


func _process(delta: float) -> void:
	_until_listen -= delta
	if _until_listen <= 0.0 and Game.connection.get_state() == OdysseeConnection.CONNECTED:
		_until_listen = LISTEN_SECONDS
		_discover()
		var feet := Game.motion.get_feet_position()
		_goal = QuestGoal.now(feet, Zones.at(feet).get("id", ""))
	if PlacesKnown.target != "" and _away() < ARRIVED_M:
		Game.notify("Arrivé : %s" % PlacesKnown.name_of(PlacesKnown.target))
		PlacesKnown.target = ""
	queue_redraw()


## La première fois, on apprend en silence ce qu'on savait déjà.
func _discover() -> void:
	for place in PlacesKnown.seen():
		if not _seen.has(place.id):
			_seen[place.id] = true
			if _listened:
				Game.notify("Lieu découvert : %s" % PlacesKnown.name_of(place.id), "carte")
	_listened = _listened or Game.session.get_my_survivor() >= 0


func _away() -> float:
	return _flat(_place() - Game.motion.get_feet_position())


## Le lieu choisi, sinon celui du but ; Vector3.INF : rien à montrer.
func _place() -> Vector3:
	return PlacesKnown.position_of(PlacesKnown.target) if PlacesKnown.target != "" else _goal.get("place", Vector3.INF)


static func _flat(away: Vector3) -> float:
	return Vector2(away.x, away.z).length()


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if Game.menu_open or camera == null or not _place().is_finite() or _away() < NEAR_M:
		return
	var there := _place() - Game.motion.get_feet_position()
	var text := "%s   %s" % [PlacesKnown.name_of(PlacesKnown.target) if PlacesKnown.target != "" else _goal.name, _distance(_away())]
	var wide := UiStyle.PLAIN.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 62.0
	var panel := Rect2((size.x - wide) / 2.0, FROM_TOP, wide, 36.0)
	draw_rect(panel, UiStyle.SHADE)
	_draw_arrow(panel.position + Vector2(24.0, 18.0), atan2(there.x, -there.z) + camera.global_rotation.y)
	draw_string(UiStyle.PLAIN, panel.position + Vector2(46.0, 25.0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, UiStyle.PAPER)


## `turn` : 0 devant soi, vers la droite ensuite.
func _draw_arrow(at: Vector2, turn: float) -> void:
	var points := PackedVector2Array()
	for point: Vector2 in [Vector2(0, -12), Vector2(8, 9), Vector2(0, 4), Vector2(-8, 9)]:
		points.append(at + point.rotated(turn))
	draw_colored_polygon(points, UiStyle.GOAL)


func _distance(meters: float) -> String:
	return "%d m" % (roundi(meters / 10.0) * 10) if meters < 1000.0 else "%.1f km" % (meters / 1000.0)
