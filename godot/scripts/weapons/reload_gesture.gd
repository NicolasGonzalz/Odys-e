class_name ReloadGesture
extends RefCounted
## Joue un geste de ReloadMoves : où vont l'arme et la main gauche, ce qu'elle porte, les pièces qui bougent, les bruits.

var _move := {}
var _seconds := 1.0
var _elapsed := 0.0
var _cargo: Node3D
var _cargo_path := ""


func start(move: Dictionary, seconds: float, delay := 0.0) -> void:
	_move = move
	_seconds = seconds
	_elapsed = -delay


func stop() -> void:
	_move = {}
	_carry(null, "", Vector3.ZERO)


## Vrai tant que les mains suivent le geste.
func is_playing() -> bool:
	return not _move.is_empty() and _elapsed >= 0.0


## Vrai quand le geste vient de finir.
func advance(delta: float, rig: WeaponRig) -> bool:
	if _move.is_empty():
		return false
	var before := _elapsed / _seconds
	_elapsed += delta
	var now := _elapsed / _seconds
	for sound: Array in _between(_move.sounds, before, now):
		Sounds.play_self(sound[1])
	for event: Array in _between(_move.events, before, now):
		rig.call(event[1])
	for part: String in _move.parts:
		_set_part(rig, part, _value(_move.parts[part], now))
	if now >= 1.0:
		stop()
	return now >= 1.0


## Déplacement et rotation de l'arme, à ajouter à sa pose.
func gun() -> Transform3D:
	if not is_playing():
		return Transform3D.IDENTITY
	return Transform3D(_turn(_value(_move.gun, _now(), 2)), _value(_move.gun, _now(), 1))


## La main gauche, dans la vue en miroir. `rest` : sa place sur l'arme ; `point_at` : repère de l'arme -> place dans cette vue.
func left(rest: Transform3D, point_at: Callable) -> Transform3D:
	var keys := []
	for key: Array in _move.left:
		var place := rest
		if key[1] == ReloadMoves.POCKET:
			place = Transform3D(Basis.IDENTITY, ReloadMoves.POCKET_AT)
		elif key[1] != ReloadMoves.REST:
			place = Transform3D(_turn(key[3]), point_at.call(key[1]) + key[2])
		keys.append([key[0], place])
	return _blend(keys, _now())


## Habille la main gauche pour cet instant : poing ou paume, et ce qu'elle porte.
func dress(arm: FirstPersonArm, hand: Node3D) -> void:
	for hold: Array in _move.holds:
		if _now() <= hold[0]:
			var fist: bool = ReloadMoves.FISTS.has(hold[1])
			var turned: Basis = ReloadMoves.FISTS[hold[1]] if fist else Basis.IDENTITY
			arm.shape(GripPose.FIST if fist else hold[1], Transform3D(turned, Vector3.ZERO))
			_carry(hand, hold[2], hold[3])
			return


func _now() -> float:
	return clampf(_elapsed / _seconds, 0.0, 1.0)


func _set_part(rig: WeaponRig, part: String, value: float) -> void:
	if part == "arrow":
		rig.arrow = value >= 1.0
	else:
		rig.set(part, value)


func _carry(hand: Node3D, path: String, at: Vector3) -> void:
	if path != _cargo_path:
		_cargo_path = path
		if is_instance_valid(_cargo):
			_cargo.queue_free()
		_cargo = _load(hand, path) if path != "" else null
	if _cargo:
		_cargo.position = at


## Couché, pointe devant (les munitions sont modélisées le long de +X).
func _load(hand: Node3D, path: String) -> Node3D:
	var holder := Node3D.new()
	var model := Models.instantiate(path)
	if model:
		model.position = -ToolGrip.bounds(model).get_center()
		var turned := Node3D.new()
		turned.rotation_degrees.y = 90.0
		turned.add_child(model)
		holder.add_child(turned)
	for part: GeometryInstance3D in holder.find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hand.add_child(holder)
	return holder


static func _turn(degrees: Vector3) -> Basis:
	return Basis.from_euler(degrees * PI / 180.0)


static func _between(marks: Array, before: float, now: float) -> Array:
	return marks.filter(func(mark: Array) -> bool: return mark[0] > before and mark[0] <= now)


## Valeur de la colonne `column` à l'instant `t`, adoucie entre deux clés.
static func _value(keys: Array, t: float, column := 1) -> Variant:
	for i in range(1, keys.size()):
		if t < keys[i][0]:
			return lerp(keys[i - 1][column], keys[i][column], _ease(keys, i, t))
	return keys[-1][column]


static func _blend(keys: Array, t: float) -> Transform3D:
	for i in range(1, keys.size()):
		if t < keys[i][0]:
			return keys[i - 1][1].interpolate_with(keys[i][1], _ease(keys, i, t))
	return keys[-1][1]


static func _ease(keys: Array, i: int, t: float) -> float:
	return smoothstep(keys[i - 1][0], keys[i][0], t)
