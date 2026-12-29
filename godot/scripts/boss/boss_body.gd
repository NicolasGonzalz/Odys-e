class_name BossBody
extends Node3D
## Le corps animé d'un boss à fiche : son modèle, ses mouvements, ses lumières et ses sons. C'est le serveur qui décide et qui
## blesse (server/src/boss/) ; chaque boss dit dans sa propre classe ce que ses mouvements font voir et entendre.

const FAR := 220.0
const NEAR := 90.0
const SLEEP := "endorm" # endormi, endormie
const FACING := PI / 2.0 # le modèle regarde vers +X, Godot vers -Z

var moves: SheetMoves
var awake := 0.0 # 0 endormi ou mort, 1 éveillé : ses lumières
var _awake_wanted := 0.0
var _model: Node3D
var _skeleton: Skeleton3D
var _lamps: Array = [] # [lumière, force]
var _loops := {} # nom -> AudioStreamPlayer3D
var _jet: BossJet
var _jet_aim: Array = [] # [début, fin (s), cap de départ, cap d'arrivée (degrés, vers sa droite)]


func _ready() -> void:
	_model = load("res://assets/boss/%s.glb" % _model_name()).instantiate()
	_model.rotation.y = FACING
	_model.scale = Vector3.ONE * _size()
	add_child(_model)
	var skeletons := _model.find_children("*", "Skeleton3D", true, false)
	_skeleton = skeletons[0] if not skeletons.is_empty() else null
	var players := _model.find_children("*", "AnimationPlayer", true, false)
	moves = SheetMoves.new("boss/" + _model_name(), players[0] if not players.is_empty() else null)
	moves.happened.connect(_on_event)
	_furnish()


func play(move: String) -> void:
	_stop_jet()
	_awake_wanted = 0.0 if move.begins_with(SLEEP) or move == "eteint" else (_awake_wanted if move == "reveil" else 1.0)
	moves.play(move)


## Il est déjà à terre quand on arrive : pas d'agonie à rejouer.
func lie_dead() -> void:
	play("mort")
	moves.skip_to_end()
	_awake_wanted = 0.0
	awake = 0.0


## Le point faible, là où jaillissent les étincelles d'un bon coup.
func core() -> Vector3:
	return global_position + Vector3.UP * 2.0


func _process(delta: float) -> void:
	moves.advance(delta)
	awake = move_toward(awake, _awake_wanted, delta * (1.5 if _awake_wanted > 0.0 else 0.4))
	for lamp: Array in _lamps:
		lamp[0].light_energy = lamp[1] * awake
	_aim_jet()


# --- Ce que chaque boss précise -----------------------------------------------------------------------

func _model_name() -> String:
	return ""


## Échelle à l'affichage.
func _size() -> float:
	return 1.0


## Lumières, sons en boucle, jets.
func _furnish() -> void:
	pass


## {événement: [son, portée (m), secousse]}.
func _sounds() -> Dictionary:
	return {}


## Ce qu'on voit à cet instant du mouvement.
func _show_event(_event: String) -> void:
	pass


func _on_event(event: String) -> void:
	var spec: Array = _sounds().get(event, [])
	if not spec.is_empty():
		Sounds.play_at(get_parent(), spec[0], global_position + Vector3.UP * 2.0, spec[1])
		if spec[2] > 0.0:
			Game.shake.emit(global_position, spec[2])
	if event in ["allume", "craque", "souffle"]:
		_awake_wanted = 1.0
	elif event == "s_eteint" or event == "fuit":
		_awake_wanted = 0.0
	_show_event(event)


# --- Jets (souffle, lance, canon à eau) ---------------------------------------------------------------

## Le même balayage que le serveur (BossBlowDef : from, until, yawFrom, yawTo).
func _start_jet(from: float, until: float, yaw_from: float, yaw_to: float, sound: String) -> void:
	_jet_aim = [from, until, yaw_from, yaw_to]
	_jet.flow(true)
	_loops[sound].stream_paused = false


func _stop_jet() -> void:
	if _jet:
		_jet.flow(false)
	for sound: String in _loops:
		if _loops[sound].get_meta("jet", false):
			_loops[sound].stream_paused = true


func _aim_jet() -> void:
	if _jet == null or not _jet.flowing:
		return
	var done := clampf(inverse_lerp(_jet_aim[0], _jet_aim[1], moves.time()), 0.0, 1.0)
	var yaw := deg_to_rad(lerpf(_jet_aim[2], _jet_aim[3], done))
	_jet.point(_mouth(), forward().rotated(Vector3.UP, -yaw))


## D'où sort le jet.
func _mouth() -> Vector3:
	return core()


# --- Petits outils ------------------------------------------------------------------------------------

func forward() -> Vector3:
	return -global_basis.z


func ground(ahead := 0.0, aside := 0.0) -> Vector3:
	return _on_ground(global_position + forward() * ahead + global_basis.x * aside)


func _on_ground(at: Vector3) -> Vector3:
	return Vector3(at.x, Game.world.ground_below(Vector3(at.x, global_position.y + 2.0, at.z)), at.z)


func _bone_at(bone: String, offset := Vector3.ZERO) -> Vector3:
	var pose := _skeleton.global_transform * _skeleton.get_bone_global_pose(_skeleton.find_bone(bone))
	return pose.origin + global_basis * offset


## Porté par cet os, à cet endroit du modèle au repos (m : x devant, y haut, z à droite).
func _attach(bone: String, node: Node3D, at: Vector3) -> void:
	var holder := BoneAttachment3D.new()
	_skeleton.add_child(holder)
	holder.bone_name = bone
	var rest := _skeleton.get_bone_global_rest(_skeleton.find_bone(bone))
	node.transform = rest.affine_inverse() * Transform3D(node.basis, at)
	holder.add_child(node)


## `cone` nul : une lampe ; sinon un projecteur vers l'avant du modèle.
func _lamp(at: Vector3, color: Color, energy: float, reach: float, cone := 0.0, bone := "") -> Light3D:
	var lamp: Light3D
	if cone > 0.0:
		lamp = SpotLight3D.new()
		lamp.spot_range = reach
		lamp.spot_angle = cone
		lamp.rotation = Vector3(-0.08, -PI / 2.0, 0.0)
	else:
		lamp = OmniLight3D.new()
		lamp.omni_range = reach
	lamp.light_color = color
	lamp.position = at
	if bone == "":
		_model.add_child(lamp)
	else:
		_attach(bone, lamp, at)
	_lamps.append([lamp, energy])
	return lamp


## Un son en boucle. `jet` : il se tait hors des jets.
func _loop(sound: String, reach: float, jet := false) -> AudioStreamPlayer3D:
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
	player.position.y = 2.0
	player.set_meta("jet", jet)
	add_child(player)
	player.stream_paused = true
	_loops[sound] = player
	return player
