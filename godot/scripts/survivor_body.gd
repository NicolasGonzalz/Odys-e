class_name SurvivorBody
extends Node3D
## Le corps d'un autre survivant (art/blender/modeles/personnages/), animé en direct : pieds posés sur le vrai sol,
## marche, course, accroupi, saut, souffle à l'arrêt, et le coup d'outil quand le serveur l'annonce.

const ARMS_DOWN_DEG := 19.0 # le modèle a les bras écartés
const CROUCH_M := 0.27
const STEP_M := 0.45 # au-delà, le pied ne cherche plus le sol
const STRIKE_SECONDS := 1.25
const FIST_AT := Vector3(-0.030, -0.092, 0.0) # creux de la main droite qui pend, depuis le poignet

var _rig: SurvivorRig
var _gait := SurvivorGait.new()
var _steps := Footsteps.new()
var _velocity := Vector3.ZERO # au sol, dans le repère du corps
var _crouch := 0.0
var _air := 0.0
var _landing := 0.0
var _breath := randf() * TAU
var _strike := STRIKE_SECONDS # temps depuis le dernier impact
var _craft := {} # style de la fabrication en cours (CraftStyle)
var _craft_left := 0.0
var _craft_beat := 0.0 # d'un coup (0) au suivant (1)
var _craft_weight := 0.0
var _drop := 0.0
var _pack := Vector2.ZERO # inclinaison du sac (°) et sa vitesse
var _tool: Node3D
var _tool_key := ""
var _mask: Node3D
var _look := ""


static func create(look: String) -> SurvivorBody:
	var file := "res://assets/personnages/%s.glb" % look
	if not ResourceLoader.exists(file):
		return null
	var body := SurvivorBody.new()
	var model: Node = load(file).instantiate()
	body.add_child(model)
	body._look = look
	body._rig = SurvivorRig.new(model.find_children("*", "Skeleton3D", true, false)[0])
	return body


## Un coup vient de porter.
func strike() -> void:
	_strike = 0.0


## Il fabrique quelque chose pendant `seconds`, avec ce geste (CraftStyle).
func craft(style: Dictionary, seconds: float) -> void:
	_craft = style
	_craft_left = seconds
	_craft_beat = 0.4


## Il range l'arme qu'il rechargeait.
func drop_reload(held: String) -> void:
	if _craft.get("weapon", held) != held:
		_craft_left = 0.0


func is_crafting() -> bool:
	return _craft_left > 0.0


## L'objet dans sa main droite ; `key` vide : mains vides.
func hold(key: String, model_path: String) -> void:
	if key == _tool_key:
		return
	_tool_key = key
	if _tool:
		_tool.queue_free()
		_tool = null
	var model := Models.instantiate(model_path) if model_path != "" else null
	if model:
		var held := ToolGrip.hold(key, model)
		HeldLight.add_to(held, key)
		_tool = _in_fist(held)


## Le masque à gaz sur le visage.
func wear_mask(worn: bool) -> void:
	if worn == (_mask != null):
		return
	if _mask:
		_mask.queue_free()
		_mask = null
	else:
		_mask = FaceMask.put_on(_rig.skeleton, _look)


## Le manche traverse le poing d'arrière en avant, le fer vers le bas.
func _in_fist(held: Node3D) -> Node3D:
	var bone := BoneAttachment3D.new()
	_rig.skeleton.add_child(bone)
	bone.bone_name = "hand_r"
	var rest := _rig.skeleton.get_bone_global_rest(_rig.skeleton.find_bone("hand_r"))
	var hanging := Basis(Vector3.BACK, deg_to_rad(ARMS_DOWN_DEG)) # le bras du modèle est écarté
	var grip := Node3D.new()
	grip.transform = rest.affine_inverse() * Transform3D(hanging * Basis(Vector3.RIGHT, -PI / 2.0), rest.origin + hanging * FIST_AT)
	grip.add_child(held)
	bone.add_child(grip)
	return bone


## `velocity` : vitesse dans le repère du corps (m/s).
func animate(delta: float, velocity: Vector3, crouched: bool, grounded: bool) -> void:
	var ease_in := minf(1.0, delta * 9.0)
	_velocity = _velocity.lerp(Vector3(velocity.x, 0.0, velocity.z), ease_in)
	var low: bool = crouched or (is_crafting() and _craft.get("low", false))
	_crouch = lerpf(_crouch, 1.0 if low else 0.0, ease_in)
	if grounded and _air > 0.6:
		_landing = 1.0
	_air = lerpf(_air, 0.0 if grounded else 1.0, minf(1.0, delta * (14.0 if grounded else 10.0)))
	_landing = move_toward(_landing, 0.0, delta * 3.2)
	_strike += delta
	_work(delta)
	_breath += delta * 1.6
	_gait.advance(delta, _velocity.length())
	_steps.follow(self, delta, _gait.phase, _velocity.length(), grounded, crouched, global_position)
	var amount := clampf(_velocity.length() / 1.2, 0.0, 1.0) * (1.0 - _air)
	_trunk(amount)
	_legs(delta, amount)
	_arms(amount)
	_craft_arms()
	_fingers()
	_sway_pack(delta, amount)


func _trunk(amount: float) -> void:
	var run := _gait.running * amount
	var ahead := clampf(-_velocity.z / SurvivorGait.RUN_SPEED, -0.5, 1.0)
	var lean := 13.0 * ahead * ahead * signf(ahead) + 3.0 * ahead + 20.0 * _crouch + 10.0 * _landing
	var breath := sin(_breath) * 0.9 * (1.0 - amount)
	var twist := -_gait.swing() * lerpf(5.0, 9.0, run) * amount
	var hit := _hit()
	_rig.turn("hips", Vector3(-lean * 0.45, twist, -cos(_gait.phase * TAU) * 1.5 * amount))
	_rig.turn("spine", Vector3(-lean * 0.45 - breath - hit * 9.0, -twist * 0.9 - hit * 3.0, 0.0))
	_rig.turn("chest", Vector3(-lean * 0.35 + breath - hit * 8.0, -twist * 1.1 + hit * 12.0, 0.0))
	_rig.turn("head", Vector3(lean * 1.05 + breath * 0.5 + hit * 13.0, twist * 0.9 - hit * 8.0, 0.0))


func _legs(delta: float, amount: float) -> void:
	var heading := _velocity.normalized() if _velocity.length() > 0.1 else Vector3.ZERO
	var backward := heading.z > 0.35 # à reculons, le pied ne déroule pas
	var feet := {}
	var lowest := 0.0
	for side: String in SurvivorRig.SIDES:
		var pose := _gait.foot(side)
		var ankle: Vector3 = _rig.ankle_rest(side) + heading * pose[0] * amount
		ankle.x += SurvivorRig.SIDES[side] * (0.035 * _crouch + 0.012) * (1.0 - amount * 0.8)
		ankle.z -= SurvivorRig.SIDES[side] * 0.10 * _crouch * (1.0 - amount)
		var ground := _ground_under(ankle) * (1.0 - _air)
		lowest = minf(lowest, ground)
		ankle.y += pose[1] * amount + ground
		ankle += _tucked(side) * _air
		feet[side] = [ankle, pose[2] * amount * (0.25 if backward else 1.0) - 24.0 * _air]
	_drop = lerpf(_drop, lowest, minf(1.0, delta * 10.0))
	var down := _drop - CROUCH_M * _crouch - 0.13 * sin(_landing * PI) - lerpf(0.035, 0.055, _gait.running) * amount
	_rig.move_hips(Vector3(0.0, down + _gait.bounce() * amount - 0.008, 0.10 * _crouch))
	for side: String in feet:
		_rig.place_foot(side, feet[side][0], feet[side][1])


## En l'air : une jambe repliée devant, l'autre derrière.
func _tucked(side: String) -> Vector3:
	return Vector3(0.0, 0.20, -0.14) if side == "r" else Vector3(0.0, 0.12, 0.16)


## Hauteur du sol sous une cheville, par rapport aux pieds du joueur (0 si c'est un vide ou un mur).
func _ground_under(ankle: Vector3) -> float:
	if not is_inside_tree() or Game.world == null:
		return 0.0
	var at := global_transform * Vector3(ankle.x, 0.0, ankle.z)
	var gap: float = Game.world.ground_below(at + Vector3.UP * STEP_M) - at.y
	return gap if absf(gap) < STEP_M else 0.0


func _arms(amount: float) -> void:
	var run := _gait.running * amount
	var reach := lerpf(25.0, 44.0, run) * amount
	var flex := lerpf(12.0, lerpf(15.0, 82.0, run), amount) + 26.0 * _crouch
	for side: String in SurvivorRig.SIDES:
		var out: float = SurvivorRig.SIDES[side]
		var swing := _gait.swing() * out
		var upper := Vector3(swing * reach - lerpf(0.0, 9.0, run) + 14.0 * _crouch - 10.0 * _air, 0.0, -out * (ARMS_DOWN_DEG - 26.0 * _air))
		var fore := Vector3(flex + maxf(0.0, swing) * 13.0 * amount + 34.0 * _air, 0.0, 0.0)
		if side == "r" and _tool:
			upper.x *= 0.55 # l'outil pèse : ce bras balance moins
			fore = Vector3(lerpf(fore.x + 14.0, 62.0, run), 0.0, 0.0)
		if side == "r":
			var busy := _busy()
			upper = upper.lerp(Vector3(80.0 - _hit() * 36.0, 0.0, -ARMS_DOWN_DEG + 14.0 * maxf(0.0, -_hit())), busy)
			fore = fore.lerp(Vector3(45.0 - _hit() * 30.0, 0.0, 0.0), busy)
		_rig.turn("upper_arm_" + side, upper)
		_rig.turn("forearm_" + side, fore)
	_rig.turn("hand_r", Vector3(lerpf(-8.0 - 30.0 * run if _tool else 0.0, -26.0 - _hit() * 28.0, _busy()), 0.0, 0.0))


## Avance le geste de fabrication ; à chaque coup, le bruit et les éclats.
func _work(delta: float) -> void:
	_craft_left -= delta
	_craft_weight = move_toward(_craft_weight, 1.0 if _craft_left > 0.0 else 0.0, delta * 4.0)
	if _craft_left <= 0.0:
		return
	_craft_beat += delta / float(_craft.period)
	if _craft_beat >= 1.0:
		_craft_beat = fmod(_craft_beat, 1.0)
		var at := global_transform * Vector3(0.0, 1.05 - CROUCH_M * _crouch, -0.42)
		if _craft.sound != "":
			Sounds.play_at(get_parent(), _craft.sound, at, 25.0, _craft.db)
		if _craft.burst != "":
			Burst.spawn(get_parent(), _craft.burst, at, Vector3.UP, 0.05, _craft.amount * 0.6)


## Les deux avant-bras devant soi ; la main droite martèle, ou noue.
func _craft_arms() -> void:
	if _craft_weight <= 0.0:
		return
	var lifted := sin(clampf(_craft_beat, 0.0, 1.0) * PI) # 0 : le coup porte, 1 : bras levé
	var reach := 46.0 if _craft.tool != "" else 10.0
	var weight := smoothstep(0.0, 1.0, _craft_weight)
	for side: String in SurvivorRig.SIDES:
		var out: float = SurvivorRig.SIDES[side]
		var up := lifted if side == "r" else 0.0
		_rig.blend("upper_arm_" + side, Vector3(16.0 + up * reach * 0.6, 0.0, -out * (ARMS_DOWN_DEG + 4.0)), weight)
		_rig.blend("forearm_" + side, Vector3(46.0 + up * reach, out * 26.0, 0.0), weight)
	_rig.blend("head", Vector3(-20.0, 0.0, 0.0), weight)


## Le poing se ferme sur l'objet, ou pour courir.
func _fingers() -> void:
	var right := 1.0 if _tool else _gait.running * 0.7
	_rig.turn("fingers_r", Vector3(0.0, 0.0, -62.0 * right))
	_rig.turn("tips_r", Vector3(0.0, 0.0, -70.0 * right))
	var left := maxf(_gait.running * 0.7, _craft_weight * 0.8)
	_rig.turn("fingers_l", Vector3(0.0, 0.0, 62.0 * left))
	_rig.turn("tips_l", Vector3(0.0, 0.0, 70.0 * left))


## Le sac suit avec un temps de retard, comme au bout d'un ressort.
func _sway_pack(delta: float, amount: float) -> void:
	var goal := _gait.bounce() * amount * 70.0 + _landing * 5.0 - _air * 3.0
	_pack.y += ((goal - _pack.x) * 160.0 - _pack.y * 14.0) * minf(delta, 0.03)
	_pack.x = clampf(_pack.x + _pack.y * minf(delta, 0.03), -8.0, 8.0)
	_rig.turn("pack", Vector3(_pack.x, 0.0, _gait.swing() * 1.6 * amount))


## Le geste : l'impact est annoncé à l'instant 0, puis l'outil remonte et attend le coup suivant.
## 1 : abattu, -1 : levé.
func _hit() -> float:
	if _strike >= STRIKE_SECONDS:
		return 0.0
	var raised := lerpf(1.0, -1.0, smoothstep(0.16, 0.52, _strike))
	return raised * smoothstep(0.0, 0.08, _strike) * _busy()


func _busy() -> float:
	return smoothstep(0.0, 0.07, _strike) * (1.0 - smoothstep(0.85, STRIKE_SECONDS, _strike))
