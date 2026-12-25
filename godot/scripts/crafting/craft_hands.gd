class_name CraftHands
extends Node3D
## La fabrication vue à la 1re personne : les deux mains assemblent l'objet devant soi. À la main, elles nouent
## et ajustent ; à l'établi et à la forge, la droite tient un marteau. Le serveur dit quand ça commence.

const PIECE_AT := Vector3(0.0, -0.16, -0.60)
const RIGHT_AT := Vector3(0.085, -0.17, -0.58)
const HAMMER_AT := Vector3(0.18, -0.19, -0.46)
const LEFT_AT := Vector3(0.085, -0.18, -0.59) # vue en miroir : x vers la gauche
const CUPPED := Vector3(8.0, 20.0, 62.0) # paumes ouvertes, tournées vers l'ouvrage (°)
const HAMMER_SIZE := 0.8
const BELOW := Vector3(0.0, -0.60, 0.12)
const DONE_SECONDS := 0.55
## Le marteau, d'un impact (0) au suivant (1) : [instant, inclinaison (°, avant < 0)].
const HAMMER := [[0.0, -74.0], [0.12, -64.0], [0.62, 24.0], [0.78, 28.0], [1.0, -74.0]]

var _right := Node3D.new()
var _right_arm := FirstPersonArm.new()
var _left := Node3D.new()
var _left_arm := FirstPersonArm.new()
var _hammer: Node3D
var _piece: CraftPiece
var _style := {}
var _roasting := false # au-dessus du feu : on tient, on retourne
var _seconds := 0.0 # durée totale ; 0 : rien en cours
var _elapsed := 0.0
var _phase := 0.0
var _raised := 0.0 # 0 : hors de la vue, 1 : en place


func _ready() -> void:
	var mirror := Node3D.new()
	mirror.scale.x = -1.0
	add_child(mirror)
	for side: Array in [[self, _right, _right_arm, RIGHT_AT], [mirror, _left, _left_arm, LEFT_AT]]:
		side[0].add_child(side[1])
		side[0].add_child(side[2])
		side[2].attach(side[1], side[3])
	visible = false
	Game.session.craft_changed.connect(_on_craft)
	Game.session.player_died.connect(func(_left_bag: bool) -> void: _seconds = 0.0)


func is_busy() -> bool:
	return _seconds > 0.0


## `interrupted` : le joueur frappe avec son outil ; la fabrication continue, les mains reviennent après.
func animate(delta: float, interrupted: bool) -> void:
	_elapsed += delta
	if _seconds > 0.0 and _elapsed > _seconds + DONE_SECONDS:
		_seconds = 0.0
	var shown := _seconds > 0.0 and not interrupted
	_raised = move_toward(_raised, 1.0 if shown else 0.0, delta * 4.5)
	visible = _raised > 0.0
	if not visible:
		return
	if _elapsed < _seconds and shown:
		_beat(delta)
	var progress := clampf(_elapsed / _seconds, 0.0, 1.0) if _seconds > 0.0 else 1.0
	_piece.advance(delta, progress)
	_pose(progress)


func _on_craft(recipe_key: String, outcome: int, seconds: float) -> void:
	if outcome == OdysseeSession.CRAFT_DONE:
		_elapsed = maxf(_elapsed, _seconds)
	if outcome != OdysseeSession.CRAFT_STARTED:
		return
	var recipe := CraftStyle.recipe(recipe_key)
	_style = CraftStyle.for_recipe(recipe)
	_roasting = recipe.station == "campfire"
	_seconds = seconds
	_elapsed = 0.0
	_phase = 0.4
	if _piece:
		_piece.queue_free()
	_piece = CraftPiece.new(recipe)
	add_child(_piece)
	_take_hammer(_style.tool != "")


func _take_hammer(wanted: bool) -> void:
	if wanted and _hammer == null:
		_hammer = ToolGrip.hold("hammer", StationLooks.model_of("hammer"))
		_hammer.scale = Vector3.ONE * HAMMER_SIZE
		_right.add_child(_hammer)
	if _hammer:
		_hammer.visible = wanted
	_left_arm.shape(GripPose.PALM, Transform3D.IDENTITY)
	if wanted:
		_right_arm.shape(GripPose.FIST, GripPose.new().right)
	else:
		_right_arm.shape(GripPose.PALM, Transform3D.IDENTITY)


## Avance le geste ; à chaque impact, le bruit, les éclats, et l'ouvrage prend forme.
func _beat(delta: float) -> void:
	_phase += delta / float(_style.period)
	if _phase < 1.0:
		return
	_phase = fmod(_phase, 1.0)
	_piece.strike()
	Sounds.play_self(_style.sound, _style.db)
	Burst.spawn(get_tree().current_scene, _style.burst, _piece.global_position, Vector3.UP, 0.05, _style.amount * 0.6)


func _pose(progress: float) -> void:
	var away := BELOW * (1.0 - smoothstep(0.0, 1.0, _raised))
	var finished := smoothstep(0.0, 1.0, (_elapsed - _seconds) / DONE_SECONDS) if progress >= 1.0 else 0.0
	_piece.position = PIECE_AT + away + Vector3(0.0, 0.07 * sin(finished * PI), 0.0)
	if _style.tool != "":
		_hammering(away)
	elif _roasting:
		_turning(away)
	else:
		_tying(away)
	_right_arm.follow(_right)
	_left_arm.follow(_left)


func _hammering(away: Vector3) -> void:
	var angle := _hammer_angle()
	_right.position = HAMMER_AT + away + Vector3(0.0, 0.05 * smoothstep(-74.0, 28.0, angle), 0.0)
	_right.basis = Basis(Vector3.UP, deg_to_rad(24.0)) * Basis(Vector3.RIGHT, deg_to_rad(angle))
	_left.position = LEFT_AT + away
	_left.rotation_degrees = CUPPED
	_piece.rotation_degrees = Vector3(-8.0, 90.0, 0.0)


## Les mains tournent l'une autour de l'autre, comme pour nouer un lien, et l'objet pivote avec.
func _tying(away: Vector3) -> void:
	var turn := _phase * TAU
	_right.position = RIGHT_AT + away + Vector3(0.012 - 0.012 * cos(turn), 0.030 * sin(turn), -0.02 * cos(turn))
	_right.rotation_degrees = CUPPED + Vector3(12.0 * sin(turn), 0.0, 14.0 * cos(turn))
	_left.position = LEFT_AT + away + Vector3(0.012 * cos(turn), 0.018 * sin(turn + PI), 0.0)
	_left.rotation_degrees = CUPPED + Vector3(7.0 * sin(turn + PI), 0.0, 0.0)
	_piece.rotation_degrees = Vector3(6.0 * sin(turn), 90.0 + 12.0 * cos(turn), 10.0 * sin(turn))


## Au-dessus du feu : les deux mains tiennent l'aliment et le retournent lentement.
func _turning(away: Vector3) -> void:
	var turn := _elapsed * 1.3
	var dip := Vector3(0.0, 0.012 * sin(turn * 1.7), 0.0)
	_right.position = RIGHT_AT + away + dip
	_right.rotation_degrees = CUPPED + Vector3(9.0 * sin(turn), 0.0, 6.0 * sin(turn))
	_left.position = LEFT_AT + away + dip
	_left.rotation_degrees = CUPPED + Vector3(9.0 * sin(turn), 0.0, 0.0)
	_piece.position += dip
	_piece.rotation_degrees = Vector3(38.0 * sin(turn), 90.0, 0.0)


func _hammer_angle() -> float:
	for i in range(1, HAMMER.size()):
		if _phase <= HAMMER[i][0]:
			var t: float = (_phase - HAMMER[i - 1][0]) / (HAMMER[i][0] - HAMMER[i - 1][0])
			t = t * t if i == HAMMER.size() - 1 else smoothstep(0.0, 1.0, t) # le coup accélère
			return lerpf(HAMMER[i - 1][1], HAMMER[i][1], t)
	return HAMMER[0][1]
