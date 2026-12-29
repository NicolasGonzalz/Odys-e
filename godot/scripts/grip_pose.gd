class_name GripPose
## Comment on tient chaque objet, vu à la 1re personne : où va la main, quelle main (poing ou paume ouverte), où
## est l'objet dedans, et la main gauche s'il en faut deux.
##
## Tout est donné dans le repère de la main droite : l'objet à l'origine, -Z devant, +Y en haut. La main
## gauche est la droite vue dans un miroir : sa place s'écrit donc en miroir (x vers la gauche).

const FIST := "main"
const PALM := "paume"
const FREE := "libre"

## Armes à crosse, en taille réelle, canon devant. `grip` : la prise sur le modèle (canon vers +X).
const GUNS := {
	"pistol": {"grip": Vector3(-0.140, 0.055, 0.0), "at": Vector3(0.17, -0.20, -0.46), "fist": -14.0},
	"shotgun": {"grip": Vector3(-0.240, 0.082, 0.0), "at": Vector3(0.17, -0.21, -0.34), "fist": -48.0, "fore": Vector3(0.14, 0.058, 0.0)},
	"crossbow": {"grip": Vector3(-0.250, 0.092, 0.0), "at": Vector3(0.15, -0.23, -0.34), "fist": -48.0, "fore": Vector3(0.05, 0.106, 0.0)},
}
## Tiges couchées dans leur modèle : on les empoigne debout. Clé -> [part de la longueur sous le poing, bascule (°)].
const RODS := {"stick": [0.32, 0.0], "arrow": [0.62, 0.0], "feather": [0.22, 0.0], "lamp": [0.35, -78.0]}
## À deux mains, devant soi : clé -> plus grande dimension (m).
const BIG := {
	"wood_log": 0.42, "plank": 0.46, "binoculars": 0.17, "workbench": 0.40, "forge": 0.40, "cartography_table": 0.40,
	"campfire": 0.38, "chest": 0.38, "metal_chest": 0.38, "sleeping_bag": 0.46, "terminal": 0.40, "backpack": 0.36, "hide": 0.42, "map": 0.34,
}
## Ceux qu'on tourne : clé -> [cap de l'objet (°), bascule vers les yeux (°)].
const BIG_TURNS := {"binoculars": [90.0, 10.0], "map": [0.0, 46.0]}
## À plat dans la main, tournés vers les yeux.
const SHEETS := {"journal": 0.24, "gps": 0.20}
const IN_PALM_M := 0.17 # le reste tient dans une paume

## La main gauche libre, quand l'outil n'en prend qu'une : à demi ouverte, dos vers le haut (vue en miroir).
const FREE_AT := Vector3(0.20, -0.235, -0.44)
const FREE_TURN := Vector3(26.0, 20.0, 12.0)

const HANDLE_AT := Vector3(0.28, -0.265, -0.46)
const PALM_AT := Vector3(0.21, -0.245, -0.47)
const SHEET_AT := Vector3(0.13, -0.24, -0.43)
const BIG_AT := Vector3(0.0, -0.36, -0.60)

var at := HANDLE_AT # place de la main au repos
var turn := Basis.IDENTITY # orientation au repos
var swings := false # un manche : l'outil suit le geste de frappe
var right_hand := FIST
var right := Transform3D(Basis(Vector3.RIGHT, deg_to_rad(FirstPersonArm.GRIP_LEAN_DEG)), Vector3.ZERO)
var left_hand := "" # « » : une seule main
var left := Transform3D.IDENTITY
var object: Node3D


## `model` : le modèle neuf de l'objet, ou null (main vide).
static func of(key: String, model: Node3D) -> GripPose:
	var pose := GripPose.new()
	if model == null or ToolGrip.has_handle(key):
		pose.swings = true
		pose.object = ToolGrip.hold(key, model) if model else null
	elif GUNS.has(key):
		pose._shoulder(key, GUNS[key], model)
	elif RODS.has(key):
		pose._grasp(RODS[key], model)
	elif BIG.has(key):
		pose._carry(BIG[key], BIG_TURNS.get(key, [0.0, 10.0]), model)
	else:
		pose._rest_in_palm(key, model)
	return pose


func _shoulder(key: String, gun: Dictionary, model: Node3D) -> void:
	at = gun.at
	turn = Basis(Vector3.UP, deg_to_rad(3.0))
	right = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(gun.fist)), Vector3.ZERO)
	object = ToolGrip.hold(key, model)
	if gun.has("fore"):
		var ahead: Vector3 = gun.fore - gun.grip
		left_hand = PALM
		left = Transform3D(_facing(58.0, 12.0), Vector3(-0.012, ahead.y - 0.004, -ahead.x))


func _grasp(rod: Array, model: Node3D) -> void:
	var box := ToolGrip.bounds(model)
	object = Node3D.new()
	object.add_child(model)
	model.position = -Vector3(box.position.x + box.size.x * rod[0], box.get_center().y, box.get_center().z)
	object.rotation_degrees.z = 90.0
	turn = Basis(Vector3.UP, deg_to_rad(14.0)) * Basis(Vector3.RIGHT, deg_to_rad(-14.0 + rod[1])) * Basis(Vector3.BACK, deg_to_rad(8.0))


func _carry(size: float, turned: Array, model: Node3D) -> void:
	at = BIG_AT
	turn = Basis(Vector3.RIGHT, deg_to_rad(turned[1]))
	model.rotation_degrees.y += turned[0]
	object = _laid(model, size)
	var box := ToolGrip.bounds(object)
	var reach := clampf(box.size.x * 0.5 - 0.02, 0.05, 0.21)
	right_hand = PALM
	left_hand = PALM
	right = Transform3D(_facing(22.0, 26.0), Vector3(reach, 0.004, 0.02))
	left = right


func _rest_in_palm(key: String, model: Node3D) -> void:
	var flat := SHEETS.has(key)
	at = SHEET_AT if flat else PALM_AT
	turn = Basis(Vector3.UP, deg_to_rad(8.0 if flat else 24.0)) * Basis(Vector3.RIGHT, deg_to_rad(40.0 if flat else 14.0))
	right_hand = PALM
	right = Transform3D(Basis.IDENTITY, Vector3(0.0, 0.0, 0.02))
	object = _laid(model, SHEETS.get(key, IN_PALM_M))


## Une paume tournée de `inward` (°) vers le dedans et inclinée de `roll` (°) vers l'objet.
static func _facing(inward: float, roll: float) -> Basis:
	return Basis(Vector3.BACK, deg_to_rad(roll)) * Basis(Vector3.UP, deg_to_rad(inward))


## L'objet posé à l'origine, centré, réduit à `size` mètres s'il est plus grand.
static func _laid(model: Node3D, size: float) -> Node3D:
	var holder := Node3D.new()
	holder.add_child(model)
	var box := ToolGrip.bounds(model)
	var shrink := minf(1.0, size / maxf(box.get_longest_axis_size(), 0.01))
	model.scale *= shrink
	model.position = -Vector3(box.get_center().x, box.position.y, box.get_center().z) * shrink
	return holder
