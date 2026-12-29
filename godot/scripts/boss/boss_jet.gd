class_name BossJet
extends GPUParticles3D
## Un jet continu : le souffle de spores de la Mère, la lance du Décontamineur, le canon à eau du fourgon. Il garde sa
## direction dans le monde : ce qui est déjà parti continue tout droit pendant qu'il balaie.

## Sorte -> couleurs (début, fin), taille (m), étirement, nombre, vitesse (m/s), pesanteur.
const KINDS := {
	"spores": {"colors": [Color(0.86, 0.72, 0.22, 0.55), Color(0.42, 0.55, 0.16, 0.0)], "size": 1.5, "stretch": 1.0, "count": 260, "speed": 17.0, "gravity": 0.6, "grow": 2.6},
	"acid": {"colors": [Color(0.66, 0.92, 0.10, 1.0), Color(0.40, 0.62, 0.06, 0.0)], "size": 0.42, "stretch": 2.2, "count": 420, "speed": 13.0, "gravity": -5.0, "grow": 2.2},
	"water": {"colors": [Color(0.86, 0.94, 1.0, 0.75), Color(0.70, 0.84, 0.95, 0.0)], "size": 0.45, "stretch": 3.2, "count": 520, "speed": 30.0, "gravity": -7.0, "grow": 2.8},
}

var flowing := false


func _init(kind: String, reach: float, half_angle: float) -> void:
	var spec: Dictionary = KINDS[kind]
	amount = spec.count
	lifetime = reach / spec.speed
	emitting = false
	local_coords = false
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_aabb = AABB(Vector3.ONE * -reach, Vector3.ONE * reach * 2.0)
	transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	process_material = _flight(spec, half_angle)
	draw_pass_1 = _drop(spec)


func flow(on: bool) -> void:
	flowing = on
	emitting = on


func point(from: Vector3, toward: Vector3) -> void:
	global_transform = Transform3D(Basis.looking_at(toward, Vector3.UP), from)


static func _flight(spec: Dictionary, half_angle: float) -> ParticleProcessMaterial:
	var flight := ParticleProcessMaterial.new()
	flight.direction = Vector3.FORWARD
	flight.spread = half_angle * 0.8
	flight.initial_velocity_min = spec.speed * 0.85
	flight.initial_velocity_max = spec.speed * 1.1
	flight.gravity = Vector3.UP * spec.gravity
	flight.scale_min = 0.6
	flight.scale_max = 1.4
	var growth := Curve.new()
	growth.max_value = spec.grow
	growth.add_point(Vector2(0.0, 0.6))
	growth.add_point(Vector2(1.0, spec.grow))
	var growing := CurveTexture.new()
	growing.curve = growth
	flight.scale_curve = growing
	var fade := Gradient.new()
	fade.set_color(0, spec.colors[0])
	fade.set_color(1, spec.colors[1])
	var fading := GradientTexture1D.new()
	fading.gradient = fade
	flight.color_ramp = fading
	return flight


static func _drop(spec: Dictionary) -> Mesh:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.vertex_color_use_as_albedo = true
	paint.albedo_texture = Burst._soft_disc()
	paint.proximity_fade_enabled = true
	paint.proximity_fade_distance = 0.6
	var quad := QuadMesh.new()
	quad.size = Vector2(spec.size, spec.size * spec.stretch)
	quad.material = paint
	return quad
