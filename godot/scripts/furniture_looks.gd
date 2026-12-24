class_name FurnitureLooks
## Les meubles à fouiller : armoires à deux battants, rayons, caisses à couvercle. Le premier coup les
## ouvre ; vidés, ils restent ouverts, sans leur contenu.

const OPEN_DEG := 112.0
const OPEN_SECONDS := 0.55
const DOOR := "ressources/armoire_porte"
const DOOR_AT := Vector3(0.295, 0.09, 0.45) # gonds ; le battant opposé est en miroir
const LID := "ressources/caisse_couvercle"
const LID_CLOSED := Vector3(0.0, 0.62, 0.0)
const LID_OPEN := Vector3(0.05, 0.30, 0.62) # glissé derrière, appuyé contre la caisse
const LID_OPEN_DEG := Vector3(62.0, 0.0, 0.0)

## Forme -> [modèle garni, modèle vide, angle (°) qui tourne sa façade vers l'avant].
const MODELS := {
	"cabinet": ["ressources/armoire", "ressources/armoire_vide", 90.0],
	"shelf": ["ressources/rayon", "ressources/rayon_vide", 90.0],
	"crate": ["ressources/caisse_corps", "ressources/caisse_corps", 0.0],
}


static func has(shape: String) -> bool:
	return MODELS.has(shape)


static func build(shape: String, emptied: bool) -> Node3D:
	var look: Array = MODELS[shape]
	var model := Models.instantiate(look[1] if emptied else look[0])
	if model == null:
		return null
	var body := Node3D.new()
	var turned := Node3D.new()
	turned.name = "Turned"
	turned.rotation_degrees.y = look[2]
	turned.add_child(model)
	body.add_child(turned)
	if shape == "cabinet":
		_add_doors(turned, emptied)
	elif shape == "crate":
		_add_lid(turned, emptied)
	return body


## Ouvre le meuble (sans effet s'il l'est déjà, ou s'il n'a pas de porte).
static func open(body: Node3D) -> void:
	if body.has_meta("opened"):
		return
	body.set_meta("opened", true)
	for side: float in [-1.0, 1.0]:
		var door: Node3D = body.get_node_or_null("Turned/Door%d" % side)
		if door:
			_tween(door).tween_property(door, "rotation_degrees:y", _door_angle(side, true), OPEN_SECONDS)
	var lid: Node3D = body.get_node_or_null("Turned/Lid")
	if lid:
		var tween := _tween(lid).set_parallel()
		tween.tween_property(lid, "position", LID_OPEN, OPEN_SECONDS)
		tween.tween_property(lid, "rotation_degrees", LID_OPEN_DEG, OPEN_SECONDS)


static func _tween(node: Node3D) -> Tween:
	return node.create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


static func _door_angle(side: float, opened: bool) -> float:
	var closed := 0.0 if side > 0.0 else 180.0
	return closed - side * OPEN_DEG if opened else closed


static func _add_doors(turned: Node3D, opened: bool) -> void:
	for side: float in [-1.0, 1.0]:
		var door := Models.instantiate(DOOR)
		if door == null:
			return
		var hinge := Node3D.new()
		hinge.name = "Door%d" % side
		hinge.position = DOOR_AT * Vector3(1, 1, side)
		hinge.rotation_degrees.y = _door_angle(side, opened)
		hinge.add_child(door)
		turned.add_child(hinge)


static func _add_lid(turned: Node3D, opened: bool) -> void:
	var model := Models.instantiate(LID)
	if model == null:
		return
	var lid := Node3D.new()
	lid.name = "Lid"
	lid.position = LID_OPEN if opened else LID_CLOSED
	lid.rotation_degrees = LID_OPEN_DEG if opened else Vector3.ZERO
	lid.add_child(model)
	turned.add_child(lid)
