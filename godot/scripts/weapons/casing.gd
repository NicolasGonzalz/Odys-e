class_name Casing
extends Node3D
## Une douille ou une cartouche vide qui saute de l'arme, tournoie et tombe.

const LIFE := 0.9
const GRAVITY := 9.8

var _speed := Vector3.ZERO
var _spin := Vector3.ZERO
var _age := 0.0


## `at` et `speed` dans le repère de `weapon` ; la douille tombe ensuite dans le monde.
static func drop(weapon: Node3D, path: String, at: Vector3, speed: Vector3) -> void:
	var model := Models.instantiate(path)
	if model == null or not weapon.is_inside_tree():
		return
	var casing := Casing.new()
	casing.add_child(model)
	casing.top_level = true
	casing._speed = weapon.global_basis.orthonormalized() * speed
	casing._spin = Vector3(randf_range(-9.0, 9.0), randf_range(-9.0, 9.0), randf_range(-14.0, 14.0))
	weapon.add_child(casing)
	casing.global_transform = Transform3D(weapon.global_basis.orthonormalized(), weapon.global_transform * at)


func _process(delta: float) -> void:
	_age += delta
	_speed.y -= GRAVITY * delta
	global_position += _speed * delta
	rotation += _spin * delta
	if _age > LIFE:
		queue_free()
