class_name FirstPersonArm
extends Node3D
## Le bras droit du survivant incarné, vu à la 1re personne (art/blender/modeles/personnages/).
## Le poing suit l'outil ; l'avant-bras relie le poignet à un coude hors champ.

const LOOKS := ["teo", "mara", "ilian", "nadia"]
const FIST_LIFT_M := 0.051 # du bas du modèle au point de prise
const FOREARM_LIFT_M := {"teo": 0.0806, "mara": 0.0892, "ilian": 0.0912, "nadia": 0.0803}
const WRIST := Vector3(0.024, -0.003, 0.092) # depuis le point de prise
const GRIP_LEAN_DEG := 26.0 # le manche se couche vers l'avant dans le poing
const ELBOW := Vector3(0.40, -0.56, 0.0) # par rapport à la caméra
const ELBOW_FOLLOW := 0.45

var _look := ""
var _fist: Node3D
var _forearm := Node3D.new()
var _rest := Vector3.ZERO


## `hand` : le nœud qui tient l'outil ; `rest` : sa place au repos.
func attach(hand: Node3D, rest: Vector3) -> void:
	_rest = rest
	_fist = Node3D.new()
	_fist.rotation_degrees.x = GRIP_LEAN_DEG
	hand.add_child(_fist)
	add_child(_forearm)


## Après avoir bougé la main.
func follow(hand: Node3D) -> void:
	_dress(_survivor_key())
	var wrist := hand.transform * (_fist.transform * WRIST)
	var elbow := ELBOW + (hand.position - _rest) * ELBOW_FOLLOW
	_forearm.position = wrist
	_forearm.basis = Basis.looking_at(wrist - elbow, Vector3.UP)


func _survivor_key() -> String:
	var mine := Game.session.get_my_survivor()
	var all := Game.catalog.get_survivors()
	var key: String = all[mine].key if mine >= 0 and mine < all.size() else ""
	return key if LOOKS.has(key) else LOOKS[0]


func _dress(look: String) -> void:
	if look == _look:
		return
	_look = look
	_replace(_fist, "personnages/main_" + look, FIST_LIFT_M)
	_replace(_forearm, "personnages/bras_" + look, FOREARM_LIFT_M[look])


func _replace(holder: Node3D, path: String, lift: float) -> void:
	for child in holder.get_children():
		child.queue_free()
	var model := Models.instantiate(path)
	if model == null:
		return
	model.position.y = -lift
	holder.add_child(model)
	for part: GeometryInstance3D in holder.find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
