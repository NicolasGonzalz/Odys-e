class_name SentinelBody
extends Node3D
## La Sentinelle des Portes (art/blender/boss/sentinelle.py) : le corps animé, l'œil, le réacteur, et ce
## que chaque mouvement fait entendre et voir. C'est le serveur qui décide et qui blesse (server/src/boss/).

const SOUND_REACH_M := 260.0
const STEP_REACH_M := 120.0
const WAVE_REACH_M := 14.0
const SHOTS_PER_SECOND := 11.0
const EYE := Color(0.80, 0.92, 1.0)
const CORE := Color(1.0, 0.36, 0.08)
const ALERT := Color(1.0, 0.25, 0.12)

## Événement -> [son, portée (m), secousse (voir Game.shake)].
const SOUNDS := {
	"pas": ["robot_pas", STEP_REACH_M, 0.35], "oeil": ["robot_verin", 80.0, 0.0], "verins": ["robot_verin", 80.0, 0.0],
	"rugit": ["robot_rugit", SOUND_REACH_M, 0.5], "alarme": ["robot_alarme", SOUND_REACH_M, 0.0], "canon_elan": ["robot_elan", SOUND_REACH_M, 0.0],
	"racle": ["robot_racle", STEP_REACH_M, 0.1], "choc": ["robot_choc", SOUND_REACH_M, 0.8], "leve": ["robot_verin", 80.0, 0.0],
	"impact": ["robot_bouclier", SOUND_REACH_M, 1.2], "libere": ["robot_racle", STEP_REACH_M, 0.0], "ouvre": ["robot_volets", STEP_REACH_M, 0.0],
	"ferme": ["robot_volets", STEP_REACH_M, 0.0], "vapeur": ["robot_vapeur", STEP_REACH_M, 0.0], "explose": ["robot_explose", SOUND_REACH_M, 0.7],
	"genoux": ["robot_choc", SOUND_REACH_M, 1.0], "s_effondre": ["robot_bouclier", SOUND_REACH_M, 1.0], "oeil_eteint": ["robot_eteint", STEP_REACH_M, 0.0],
}

var moves: SheetMoves
var _skeleton: Skeleton3D
var _beam := SpotLight3D.new()
var _core := OmniLight3D.new()
var _eye_glow: StandardMaterial3D
var _eye_on := 0.0 # 0 éteint, 1 allumé
var _eye_wanted := 0.0
var _searching := false
var _hum: AudioStreamPlayer3D
var _firing := false
var _until_shot := 0.0


func _ready() -> void:
	var model: Node3D = load("res://assets/boss/sentinelle.glb").instantiate()
	model.rotation.y = PI / 2.0 # le modèle regarde vers +X
	add_child(model)
	_skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	moves = SheetMoves.new("boss/sentinelle", model.find_children("*", "AnimationPlayer", true, false)[0])
	moves.happened.connect(_on_event)
	_find_eye(model)
	_add_lights()
	_loop("robot_reacteur", "coeur", 28.0)
	_hum = _loop("robot_faisceau", "tete", 70.0)
	_hum.stream_paused = true


func play(move: String) -> void:
	_firing = false
	_searching = false
	_eye_wanted = 0.0 if move == "eteinte" else (_eye_wanted if move == "reveil" else 1.0)
	moves.play(move)


## Elle est déjà à terre quand on arrive : pas d'agonie à rejouer.
func lie_dead() -> void:
	play("mort")
	moves.skip_to_end()
	_eye_wanted = 0.0
	_eye_on = 0.0


## Le centre de son buste, là où portent les coups.
func chest() -> Vector3:
	return _bone_at("torse")


## Le réacteur, son point faible.
func core() -> Vector3:
	return _bone_at("coeur") + _forward() * 0.6


func _process(delta: float) -> void:
	moves.advance(delta)
	_eye_on = move_toward(_eye_on, _eye_wanted, delta * (6.0 if _eye_wanted > 0.0 else 0.7))
	_light()
	_hum.stream_paused = not _searching
	_until_shot -= delta
	if _firing and _until_shot <= 0.0:
		_until_shot = 1.0 / SHOTS_PER_SECOND
		_shoot()


# --- Ce qui arrive pendant un mouvement ---------------------------------------------------------------

func _on_event(event: String) -> void:
	if SOUNDS.has(event):
		var spec: Array = SOUNDS[event]
		Sounds.play_at(get_parent(), spec[0], _bone_at("torse"), spec[1])
		if spec[2] > 0.0:
			Game.shake.emit(global_position, spec[2])
	match event:
		"oeil": _eye_wanted = 1.0
		"oeil_eteint": _eye_wanted = 0.0
		"tir_debut": _firing = true
		"tir_fin": _firing = false
		"faisceau_debut": _searching = true
		"faisceau_fin": _searching = false
		"pas": BossFx.snow(get_parent(), _lowest_foot(), 0.8)
		"racle": BossFx.snow(get_parent(), _on_ground(_bone_at("pied_R")), 1.2)
		"impact", "s_effondre": BossFx.shockwave(get_parent(), _on_ground(_bone_at("bouclier")), WAVE_REACH_M if event == "impact" else 6.0)
		"choc": BossFx.snow(get_parent(), _on_ground(_bone_at("bouclier")), 2.0)
		"vapeur": _vent()
		"explose": Burst.spawn(get_parent(), "metal", _bone_at("coeur"), _forward(), 0.5, 4.0)


## Une balle part de la bouche du canon, dans son axe.
func _shoot() -> void:
	var bone := _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone("canon"))
	var toward := (bone.basis.y + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.02).normalized()
	var muzzle := bone.origin + toward * 2.1
	BossFx.shot(get_parent(), muzzle, toward)
	Sounds.play_at(get_parent(), "robot_tir", muzzle, SOUND_REACH_M)
	Game.shake.emit(muzzle, 0.12)


## La vapeur sort du réacteur ouvert et des deux cheminées.
func _vent() -> void:
	var back := _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone("torse"))
	BossFx.steam(get_parent(), _bone_at("coeur") + _forward() * 0.6, _forward())
	for side: float in [-0.75, 0.75]:
		BossFx.steam(get_parent(), back.origin + Vector3.UP * 4.4 + global_basis.x * side - _forward() * 0.6, Vector3.UP)


# --- Lumières -----------------------------------------------------------------------------------------

func _add_lights() -> void:
	_beam.spot_angle = 17.0
	_beam.spot_range = 60.0
	_beam.shadow_enabled = true
	_attach("tete", _beam)
	_core.light_color = CORE
	_core.omni_range = 4.5
	_attach("coeur", _core)


## Le projecteur regarde devant la tête ; il rougit et s'élargit quand elle cherche.
func _light() -> void:
	var head := _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone("tete"))
	var ahead := head.basis.y # l'os de la tête pointe vers l'avant
	_beam.global_position = head.origin + ahead * 1.15 + Vector3.UP * 0.2
	_beam.look_at(_beam.global_position + ahead + Vector3.DOWN * (0.10 if _searching else 0.25))
	var color := EYE.lerp(ALERT, 1.0 if _searching else 0.0)
	_beam.light_color = color
	_beam.light_energy = _eye_on * (26.0 if _searching else 9.0)
	_eye_glow.emission = color
	_eye_glow.emission_energy_multiplier = 0.02 + 5.0 * _eye_on
	_core.light_energy = 0.2 + 1.1 * _eye_on
	_core.global_position = _bone_at("coeur") + _forward() * 0.9


func _find_eye(model: Node3D) -> void:
	for view: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for surface in view.mesh.get_surface_count():
			var material := view.mesh.surface_get_material(surface) as StandardMaterial3D
			if material and material.resource_name == "SN_oeil":
				_eye_glow = material.duplicate()
				view.set_surface_override_material(surface, _eye_glow)


# --- Petits outils ------------------------------------------------------------------------------------

func _attach(bone: String, node: Node3D) -> void:
	var holder := BoneAttachment3D.new()
	_skeleton.add_child(holder)
	holder.bone_name = bone
	holder.add_child(node)


func _loop(sound: String, bone: String, reach: float) -> AudioStreamPlayer3D:
	var player := AudioStreamPlayer3D.new()
	var stream := SoundBank.pick(sound) as AudioStreamOggVorbis
	if stream:
		stream.loop = true
	player.stream = stream
	player.bus = SoundBuses.EFFECTS
	player.max_distance = reach
	player.unit_size = reach / 9.0
	player.max_db = 0.0
	player.autoplay = true
	_attach(bone, player)
	return player


func _bone_at(bone: String) -> Vector3:
	return _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone(bone)).origin


func _lowest_foot() -> Vector3:
	var right := _bone_at("pied_R")
	var left := _bone_at("pied_L")
	return _on_ground(right if right.y < left.y else left)


func _on_ground(at: Vector3) -> Vector3:
	return Vector3(at.x, Game.world.ground_below(at + Vector3.UP * 3.0), at.z)


func _forward() -> Vector3:
	return -global_basis.z
