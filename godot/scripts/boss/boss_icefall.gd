class_name BossIcefall
## Les stalactites que le Foreur fait tomber : une ombre s'étend au sol, puis la glace s'y brise.

const HEIGHT_M := 9.5
const FALL_SECONDS := 0.42
const ICE := Color(0.62, 0.80, 0.92)
const SHADOW := Color(0.02, 0.05, 0.10, 0.75)


## Tombe en `at` dans `delay` secondes ; `reach` : le rayon qui blesse.
static func drop(world: Node, at: Vector3, delay: float, reach: float) -> void:
	_warn(world, at, delay, reach)
	var spike := MeshInstance3D.new()
	spike.mesh = _spike(reach)
	world.add_child(spike)
	spike.global_position = at + Vector3.UP * HEIGHT_M
	spike.rotation.y = randf() * TAU
	var fall := spike.create_tween()
	fall.tween_interval(maxf(0.01, delay - FALL_SECONDS))
	fall.tween_property(spike, "global_position:y", at.y + 0.8, FALL_SECONDS).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	fall.tween_callback(_shatter.bind(world, at))
	fall.tween_callback(spike.queue_free)


static func _shatter(world: Node, at: Vector3) -> void:
	Burst.spawn(world, "ice", at + Vector3.UP * 0.6, Vector3.UP, 0.6, 2.0)
	Burst.spawn(world, "snow", at, Vector3.UP, 0.8, 0.5)
	Sounds.play_at(world, "foreur_glace", at, 70.0)
	Game.shake.emit(at, 0.25)


static func _warn(world: Node, at: Vector3, delay: float, reach: float) -> void:
	var shade := MeshInstance3D.new()
	var disc := PlaneMesh.new()
	disc.size = Vector2.ONE * 2.0
	shade.mesh = disc
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.albedo_color = SHADOW
	paint.albedo_texture = Burst._soft_disc()
	shade.material_override = paint
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(shade)
	shade.global_position = at + Vector3.UP * 0.06
	var grow := shade.create_tween()
	grow.tween_property(shade, "scale", Vector3(reach, 1.0, reach) * 1.35, delay).from(Vector3(0.3, 1.0, 0.3))
	grow.tween_callback(shade.queue_free)


static func _spike(reach: float) -> Mesh:
	var cone := CylinderMesh.new()
	cone.top_radius = reach * 0.42
	cone.bottom_radius = 0.0
	cone.height = 2.8
	cone.radial_segments = 6
	cone.rings = 1
	var paint := StandardMaterial3D.new()
	paint.albedo_color = ICE
	paint.roughness = 0.25
	paint.emission_enabled = true
	paint.emission = ICE * 0.15
	cone.material = paint
	return cone
