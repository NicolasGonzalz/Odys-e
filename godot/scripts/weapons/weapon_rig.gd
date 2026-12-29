class_name WeaponRig
extends Node3D
## Une arme à distance avec ses pièces mobiles : barillet qui bascule, pompe qui coulisse, corde qui se tend, flèche en
## place. Même repère que le modèle entier (canon vers +X, pivot au pied) : ToolGrip et GripPose la tiennent pareil.

const BODIES := {
	"pistol": "armes/pistolet_carcasse", "shotgun": "armes/fusil_sans_pompe",
	"crossbow": "armes/arbalete_sans_corde", "bow": "armes/arc",
}
const DRUM_AT := Vector3(-0.0787, 0.1023, 0.0)
const DRUM_HINGE_M := 0.034 # la charnière, sous l'axe du barillet
const DRUM_OPEN_DEG := -82.0 # vers la gauche du tireur
const PUMP_AT := Vector3(0.1847, 0.085, 0.0)
const PUMP_TRAVEL_M := 0.085
const SHELL_PORT := Vector3(-0.035, 0.066, 0.0) # sous le boîtier
const EJECTION_AT := Vector3(-0.045, 0.115, 0.022)
## Arbalète : bouts de l'arc, corde détendue, corde retenue par la noix.
const TIPS := [Vector3(0.2535, 0.137, 0.33), Vector3(0.2535, 0.137, -0.33)]
const STRING_LOOSE := Vector3(0.262, 0.163, 0.0)
const STRING_DRAWN := Vector3(-0.1085, 0.166, 0.0)
const STRING_COLOR := Color(0.80, 0.72, 0.55)
const STRING_RADIUS_M := 0.0024
## Milieu de la flèche en place (55 cm, pointe vers +X).
const ARROW_AT := {"crossbow": Vector3(0.166, 0.168, 0.0), "bow": Vector3(0.165, 0.722, 0.022)}

var drum := 0.0 # 0 : fermé, 1 : basculé
var pump := 0.0 # 0 : devant, 1 : tirée
var drawn := 1.0 # 0 : corde détendue, 1 : retenue
var arrow := true

var _key := ""
var _drum: Node3D
var _pump: Node3D
var _string: Array[MeshInstance3D] = []
var _arrow: Node3D


## L'arme montée, ou null si cet objet n'a pas de pièce mobile (ou si un modèle manque).
static func create(key: String) -> WeaponRig:
	var body := Models.instantiate(BODIES[key]) if BODIES.has(key) else null
	if body == null:
		return null
	var rig := WeaponRig.new()
	rig._key = key
	rig.add_child(body)
	return rig


## Les pièces s'ajoutent une fois l'arme en main : la prise se mesure sur le corps seul.
func _ready() -> void:
	match _key:
		"pistol":
			_drum = _part("armes/barillet", DRUM_AT + Vector3.DOWN * DRUM_HINGE_M, Vector3.UP * DRUM_HINGE_M)
		"shotgun":
			_pump = _part("armes/pompe", PUMP_AT, Vector3.ZERO)
		"crossbow":
			_string = [_strand(), _strand()]
	if ARROW_AT.has(_key):
		_arrow = _part("armes/fleche", ARROW_AT[_key], Vector3.ZERO)
	for part: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	show_parts()


## Met les pièces à la place que disent `drum`, `pump`, `drawn` et `arrow`.
func show_parts() -> void:
	if _drum:
		_drum.rotation_degrees.x = DRUM_OPEN_DEG * drum
	if _pump:
		_pump.position.x = PUMP_AT.x - PUMP_TRAVEL_M * pump
	if _arrow:
		_arrow.visible = arrow
	for i in _string.size():
		_stretch(_string[i], TIPS[i], string_at())


func string_at() -> Vector3:
	return STRING_LOOSE.lerp(STRING_DRAWN, drawn)


## Un point de l'arme où la main gauche travaille (voir ReloadMoves.left), dans le repère du modèle.
func anchor(name: String) -> Vector3:
	match name:
		"drum": # l'arrière du barillet, où qu'il soit
			return _drum.transform * Vector3(-0.025, DRUM_HINGE_M, 0.0)
		"port":
			return SHELL_PORT
		"rail":
			return ARROW_AT[_key]
	return string_at()


## Les six douilles tombent du barillet ouvert.
func drop_casings() -> void:
	for i in 6:
		var out := Vector3(-0.25 - randf() * 0.2, randf_range(-0.2, 0.1), randf_range(-0.12, 0.12))
		Casing.drop(self, "munitions/balle", anchor("drum"), out)


## La cartouche tirée saute par la fenêtre, à droite.
func eject_shell() -> void:
	Casing.drop(self, "munitions/cartouche", EJECTION_AT, Vector3(-0.3, 1.3, 1.5))


## Un modèle centré sur `inner`, dans un nœud posé en `at`.
func _part(path: String, at: Vector3, inner: Vector3) -> Node3D:
	var holder := Node3D.new()
	holder.position = at
	add_child(holder)
	var model := Models.instantiate(path)
	if model:
		holder.add_child(model)
		model.position = inner - ToolGrip.bounds(model).get_center()
	return holder


func _strand() -> MeshInstance3D:
	var strand := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = STRING_RADIUS_M
	mesh.bottom_radius = STRING_RADIUS_M
	mesh.height = 1.0
	mesh.radial_segments = 5
	strand.mesh = mesh
	var material := StandardMaterial3D.new()
	material.albedo_color = STRING_COLOR
	strand.material_override = material
	add_child(strand)
	return strand


func _stretch(strand: MeshInstance3D, from: Vector3, to: Vector3) -> void:
	var along := to - from
	var side := along.cross(Vector3.UP).normalized()
	strand.transform = Transform3D(Basis(side, along, side.cross(along).normalized()), (from + to) / 2.0)
