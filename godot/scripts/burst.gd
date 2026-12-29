class_name Burst
## Une gerbe de petits éclats qui retombent (copeaux, pierre, feuilles, poussière), puis disparaît.

## Sorte -> couleurs, taille (m), nombre, vitesse (m/s), pesanteur, durée (s).
const KINDS := {
	"wood": {"colors": [Color(0.62, 0.42, 0.24), Color(0.80, 0.62, 0.40)], "size": Vector3(0.05, 0.02, 0.09), "count": 14, "speed": 3.2, "gravity": 9.8, "life": 0.8},
	"chips": {"colors": [Color(0.62, 0.42, 0.24), Color(0.80, 0.62, 0.40)], "size": Vector3(0.012, 0.004, 0.022), "count": 14, "speed": 1.3, "gravity": 6.0, "life": 0.5},
	"scraps": {"colors": [Color(0.50, 0.55, 0.30), Color(0.72, 0.66, 0.44)], "size": Vector3(0.003, 0.003, 0.020), "count": 10, "speed": 0.7, "gravity": 4.0, "life": 0.5},
	"stone": {"colors": [Color(0.52, 0.52, 0.50), Color(0.70, 0.69, 0.66)], "size": Vector3(0.06, 0.05, 0.05), "count": 16, "speed": 3.4, "gravity": 9.8, "life": 0.8},
	"ore": {"colors": [Color(0.45, 0.40, 0.38), Color(0.85, 0.52, 0.25)], "size": Vector3(0.05, 0.05, 0.05), "count": 16, "speed": 3.6, "gravity": 9.8, "life": 0.8},
	"leaves": {"colors": [Color(0.27, 0.47, 0.16), Color(0.47, 0.62, 0.24)], "size": Vector3(0.12, 0.01, 0.08), "count": 18, "speed": 1.6, "gravity": 1.6, "life": 2.2},
	"dust": {"colors": [Color(0.62, 0.59, 0.53, 0.45), Color(0.72, 0.70, 0.65, 0.3)], "size": Vector3(0.30, 0.30, 0.30), "count": 26, "speed": 2.4, "gravity": -0.3, "life": 1.3},
	"ground_dust": {"colors": [Color(0.70, 0.63, 0.50, 1.0), Color(0.82, 0.76, 0.64, 0.75)], "size": Vector3(0.38, 0.38, 0.38), "count": 12, "speed": 1.9, "gravity": -0.35, "life": 1.3},
	"spark": {"colors": [Color(1.0, 0.85, 0.45), Color(1.0, 0.45, 0.10)], "size": Vector3(0.008, 0.008, 0.035), "count": 26, "speed": 3.2, "gravity": 8.0, "life": 0.45},
	"wisp": {"colors": [Color(0.95, 0.96, 0.98, 0.30), Color(0.85, 0.87, 0.90, 0.14)], "size": Vector3(0.05, 0.05, 0.05), "count": 7, "speed": 0.35, "gravity": -0.35, "life": 1.0},
	"drops": {"colors": [Color(0.75, 0.90, 0.98), Color(0.45, 0.70, 0.85)], "size": Vector3(0.012, 0.012, 0.012), "count": 16, "speed": 1.5, "gravity": 7.0, "life": 0.6},
	"snow": {"colors": [Color(0.90, 0.94, 1.0, 0.75), Color(0.80, 0.86, 0.95, 0.45)], "size": Vector3(0.45, 0.45, 0.45), "count": 22, "speed": 4.6, "gravity": 4.5, "life": 1.2},
	"steam": {"colors": [Color(0.95, 0.96, 0.98, 0.42), Color(0.85, 0.87, 0.90, 0.25)], "size": Vector3(0.70, 0.70, 0.70), "count": 40, "speed": 6.5, "gravity": -2.0, "life": 1.7},
	"earth": {"colors": [Color(0.22, 0.16, 0.10), Color(0.36, 0.28, 0.18)], "size": Vector3(0.16, 0.12, 0.14), "count": 18, "speed": 5.0, "gravity": 9.8, "life": 0.9},
	"ice": {"colors": [Color(0.70, 0.86, 0.96), Color(0.90, 0.96, 1.0)], "size": Vector3(0.10, 0.06, 0.18), "count": 18, "speed": 5.0, "gravity": 9.8, "life": 0.9},
	"spores": {"colors": [Color(0.90, 0.72, 0.20, 0.50), Color(0.52, 0.62, 0.18, 0.30)], "size": Vector3(0.85, 0.85, 0.85), "count": 34, "speed": 5.0, "gravity": -0.4, "life": 2.4},
	"fur": {"colors": [Color(0.46, 0.38, 0.29), Color(0.66, 0.58, 0.47)], "size": Vector3(0.006, 0.006, 0.045), "count": 14, "speed": 1.7, "gravity": 4.0, "life": 0.7},
	"metal": {"colors": [Color(0.75, 0.76, 0.74), Color(0.95, 0.75, 0.40)], "size": Vector3(0.02, 0.02, 0.05), "count": 10, "speed": 3.0, "gravity": 9.8, "life": 0.5},
}


## `at` : dans le monde ; `toward` : où part la gerbe ; `spread_m` : taille de la zone d'où elle sort.
static func spawn(parent: Node, kind: String, at: Vector3, toward := Vector3.UP, spread_m := 0.05, amount := 1.0) -> void:
	var spec: Dictionary = KINDS[kind]
	var burst := CPUParticles3D.new()
	burst.amount = maxi(1, int(spec.count * amount))
	burst.lifetime = spec.life
	burst.one_shot = true
	burst.explosiveness = 0.95
	burst.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	burst.emission_sphere_radius = spread_m
	burst.direction = toward
	burst.spread = 55.0
	burst.initial_velocity_min = spec.speed * 0.4
	burst.initial_velocity_max = spec.speed
	burst.gravity = Vector3.DOWN * spec.gravity
	burst.particle_flag_rotate_y = false
	burst.angle_max = 360.0
	burst.scale_amount_min = 0.5
	burst.scale_amount_max = 1.3
	burst.scale_amount_curve = _shrink()
	burst.color_initial_ramp = _colors(spec.colors)
	burst.mesh = _shard(kind, spec.size)
	burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	burst.finished.connect(burst.queue_free)
	parent.add_child(burst)
	burst.global_position = at
	burst.emitting = true


static func _shard(kind: String, size: Vector3) -> Mesh:
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.roughness = 1.0
	var mesh: PrimitiveMesh
	if kind in ["dust", "ground_dust", "snow", "steam", "wisp", "spores"]:
		var puff := QuadMesh.new()
		puff.size = Vector2(size.x, size.x) * 1.7
		mesh = puff
		material.albedo_texture = _soft_disc()
		material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		material.billboard_keep_scale = true
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	else:
		var chip := BoxMesh.new()
		chip.size = size
		mesh = chip
		if kind == "spark":
			material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.material = material
	return mesh


## Une bouffée : un disque qui s'efface vers son bord.
static func _soft_disc() -> GradientTexture2D:
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0.7))
	fade.set_color(1, Color(1, 1, 1, 0))
	var disc := GradientTexture2D.new()
	disc.gradient = fade
	disc.fill = GradientTexture2D.FILL_RADIAL
	disc.fill_from = Vector2(0.5, 0.5)
	disc.fill_to = Vector2(1.0, 0.5)
	disc.width = 64
	disc.height = 64
	return disc


static func _colors(two: Array) -> Gradient:
	var gradient := Gradient.new()
	gradient.set_color(0, two[0])
	gradient.set_color(1, two[1])
	return gradient


## Les éclats rapetissent à la fin au lieu de disparaître d'un coup.
static func _shrink() -> Curve:
	var curve := Curve.new()
	curve.add_point(Vector2(0.0, 1.0))
	curve.add_point(Vector2(0.65, 1.0))
	curve.add_point(Vector2(1.0, 0.0))
	return curve
