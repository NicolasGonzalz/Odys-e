class_name StationFire
extends Node3D
## Le feu d'un poste : flammes, braises qui montent et lumière qui vacille.

const LIGHT_ENERGY := 2.2
const WARM := Color(1.0, 0.62, 0.28)

var _light := OmniLight3D.new()
var _time := randf() * 100.0


## `flames` : faux si le modèle a déjà sa flamme (la torche).
func _init(width: float, reach: float, flames := true) -> void:
	if flames:
		add_child(_flames(width))
	add_child(_embers(width))
	_light.light_color = WARM
	_light.omni_range = reach
	_light.position.y = 0.45
	add_child(_light)


func _process(delta: float) -> void:
	_time += delta
	_light.light_energy = LIGHT_ENERGY * (1.0 + 0.13 * sin(_time * 9.1) + 0.09 * sin(_time * 23.7))


func _flames(width: float) -> CPUParticles3D:
	var flames := _particles(26, 0.6, width)
	flames.initial_velocity_min = 0.5
	flames.initial_velocity_max = 1.1
	flames.scale_amount_min = 0.6
	flames.scale_amount_max = 1.2
	flames.scale_amount_curve = _fading_size()
	flames.mesh = _tongue(width * 0.75)
	flames.color_ramp = _ramp([Color(1.0, 0.86, 0.42), Color(1.0, 0.50, 0.12), Color(0.75, 0.16, 0.05, 0.0)])
	return flames


func _embers(width: float) -> CPUParticles3D:
	var embers := _particles(9, 1.8, width)
	embers.initial_velocity_min = 0.6
	embers.initial_velocity_max = 1.3
	embers.spread = 22.0
	embers.mesh = _tongue(0.02)
	embers.color_ramp = _ramp([Color(1.0, 0.75, 0.3), Color(1.0, 0.4, 0.1), Color(0.6, 0.1, 0.0, 0.0)])
	return embers


func _particles(count: int, seconds: float, width: float) -> CPUParticles3D:
	var particles := CPUParticles3D.new()
	particles.amount = count
	particles.lifetime = seconds
	particles.preprocess = seconds
	particles.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	particles.emission_sphere_radius = width * 0.6
	particles.direction = Vector3.UP
	particles.spread = 8.0
	particles.gravity = Vector3(0.0, 0.5, 0.0)
	return particles


## Une langue de feu à facettes, comme le reste du décor.
func _tongue(size: float) -> Mesh:
	var mesh := SphereMesh.new()
	mesh.radius = size * 0.5
	mesh.height = size * 1.7
	mesh.radial_segments = 6
	mesh.rings = 3
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh.material = material
	return mesh


func _fading_size() -> Curve:
	var curve := Curve.new()
	curve.add_point(Vector2(0.0, 0.5))
	curve.add_point(Vector2(0.25, 1.0))
	curve.add_point(Vector2(1.0, 0.1))
	return curve


func _ramp(colors: Array[Color]) -> Gradient:
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	ramp.colors = PackedColorArray(colors)
	return ramp
