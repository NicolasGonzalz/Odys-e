class_name Footsteps
extends RefCounted
## Les pas d'un joueur : un son à chaque pied posé, selon le sol, l'allure et la réception d'un saut.

const REACH_M := 32.0
const MIN_SPEED := 0.6
const FALL_SECONDS := 0.45 # en l'air plus longtemps : la réception s'entend
const ON_FLOOR_M := 0.12 # posé plus haut que le relief : un plancher, une dalle, un toit

var _mine: bool
var _left_down := false
var _air := 0.0


## `mine` : les pas du joueur local, entendus « dans la tête ».
func _init(mine := false) -> void:
	_mine = mine


## `phase` : avancement de la foulée (SurvivorGait.phase), pied droit posé à 0, gauche à 0,5.
func follow(world: Node3D, delta: float, phase: float, speed: float, grounded: bool, crouched: bool, feet: Vector3) -> void:
	if not grounded:
		_air += delta
		return
	if _air > FALL_SECONDS:
		_play(world, "atterrit", feet, -4.0)
	if _air > FALL_SECONDS * 0.5:
		_play(world, "pas_" + matter_under(feet), feet, -2.0)
	_air = 0.0
	var left_down := phase >= 0.5
	if left_down != _left_down and speed > MIN_SPEED:
		_play(world, "pas_" + matter_under(feet), feet, _loudness(speed, crouched))
	_left_down = left_down


static func _loudness(speed: float, crouched: bool) -> float:
	return -17.0 if crouched else lerpf(-9.0, -3.0, clampf((speed - 3.0) / 3.0, 0.0, 1.0))


## Sur quoi il marche : eau, neige, bois, pierre, terre ou herbe.
static func matter_under(feet: Vector3) -> String:
	if feet.y < -0.05:
		return "eau"
	if Places.on_ice(feet):
		return "neige"
	var ground := GroundColors.shared()
	if ground == null:
		return "terre"
	var relief := Game.world.ground_below_without_decor(feet + Vector3.UP * 0.3)
	if feet.y > relief + ON_FLOOR_M or Places.roof_over(feet):
		return "bois" if Places.is_wooden(feet) else "pierre"
	return ground.matter(feet.x, feet.z)


func _play(world: Node3D, name: String, feet: Vector3, db: float) -> void:
	if _mine:
		Sounds.play_self(name, db - 5.0)
	else:
		Sounds.play_at(world, name, feet, REACH_M, db + 3.0)
