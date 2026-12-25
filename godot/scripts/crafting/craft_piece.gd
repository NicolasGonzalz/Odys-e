class_name CraftPiece
extends Node3D
## Ce qui prend forme entre les mains : les ingrédients arrivent un par un et s'y fondent, l'objet grandit à
## chaque coup. À la forge, il est chauffé au rouge et refroidit.

const SIZE_M := 0.32
const INGREDIENT_M := 0.13
const GATHER_UNTIL := 0.55 # part de la fabrication où les ingrédients arrivent
const COOKED_AT := 0.6 # part de la cuisson où l'aliment change d'aspect
const HOT := Color(1.0, 0.36, 0.06)

var _output := Node3D.new()
var _ingredients: Array[Node3D] = []
var _heat: StandardMaterial3D
var _grown := 0.0
var _raw: Node3D # sur le feu : l'aliment cru, avant de devenir l'objet cuit
var _progress := 0.0
var _jolt := 0.0


func _init(recipe: Dictionary) -> void:
	add_child(_output)
	_output.add_child(_sized(recipe.output.get("key", ""), SIZE_M))
	if recipe.station == "campfire":
		_raw = _sized(recipe.inputs[0].get("key", ""), SIZE_M)
		add_child(_raw)
		return
	for input: Dictionary in recipe.inputs:
		for i in mini(input.count, 2):
			var piece := _sized(input.get("key", ""), INGREDIENT_M)
			piece.visible = false
			add_child(piece)
			_ingredients.append(piece)
	if recipe.station == "forge":
		_heat_up()


## Un coup vient de porter : l'objet avance d'un cran.
func strike() -> void:
	_grown = _progress
	_jolt = 1.0


## `progress` : avancement de la fabrication, de 0 à 1.
func advance(delta: float, progress: float) -> void:
	_progress = progress
	if _raw:
		_raw.visible = progress < COOKED_AT
		_output.visible = not _raw.visible
		return
	_jolt = move_toward(_jolt, 0.0, delta * 5.0)
	var size := lerpf(0.25, 1.0, smoothstep(0.0, 0.9, _grown if progress < 1.0 else 1.0))
	var goal := Vector3(1.0 + 0.10 * _jolt, 1.0 - 0.16 * _jolt, 1.0 + 0.10 * _jolt) * size
	_output.scale = _output.scale.lerp(goal, minf(1.0, delta * 18.0))
	for i in _ingredients.size():
		_bring(_ingredients[i], i, progress)
	if _heat:
		_heat.albedo_color.a = lerpf(0.85, 0.0, smoothstep(0.45, 1.0, progress))


## Chaque ingrédient vient d'un côté, en arc, et disparaît dans l'ouvrage.
func _bring(piece: Node3D, rank: int, progress: float) -> void:
	var start := GATHER_UNTIL * rank / _ingredients.size()
	var t := clampf((progress - start) / 0.22, 0.0, 1.0)
	piece.visible = t > 0.0 and t < 1.0
	var side := 1.0 if rank % 2 == 0 else -1.0
	var from := Vector3(side * 0.34, -0.10, 0.08)
	piece.position = from.lerp(Vector3.ZERO, smoothstep(0.0, 1.0, t)) + Vector3.UP * sin(t * PI) * 0.13
	piece.rotation = Vector3(t * 2.0, side * t * 3.0, 0.0)
	piece.scale = Vector3.ONE * minf(1.0, (1.0 - t) * 3.0)


func _heat_up() -> void:
	_heat = StandardMaterial3D.new()
	_heat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_heat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_heat.albedo_color = HOT
	for part: GeometryInstance3D in _output.find_children("*", "GeometryInstance3D", true, false):
		part.material_overlay = _heat


## Le modèle de cet objet, centré et ramené à `size` mètres.
func _sized(key: String, size: float) -> Node3D:
	var holder := Node3D.new()
	var model := StationLooks.model_of(key)
	holder.add_child(model)
	var box := AABB()
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var here := ToolGrip.transform_in(part, model) * part.mesh.get_aabb()
		box = here if box.size == Vector3.ZERO else box.merge(here)
	var shrink := size / maxf(box.get_longest_axis_size(), 0.01)
	model.scale *= shrink
	model.position = -box.get_center() * shrink
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return holder
