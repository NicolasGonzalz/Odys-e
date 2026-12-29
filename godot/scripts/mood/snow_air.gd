class_name SnowAir
extends Node3D
## L'air du Site des Portes : la neige qui tombe en biais autour du joueur, et le mur de blizzard qui ferme l'arène de la
## Sentinelle. Affichage seulement (référence : art/concepts/ambiances/zone-4-site-des-portes-lieux.jpeg).

const ZONE := "portes"
const LISTEN_SECONDS := 0.4
const WIND := Vector3(5.5, -4.2, 2.4) # m/s
const AROUND := Vector3(24.0, 11.0, 24.0)
const FLAKES := 1500
const FLAKE_M := 0.035
const FLAKE_COLOR := Color(0.95, 0.98, 1.0)
## Dans l'arène ou quand la météo se gâte, la rafale : plus de flocons, plus gros, étirés par un vent fort.
const SQUALL_WIND := Vector3(15.0, -4.5, 5.0) # m/s
const SQUALL_FLAKES := 3200
const SQUALL_FLAKE_M := 0.045
const SQUALL_STRETCH := 3.5
const SQUALL_EDGE_M := 12.0 # elle commence un peu avant le mur de blizzard
## Le mur de blizzard : bancs de brume en cercle, et rafales qui tournent dedans.
const STORM_SEEN_M := 170.0
const BANKS := 26
const BANK_SIZE := Vector3(17.0, 22.0, 11.0)
const STORM_WHITE := Color(0.86, 0.92, 1.0)
const GUSTS := 900
## Elle se bat : le mur s'épaissit, on n'y voit plus à travers.
const SENTINEL := 0 # son espèce (net::kBossSpeciesShift)
const BANK_DENSITY := 0.24
const CLOSED_DENSITY := 0.6
const CLOSED_GLOW := 0.9 # épais, il se fait de l'ombre à lui-même : sans cette lueur il vire au noir
const BANK_GLOW := 0.10
const CLOSING_SECONDS := 2.5

var _flakes: GPUParticles3D
var _squall: GPUParticles3D
var _squall_reach := 0.0
var _storms: Array[Node3D] = []
var _until_listen := 0.0
var _closed := false


## `storms` : voir DecorFile (en-tête « storms »).
static func build(storms: Array) -> SnowAir:
	var air := SnowAir.new()
	air.name = "SnowAir"
	air._flakes = air._add_fall(WIND, FLAKES, 3.0, _flake(FLAKE_M))
	air._squall = air._add_fall(SQUALL_WIND, SQUALL_FLAKES, 1.8, _streak(SQUALL_FLAKE_M))
	for storm: Dictionary in storms:
		air._add_storm(Vector3(storm.pos[0], 0.0, storm.pos[1]), storm.radius_m)
	return air


func _ready() -> void:
	Game.session.arena_changed.connect(_on_arena)


func _on_arena(arena: Dictionary) -> void:
	if arena.species != SENTINEL or arena.closed == _closed:
		return
	_closed = arena.closed
	var tween := create_tween().set_parallel()
	for storm in _storms:
		for bank in storm.find_children("*", "FogVolume", true, false):
			tween.tween_property(bank.material, "density", CLOSED_DENSITY if _closed else BANK_DENSITY, CLOSING_SECONDS)
			tween.tween_property(bank.material, "emission", STORM_WHITE * (CLOSED_GLOW if _closed else BANK_GLOW), CLOSING_SECONDS)


func _process(delta: float) -> void:
	_until_listen -= delta
	var feet := Game.motion.get_feet_position()
	_flakes.position = _upwind(feet, WIND, 0.7)
	_squall.position = _upwind(feet, SQUALL_WIND, 0.9)
	if _until_listen > 0.0:
		return
	_until_listen = LISTEN_SECONDS
	_flakes.emitting = Zones.at(feet).get("id", "") == ZONE and Places.shelter(feet) == ""
	_flakes.visible = _flakes.emitting
	var nearest := INF
	for storm in _storms:
		var away := Vector2(storm.position.x - feet.x, storm.position.z - feet.z).length()
		storm.visible = away < STORM_SEEN_M
		nearest = minf(nearest, away)
	var in_arena := nearest < _squall_reach
	_squall.emitting = _flakes.emitting and (in_arena or Game.sky.rain > 0.05)
	_squall.amount_ratio = 1.0 if in_arena else clampf(Game.sky.rain, 0.05, 1.0)
	_squall.visible = _flakes.visible # les derniers flocons finissent de tomber


## Au-dessus du joueur, décalé contre le vent : les flocons passent devant lui.
static func _upwind(feet: Vector3, wind: Vector3, seconds: float) -> Vector3:
	return feet + Vector3.UP * 5.0 - Vector3(wind.x, 0.0, wind.z) * seconds


## Une chute de neige qui suit le joueur, dans le sens du vent.
func _add_fall(wind: Vector3, amount: int, lifetime: float, flake: Mesh) -> GPUParticles3D:
	var moves := ParticleProcessMaterial.new()
	moves.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	moves.emission_box_extents = AROUND
	moves.gravity = Vector3.ZERO
	moves.direction = wind.normalized()
	moves.spread = 9.0
	moves.initial_velocity_min = wind.length() * 0.7
	moves.initial_velocity_max = wind.length() * 1.25
	moves.turbulence_enabled = true
	moves.turbulence_noise_strength = 0.6
	moves.scale_min = 0.5
	moves.scale_max = 1.7
	var fall := GPUParticles3D.new()
	fall.process_material = moves
	fall.draw_pass_1 = flake
	fall.amount = amount
	fall.lifetime = lifetime
	fall.preprocess = lifetime
	fall.emitting = false
	fall.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	fall.visibility_aabb = AABB(-AROUND * 2.0, AROUND * 4.0)
	add_child(fall)
	return fall


func _add_storm(center: Vector3, radius: float) -> void:
	var storm := Node3D.new()
	storm.position = Vector3(center.x, Game.world.ground_below_without_decor(center + Vector3.UP * 900.0), center.z)
	var wisps := MarshAir._wisps()
	for k in BANKS:
		var angle := TAU * k / BANKS
		if sin(angle) < -0.72: # l'enceinte ferme déjà le nord
			continue
		storm.add_child(_bank(Vector3(cos(angle), 0.0, sin(angle)) * radius, -angle, wisps))
	storm.add_child(_gusts(radius))
	_squall_reach = maxf(_squall_reach, radius + SQUALL_EDGE_M)
	_storms.append(storm)
	add_child(storm)


func _bank(at: Vector3, turn: float, wisps: Texture3D) -> FogVolume:
	var fog := FogMaterial.new()
	fog.density = BANK_DENSITY
	fog.albedo = STORM_WHITE
	fog.emission = STORM_WHITE * BANK_GLOW
	fog.edge_fade = 0.6
	fog.height_falloff = 0.0
	fog.density_texture = wisps
	var volume := FogVolume.new()
	volume.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID
	volume.size = Vector3(BANK_SIZE.z, BANK_SIZE.y, BANK_SIZE.x)
	volume.position = at + Vector3.UP * BANK_SIZE.y * 0.28
	volume.rotation.y = turn
	volume.material = fog
	return volume


## La neige qui file le long du mur, en tournant autour de l'arène.
func _gusts(radius: float) -> GPUParticles3D:
	var moves := ParticleProcessMaterial.new()
	moves.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	moves.emission_ring_axis = Vector3.UP
	moves.emission_ring_radius = radius + 3.0
	moves.emission_ring_inner_radius = radius - 4.0
	moves.emission_ring_height = 14.0
	moves.gravity = Vector3(0.0, -0.6, 0.0)
	moves.orbit_velocity_min = 0.03
	moves.orbit_velocity_max = 0.06
	moves.turbulence_enabled = true
	moves.turbulence_noise_strength = 1.6
	moves.scale_min = 1.0
	moves.scale_max = 4.0
	var gusts := GPUParticles3D.new()
	gusts.process_material = moves
	gusts.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD
	gusts.draw_pass_1 = _flake(0.06)
	gusts.amount = GUSTS
	gusts.lifetime = 5.0
	gusts.preprocess = 5.0
	gusts.position.y = 7.0
	var reach := radius + 20.0
	gusts.visibility_aabb = AABB(Vector3(-reach, -12.0, -reach), Vector3(reach * 2.0, 40.0, reach * 2.0))
	return gusts


static func _flake(size: float) -> Mesh:
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.albedo_color = Color(FLAKE_COLOR, 0.85)
	paint.albedo_texture = MarshAir._round_spot()
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * size * 2.0
	quad.material = paint
	return quad


## Un flocon emporté : un trait couché dans le sens du vent, tourné vers la caméra.
static func _streak(size: float) -> Mesh:
	var quad: QuadMesh = _flake(size)
	quad.size.y *= SQUALL_STRETCH
	return quad
