class_name RainAir
extends Node3D
## La pluie autour du joueur, arrêtée par les toits et le relief, et les éclairs de l'orage avec leur tonnerre.
## Au Site des Portes il neige à la place (SnowAir).

const LISTEN_SECONDS := 0.4
const AROUND := Vector3(17.0, 2.0, 17.0)
const ABOVE_M := 13.0
const DROPS := 7000
const FALL_SPEED := 21.0
const LIFETIME := 1.0
const DROP_SIZE := Vector2(0.011, 0.44)
const COLOR := Color(0.74, 0.82, 0.90, 0.46)
const SPLASHES := 420
const SKY_M := 60.0
const FLASH_EVERY := Vector2(7.0, 24.0) # secondes
const THUNDER_AFTER := Vector2(0.4, 3.4)

## 1 à l'instant de l'éclair, puis 0 (lu par ZoneMood).
static var flash := 0.0

var _drops: GPUParticles3D
var _splashes: GPUParticles3D
var _cover: GPUParticlesCollisionHeightField3D
var _until_listen := 0.0
var _until_flash := 6.0


func _ready() -> void:
	flash = 0.0
	_drops = _add_drops()
	_splashes = _add_splashes()
	_cover = GPUParticlesCollisionHeightField3D.new()
	_cover.size = Vector3(AROUND.x * 2.0 + 4.0, 44.0, AROUND.z * 2.0 + 4.0)
	_cover.resolution = GPUParticlesCollisionHeightField3D.RESOLUTION_256
	_cover.update_mode = GPUParticlesCollisionHeightField3D.UPDATE_MODE_WHEN_MOVED
	add_child(_cover)


func _process(delta: float) -> void:
	var amount := Game.sky.rain * (1.0 - _freezing())
	_until_listen -= delta
	if _until_listen <= 0.0:
		_until_listen = LISTEN_SECONDS
		_follow(Game.motion.get_feet_position(), amount)
	_storm(delta)


## Le nuage de gouttes suit le joueur par pas de 4 m : la grille des toits n'est refaite qu'à ces moments.
func _follow(feet: Vector3, amount: float) -> void:
	var underground := Places.shelter(feet) in ["grotte", "bunker"]
	var falling := amount > 0.02 and not underground
	for rain: GPUParticles3D in [_drops, _splashes]:
		rain.emitting = falling
		rain.visible = amount > 0.0 and not underground
		rain.amount_ratio = clampf(amount, 0.05, 1.0)
	_cover.visible = falling
	if not falling:
		return
	var at := (feet / 4.0).round() * 4.0
	_cover.position = at + Vector3.UP * 6.0
	_drops.position = at + Vector3.UP * ABOVE_M
	_splashes.position = at + Vector3.UP * ABOVE_M


func _freezing() -> float:
	return Zones.shares(Game.motion.get_feet_position(), 60.0).get(SnowAir.ZONE, 0.0)


func _storm(delta: float) -> void:
	flash = move_toward(flash, 0.0, delta * 3.5)
	if Game.sky.storm < 0.5:
		return
	_until_flash -= delta
	if _until_flash > 0.0:
		return
	_until_flash = randf_range(FLASH_EVERY.x, FLASH_EVERY.y)
	flash = randf_range(0.6, 1.0)
	var away := randf_range(THUNDER_AFTER.x, THUNDER_AFTER.y)
	await get_tree().create_timer(0.13).timeout
	flash = maxf(flash, 0.7) # un éclair bat deux fois
	await get_tree().create_timer(away).timeout
	if Places.shelter(Game.motion.get_feet_position()) != "bunker":
		Sounds.play_self("tonnerre", -2.0 - away * 3.0)


func _add_drops() -> GPUParticles3D:
	var moves := _fall()
	moves.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	var quad := QuadMesh.new()
	quad.size = DROP_SIZE
	quad.material = _paint(COLOR)
	var drops := _add(moves, quad, DROPS)
	drops.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	return drops


## Les gouttes qui éclatent : elles tombent sans qu'on les voie, et s'étalent en touchant le sol.
func _add_splashes() -> GPUParticles3D:
	var moves := _fall()
	moves.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	moves.sub_emitter_mode = ParticleProcessMaterial.SUB_EMITTER_AT_COLLISION
	moves.sub_emitter_amount_at_collision = 2
	var falling := _add(moves, null, SPLASHES)
	var burst := ParticleProcessMaterial.new()
	burst.direction = Vector3.UP
	burst.spread = 55.0
	burst.initial_velocity_min = 0.7
	burst.initial_velocity_max = 1.6
	burst.gravity = Vector3(0.0, -9.0, 0.0)
	burst.scale_min = 0.6
	burst.scale_max = 1.4
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE * 0.028
	quad.material = _paint(Color(COLOR, 0.65))
	var crowns := _add(burst, quad, SPLASHES * 2)
	crowns.lifetime = 0.28
	crowns.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD
	falling.sub_emitter = falling.get_path_to(crowns)
	crowns.emitting = false
	return falling


func _fall() -> ParticleProcessMaterial:
	var moves := ParticleProcessMaterial.new()
	moves.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	moves.emission_box_extents = AROUND
	moves.gravity = Vector3.ZERO
	moves.direction = Vector3(0.16, -1.0, 0.06).normalized()
	moves.spread = 1.5
	moves.initial_velocity_min = FALL_SPEED * 0.85
	moves.initial_velocity_max = FALL_SPEED * 1.1
	return moves


func _add(moves: ParticleProcessMaterial, drop: Mesh, amount: int) -> GPUParticles3D:
	var rain := GPUParticles3D.new()
	rain.process_material = moves
	rain.draw_pass_1 = drop
	rain.amount = amount
	rain.lifetime = LIFETIME
	rain.fixed_fps = 60
	rain.emitting = false
	rain.visibility_aabb = AABB(Vector3(-24.0, -30.0, -24.0), Vector3(48.0, 40.0, 48.0))
	rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(rain)
	return rain


static func _paint(color: Color) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = color
	return paint
