extends Node
## Ce que le joueur entend de son propre corps : ses pas, son souffle après l'effort, son cœur
## quand la vie est basse, les coups reçus.

const LOW_HEALTH := 0.25
const HIT_AT_ONCE := 0.04 # la faim fait baisser la vie par gouttes : seul un vrai coup s'entend
const TIRED := 0.3
const RESTED := 0.6
const TELEPORT_SPEED := 14.0

var _steps := Footsteps.new(true)
var _gait := SurvivorGait.new()
var _before := Vector3.INF
var _health := -1.0
var _panting := false
var _until_breath := 0.0
var _until_beat := 0.0


func _process(delta: float) -> void:
	_walk(delta)
	_breathe(delta)
	_feel_health(delta)


func _walk(delta: float) -> void:
	var feet := Game.motion.get_feet_position()
	var speed := Vector2(feet.x - _before.x, feet.z - _before.z).length() / maxf(delta, 0.001) if _before != Vector3.INF else 0.0
	_before = feet
	if speed > TELEPORT_SPEED:
		return
	_gait.advance(delta, speed)
	_steps.follow(null, delta, _gait.phase, speed, Game.motion.is_grounded(), Game.motion.is_crouched(), feet)


func _breathe(delta: float) -> void:
	var stamina := Game.motion.get_stamina()
	_panting = Game.motion.is_exhausted() or stamina < (RESTED if _panting else TIRED)
	_until_breath -= delta
	if _panting and _until_breath <= 0.0:
		_until_breath = lerpf(1.25, 1.9, stamina)
		Sounds.play_self("souffle", lerpf(-5.0, -13.0, stamina / RESTED))


func _feel_health(delta: float) -> void:
	var health: float = Game.connection.get_vitals().health
	if _health >= 0.0 and health < _health - HIT_AT_ONCE and health > 0.0:
		Sounds.play_self("blesse")
	_health = health
	_until_beat -= delta
	if health > 0.0 and health < LOW_HEALTH and _until_beat <= 0.0:
		_until_beat = lerpf(0.65, 1.1, health / LOW_HEALTH)
		Sounds.play_self("coeur", lerpf(0.0, -8.0, health / LOW_HEALTH))
