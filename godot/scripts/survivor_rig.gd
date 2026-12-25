class_name SurvivorRig
extends RefCounted
## Les os d'un survivant (art/blender/lowpoly/figure/rig.py), pilotés dans les axes du corps :
## x côté droit, y haut, -z devant. Les jambes se posent par cinématique inverse : on donne la cheville.

const SIDES := {"r": 1.0, "l": -1.0}

var skeleton: Skeleton3D
var _hip_width := 0.09
var _thigh := 0.36
var _shin := 0.40


func _init(from: Skeleton3D) -> void:
	skeleton = from
	var hip := _rest("thigh_r").origin
	var knee := _rest("shin_r").origin
	_hip_width = hip.x
	_thigh = hip.distance_to(knee)
	_shin = knee.distance_to(_rest("foot_r").origin)


func ankle_rest(side: String) -> Vector3:
	return _rest("foot_" + side).origin


## Tourne un os (°) depuis sa pose de repos ; +x lance vers l'avant un membre qui pend.
func turn(bone_name: String, degrees: Vector3) -> void:
	var bone := skeleton.find_bone(bone_name)
	if bone < 0:
		return
	var rest := skeleton.get_bone_global_rest(bone).basis.orthonormalized()
	var local := rest.inverse() * Basis.from_euler(degrees * PI / 180.0) * rest
	skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_rest(bone).basis.get_rotation_quaternion() * local.get_rotation_quaternion())


## Glisse de la pose actuelle vers cette rotation (°), selon `weight` (0 à 1).
func blend(bone_name: String, degrees: Vector3, weight: float) -> void:
	var bone := skeleton.find_bone(bone_name)
	if bone < 0:
		return
	var before := skeleton.get_bone_pose_rotation(bone)
	turn(bone_name, degrees)
	skeleton.set_bone_pose_rotation(bone, before.slerp(skeleton.get_bone_pose_rotation(bone), weight))


func move_hips(offset: Vector3) -> void:
	var hips := skeleton.find_bone("hips")
	skeleton.set_bone_pose_position(hips, skeleton.get_bone_rest(hips).origin + offset)


## Amène la cheville en `ankle` (repère du corps), genou vers l'avant ; `pitch` (°) : pointe du pied vers le haut.
func place_foot(side: String, ankle: Vector3, pitch: float) -> void:
	var hips := skeleton.get_bone_global_pose(skeleton.find_bone("hips"))
	var hip := hips * (_rest("hips").affine_inverse() * _rest("thigh_" + side).origin)
	var reach := ankle - hip
	var length := clampf(reach.length(), absf(_thigh - _shin) + 0.05, (_thigh + _shin) * 0.998)
	var down := reach.normalized()
	var ahead := (Vector3.FORWARD - down * Vector3.FORWARD.dot(down)).normalized()
	var angle := acos(clampf((_thigh * _thigh + length * length - _shin * _shin) / (2.0 * _thigh * length), -1.0, 1.0))
	var knee := hip + (down * cos(angle) + ahead * sin(angle)) * _thigh
	_aim("thigh_" + side, "shin_" + side, knee - hip)
	_aim("shin_" + side, "foot_" + side, hip + down * length - knee)
	_orient("foot_" + side, Basis(Vector3.RIGHT, deg_to_rad(pitch)))


func _aim(bone_name: String, next: String, direction: Vector3) -> void:
	var rest := (_rest(next).origin - _rest(bone_name).origin).normalized()
	_orient(bone_name, _frame(direction.normalized()) * _frame(rest).inverse())


func _frame(down: Vector3) -> Basis:
	var ahead := (Vector3.FORWARD - down * Vector3.FORWARD.dot(down)).normalized()
	return Basis(down.cross(ahead), down, ahead)


## Donne à un os l'orientation `turned` × repos, dans le repère du corps.
func _orient(bone_name: String, turned: Basis) -> void:
	var bone := skeleton.find_bone(bone_name)
	var parent := skeleton.get_bone_global_pose(skeleton.get_bone_parent(bone)).basis.orthonormalized()
	var wanted := turned * _rest(bone_name).basis.orthonormalized()
	skeleton.set_bone_pose_rotation(bone, (parent.inverse() * wanted).get_rotation_quaternion())


func _rest(bone_name: String) -> Transform3D:
	return skeleton.get_bone_global_rest(skeleton.find_bone(bone_name))
