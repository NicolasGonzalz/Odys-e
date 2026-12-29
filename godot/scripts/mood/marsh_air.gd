class_name MarshAir
extends Node3D
## L'air des Terres noyées : nuages chimiques violets posés sur le marais, spores et lucioles autour du joueur.
## Affichage seulement ; les places des nuages viennent de la carte (tools/worldgen/odyssee_world/toxic.py).

const ZONE := "centrale"
const LISTEN_SECONDS := 0.4
const SEEN_M := 130.0 # la brume volumétrique ne va pas plus loin
const VIOLET := Color(0.80, 0.52, 1.0)
const GLOW := Color(0.62, 0.24, 0.84) # ils luisent un peu d'eux-mêmes
const SPORES := Color(0.86, 0.95, 0.42) # les nuages de spores, autour des serres et de la station
const SPORES_GLOW := Color(0.36, 0.48, 0.10)
const DENSITY := 0.16
## [couleur, nombre, taille (m)]
const FLECKS := [[Color(0.80, 1.0, 0.36), 170, 0.05], [Color(0.86, 0.52, 1.0), 110, 0.04]]
const AROUND := Vector3(26.0, 5.0, 26.0)

var _clouds: Array[FogVolume] = []
var _flecks: Array[GPUParticles3D] = []
var _until_listen := 0.0


static func build(clouds: Array) -> MarshAir:
	var air := MarshAir.new()
	air.name = "MarshAir"
	var wisps := _wisps()
	for cloud: Array in clouds:
		air._add_cloud(cloud, wisps)
	for fleck: Array in FLECKS:
		air._add_flecks(fleck[0], fleck[1], fleck[2])
	return air


func _process(delta: float) -> void:
	_until_listen -= delta
	if _until_listen > 0.0:
		return
	_until_listen = LISTEN_SECONDS
	var feet := Game.motion.get_feet_position()
	var inside: bool = Zones.at(feet).get("id", "") == ZONE and Places.shelter(feet) == ""
	for cloud in _clouds:
		cloud.visible = cloud.position.distance_to(feet) < SEEN_M
	for flecks in _flecks:
		flecks.emitting = inside
		flecks.position = feet + Vector3.UP * 3.0


func _add_cloud(cloud: Array, wisps: Texture3D) -> void:
	var fog := FogMaterial.new()
	fog.density = DENSITY
	var spores: bool = cloud.size() > 3 and cloud[3] > 0
	fog.albedo = SPORES if spores else VIOLET
	fog.emission = SPORES_GLOW if spores else GLOW
	fog.edge_fade = 0.55
	fog.height_falloff = 0.0
	fog.density_texture = wisps
	var volume := FogVolume.new()
	volume.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID
	volume.size = Vector3(cloud[2] * 2.0, cloud[2] * 0.95, cloud[2] * 2.0)
	volume.material = fog
	var ground := Game.world.ground_below_without_decor(Vector3(cloud[0], 200.0, cloud[1]))
	volume.position = Vector3(cloud[0], ground + cloud[2] * 0.28, cloud[1])
	volume.visible = false
	_clouds.append(volume)
	add_child(volume)


func _add_flecks(color: Color, count: int, size: float) -> void:
	var moves := ParticleProcessMaterial.new()
	moves.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	moves.emission_box_extents = AROUND
	moves.gravity = Vector3(0.0, 0.03, 0.0)
	moves.initial_velocity_max = 0.25
	moves.spread = 180.0
	moves.turbulence_enabled = true
	moves.turbulence_noise_strength = 0.35
	moves.scale_min = 0.5
	moves.scale_max = 1.6
	moves.alpha_curve = _breath()
	var flecks := GPUParticles3D.new()
	flecks.process_material = moves
	flecks.draw_pass_1 = _dot(color, size)
	flecks.amount = count
	flecks.lifetime = 9.0
	flecks.preprocess = 6.0
	flecks.emitting = false
	flecks.visibility_aabb = AABB(-AROUND * 1.5, AROUND * 3.0)
	_flecks.append(flecks)
	add_child(flecks)


static func _dot(color: Color, size: float) -> Mesh:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.vertex_color_use_as_albedo = true
	paint.albedo_color = Color(color.r * 2.2, color.g * 2.2, color.b * 2.2) # au-dessus de 1 : le halo les prend
	paint.albedo_texture = _round_spot()
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size * 2.0
	quad.material = paint
	return quad


static func _round_spot() -> Texture2D:
	var spot := GradientTexture2D.new()
	spot.fill = GradientTexture2D.FILL_RADIAL
	spot.fill_from = Vector2(0.5, 0.5)
	spot.fill_to = Vector2(1.0, 0.5)
	spot.width = 32
	spot.height = 32
	spot.gradient = Gradient.new()
	spot.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	spot.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.8), Color(1, 1, 1, 0)])
	return spot


## Elles s'allument et s'éteignent doucement.
static func _breath() -> CurveTexture:
	var curve := Curve.new()
	for point: Vector2 in [Vector2(0, 0), Vector2(0.2, 1), Vector2(0.45, 0.4), Vector2(0.7, 1), Vector2(1, 0)]:
		curve.add_point(point)
	var texture := CurveTexture.new()
	texture.curve = curve
	return texture


static func _wisps() -> Texture3D:
	var noise := FastNoiseLite.new()
	noise.frequency = 0.045
	noise.fractal_octaves = 3
	var texture := NoiseTexture3D.new()
	texture.width = 48
	texture.height = 24
	texture.depth = 48
	texture.seamless = true
	texture.noise = noise
	return texture
