class_name BossFx
## Effets communs des boss : onde de choc, flamme et traits du canon, vapeur, neige soulevée.

const WAVE_SECONDS := 0.9
const RING_EDGE := 0.93 # où la crête se trouve sur la texture
const TRACER_M := 9.0
const HOT := Color(1.0, 0.62, 0.22)


## Un anneau qui s'élargit au sol jusqu'à `reach` mètres. `steady` : à vitesse constante, comme les ondes des boss à fiche
## (HitShape::Ring) ; sinon il part vite puis ralentit. `dust` : ce qu'il soulève au départ (Burst), rien si vide.
static func shockwave(world: Node, at: Vector3, reach: float, seconds := WAVE_SECONDS, color := Color(0.90, 0.95, 1.0, 0.85), dust := "snow", steady := false) -> void:
	var ring := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(2.0, 2.0)
	ring.mesh = plane
	var material := _glow(color, 0.2)
	material.albedo_texture = _ring_texture()
	ring.material_override = material
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(ring)
	ring.global_position = at + Vector3.UP * 0.35
	var tween := ring.create_tween().set_parallel()
	var pace := Tween.TRANS_LINEAR if steady else Tween.TRANS_QUAD
	tween.tween_property(ring, "scale", Vector3(reach, 1.0, reach) / RING_EDGE, seconds).from(Vector3(1.0, 1.0, 1.0)).set_ease(Tween.EASE_OUT).set_trans(pace)
	tween.tween_property(material, "albedo_color:a", 0.0, seconds).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.chain().tween_callback(ring.queue_free)
	if dust == "":
		return
	for k in 10:
		Burst.spawn(world, dust, at + Vector3.FORWARD.rotated(Vector3.UP, TAU * k / 10.0) * 2.6 + Vector3.UP * 0.2, Vector3.UP, 0.9, 1.4 if dust == "snow" else 0.7)


static func snow(world: Node, at: Vector3, amount: float) -> void:
	Burst.spawn(world, "snow", at + Vector3.UP * 0.2, Vector3.UP, 0.9, amount)


## Un coup du canon : la flamme à la bouche et le trait de la balle.
static func shot(world: Node, muzzle: Vector3, toward: Vector3) -> void:
	var flash := OmniLight3D.new()
	flash.light_color = HOT
	flash.light_energy = 7.0
	flash.omni_range = 11.0
	world.add_child(flash)
	flash.global_position = muzzle
	flash.create_tween().tween_property(flash, "light_energy", 0.0, 0.07)
	flash.get_tree().create_timer(0.08).timeout.connect(flash.queue_free)
	_streak(world, muzzle, muzzle + toward * 1.5, 0.30, 0.05)
	_streak(world, muzzle + toward * randf_range(2.0, 7.0), muzzle + toward * (TRACER_M + randf_range(6.0, 14.0)), 0.05, 0.07)


## Un tir de survivant : une petite étincelle et un trait fin, qui ne masquent pas la vue.
static func small_shot(world: Node, muzzle: Vector3, toward: Vector3) -> void:
	_streak(world, muzzle, muzzle + toward * 0.22, 0.03, 0.04)
	_streak(world, muzzle + toward * 3.0, muzzle + toward * 14.0, 0.012, 0.05)


static func steam(world: Node, at: Vector3, toward: Vector3) -> void:
	Burst.spawn(world, "steam", at, toward, 0.25)


## Un fuseau de lumière, de `from` à `to`, qui s'éteint aussitôt.
static func _streak(world: Node, from: Vector3, to: Vector3, width: float, seconds: float) -> void:
	var view := MeshInstance3D.new()
	var spindle := CylinderMesh.new()
	spindle.bottom_radius = width
	spindle.top_radius = 0.0
	spindle.height = from.distance_to(to)
	spindle.radial_segments = 6
	view.mesh = spindle
	view.material_override = _glow(HOT, 6.0)
	view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(view)
	view.global_position = (from + to) / 2.0
	view.global_basis = Basis(Quaternion(Vector3.UP, (to - from).normalized()))
	view.get_tree().create_timer(seconds).timeout.connect(view.queue_free)


## Un anneau aux bords fondus : net devant, traînant derrière.
static func _ring_texture() -> GradientTexture2D:
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.45, 0.86, 0.93, 0.98])
	fade.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 0), Color(1, 1, 1, 0.45), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	var texture := GradientTexture2D.new()
	texture.gradient = fade
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 256
	texture.height = 256
	return texture


static func _glow(color: Color, energy: float) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.emission_enabled = true
	material.emission = color
	material.emission_energy_multiplier = energy
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	return material
