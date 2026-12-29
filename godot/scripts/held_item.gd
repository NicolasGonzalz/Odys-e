class_name HeldItem
extends Node3D
## L'objet tenu, vu à la 1re personne, et son geste. Clic gauche maintenu : l'outil frappe
## en boucle ; le serveur dit quand le coup porte (Game.session.resource_struck) et le geste se cale dessus.

const HIDDEN := Vector3(0.30, -0.75, -0.40)
const MIRROR := Basis(Vector3(-1, 0, 0), Vector3.UP, Vector3.BACK) # la main gauche est la droite en miroir
const EASE := 22.0
const DEFAULT_PERIOD := 0.75
const SLOWEST_HIT := 3.2 # secondes : un arbre à mains nues, un coup toutes les 3 s
const RESUME_AT := 0.62 # premier coup : l'outil est déjà presque levé

## Le geste d'un coup, de l'impact (0) au suivant (1) : [instant, inclinaison (°, avant < 0), avancée (m)].
const SWING := [[0.0, -66.0, 0.16], [0.10, -58.0, 0.12], [0.35, -18.0, 0.02], [0.68, 34.0, -0.06], [0.86, 40.0, -0.07], [1.0, -66.0, 0.16]]
const WHOOSH_AT := 0.86 # l'outil redescend : on entend l'air
const REST_DEG := -14.0
const ROLL_DEG := -28.0 # le plan du geste penche : du haut à droite vers le centre de la vue
const AIM_DEG := 20.0
const MOUTH_AT := Vector3(0.03, -0.20, -0.36)
const MOUTH_DEG := 62.0 # le goulot bascule vers soi
const MOUTH_SECONDS := 0.85
const RANGED := ["bow", "crossbow", "pistol", "shotgun"] # ne frappent pas : ils reculent

var _hand: Node3D
var _arm := FirstPersonArm.new()
var _left := Node3D.new()
var _left_arm := FirstPersonArm.new()
var _grip := GripPose.new()
var _tool: Node3D
var _key := "?"
var _models := {} # clé d'objet -> modèle
var _angle := REST_DEG
var _reach := 0.0
var _clock := -1.0 # avancement du coup, < 0 : au repos
var _period := DEFAULT_PERIOD
var _since_strike := 10.0
var _bob := 0.0
var _pace := 0.0 # vitesse au sol, m/s
var _mouth := 0.0 # secondes restantes du geste de manger ou de boire
var _tipped := 0.0 # 0 : tenu normalement, 1 : porté à la bouche
var _rig: WeaponRig # l'arme tenue, si elle a des pièces mobiles
var _gesture := ReloadGesture.new()
var _carving := CarveGesture.new()
var _just_loaded := 0.0 # le geste est fini : pleine, même si le serveur ne l'a pas encore dit
var _recoil := 0.0 # 1 au départ du coup, puis revient à 0


func _ready() -> void:
	_hand = Node3D.new()
	_hand.position = HIDDEN
	add_child(_hand)
	add_child(_arm)
	_arm.attach(_hand, GripPose.HANDLE_AT)
	var mirror := Node3D.new()
	mirror.basis = MIRROR
	add_child(mirror)
	mirror.add_child(_left)
	mirror.add_child(_left_arm)
	_left_arm.attach(_left, GripPose.HANDLE_AT)
	for item: Dictionary in Game.catalog.get_items():
		_models[item.key] = item.model
	Game.session.resource_struck.connect(_on_struck)
	Game.session.boss_hit.connect(func(_boss: int, player: int, _kind: int, _damage: int) -> void: _on_struck(0, player))
	Game.session.animal_hit.connect(_on_animal_hit)
	Game.session.weapon_fired.connect(_on_fired)
	Game.session.weapon_reloading.connect(_on_reloading)


## `striking` : le bouton est tenu ; `speed` : vitesse au sol (m/s).
## `busy` : les mains fabriquent, l'objet reste rangé.
func animate(delta: float, striking: bool, speed: float, busy := false) -> void:
	_mouth = maxf(0.0, _mouth - delta)
	if _mouth == 0.0: # la gourde ne se vide qu'une fois bue
		_show_item(Game.held_key())
	_since_strike += delta
	_recoil = move_toward(_recoil, 0.0, delta * 4.0)
	_work_weapon(delta)
	_carving.advance(delta)
	_advance(delta, striking and not RANGED.has(_key) and not _carving.is_playing())
	var pose := _pose() if ToolGrip.has_handle(_key) else _reach_out()
	if RANGED.has(_key):
		pose = Vector2(14.0, -0.12) * _recoil
	var follow := minf(1.0, delta * (EASE if _clock < 0.0 else 60.0))
	_angle = lerpf(_angle, pose.x, follow)
	_reach = lerpf(_reach, pose.y, follow)
	_bob += delta * speed * 2.2
	_pace = speed
	var sway := Vector3(cos(_bob) * 0.008, -absf(sin(_bob)) * 0.012, 0.0) * minf(speed / 4.0, 1.5)
	var place := HIDDEN if busy or (_tool == null and _clock < 0.0) else _grip.at # mains vides : le bras ne sort que pour agir
	if _mouth > 0.0:
		place = MOUTH_AT
	var handling := _gesture.gun()
	var goal := place + sway + handling.origin + Vector3(-_reach * 0.7, _reach * 0.35, -_reach)
	_hand.position = _hand.position.lerp(goal, minf(1.0, delta * 14.0))
	_tipped = move_toward(_tipped, 1.0 if _mouth > 0.2 else 0.0, delta * 5.0)
	var to_mouth := Basis(Vector3.RIGHT, deg_to_rad(MOUTH_DEG))
	_hand.basis = (_held_basis() * handling.basis).slerp(to_mouth, smoothstep(0.0, 1.0, _tipped))
	if _carving.is_playing():
		_hand.transform = _hand.transform.interpolate_with(_carving.right(), _carving.weight())
	_arm.follow(_hand)
	_follow_left()
	visible = not (busy and _hand.position.distance_to(HIDDEN) < 0.05) # rien ne dépasse pendant l'ouvrage


## À quel point il est penché sur la bête qu'il dépèce (0 à 1).
func stoop() -> float:
	return _carving.weight()


func bring_to_mouth() -> void:
	_mouth = MOUTH_SECONDS


## Sans outil, la main ne frappe pas : elle se tend puis revient.
func _reach_out() -> Vector2:
	var out := 0.0 if _clock < 0.0 else exp(-_clock * 5.0)
	return Vector2(REST_DEG - 14.0 * out, 0.14 * out)


## Un manche suit le plan de frappe ; le reste garde sa pose et ne fait que s'incliner.
func _held_basis() -> Basis:
	if _grip.swings:
		return _swing_basis(_angle)
	return _grip.turn * Basis(Vector3.RIGHT, deg_to_rad(_angle if RANGED.has(_key) else _angle - REST_DEG))


## La main gauche reste sur l'objet, où qu'aille la droite.
func _follow_left() -> void:
	var handling := _gesture.is_playing()
	_left_arm.get_parent().visible = handling or _grip.left_hand != "" or _carving.is_playing() or _tool != null
	if _carving.is_playing():
		_press_left()
		return
	if handling:
		_gesture.dress(_left_arm, _left)
	elif _grip.left_hand != "":
		_left_arm.shape(_grip.left_hand, Transform3D.IDENTITY)
	else:
		_rest_left()
		return
	var mirror := Transform3D(MIRROR, Vector3.ZERO)
	var rest := mirror * _hand.transform * mirror * _left_on_weapon()
	_left.transform = _gesture.left(rest, _mirrored_point) if handling else rest
	_left_arm.follow(_left)


## La main gauche libre se balance avec le pas, à contretemps de la droite.
func _rest_left() -> void:
	_left_arm.shape(GripPose.FREE, Transform3D.IDENTITY)
	var sway := Vector3(cos(_bob) * 0.008, absf(sin(_bob)) * 0.010, sin(_bob * 0.5) * 0.012) * minf(_pace / 4.0, 1.5)
	var drop := minf(0.0, _hand.position.y - _grip.at.y) # elle se range avec la droite
	_left.transform = Transform3D(Basis.from_euler(GripPose.FREE_TURN * (PI / 180.0)), GripPose.FREE_AT + sway + Vector3(0.0, drop, 0.0))
	_left_arm.follow(_left)


## La main gauche, à plat sur la bête ; elle entre et sort par le bas de la vue.
func _press_left() -> void:
	_left_arm.shape(GripPose.PALM, Transform3D.IDENTITY)
	_left.transform = Transform3D(Basis.IDENTITY, HIDDEN).interpolate_with(_carving.left(), _carving.weight())
	_left_arm.follow(_left)


## Un point de l'arme (WeaponRig.anchor), dans la vue en miroir de la main gauche.
func _mirrored_point(anchor: String) -> Vector3:
	return MIRROR * (ToolGrip.transform_in(_rig, _hand) * _rig.anchor(anchor))


## Où la main gauche tient l'objet ; elle suit la pompe.
func _left_on_weapon() -> Transform3D:
	var pulled := WeaponRig.PUMP_TRAVEL_M * _rig.pump if _rig else 0.0
	return _grip.left.translated(Vector3.BACK * pulled)


## Les pièces de l'arme : au repos, elles disent si elle est chargée ; sinon, elles suivent le geste.
func _work_weapon(delta: float) -> void:
	if _rig == null:
		return
	_just_loaded -= delta
	if not _gesture.is_playing():
		var ready := _just_loaded > 0.0 or Game.magazines.loaded(_key, Game.session.get_inventory()) > 0
		_rig.arrow = ready
		_rig.drawn = 1.0 if ready else 0.0
		_rig.drum = 0.0
		_rig.pump = 0.0
	if _gesture.advance(delta, _rig):
		_just_loaded = 0.5
	_rig.show_parts()


func _swing_basis(angle: float) -> Basis:
	var plane := Basis(Vector3.UP, deg_to_rad(AIM_DEG)) * Basis(Vector3.BACK, deg_to_rad(ROLL_DEG))
	return plane * Basis(Vector3.RIGHT, deg_to_rad(angle))


func _advance(delta: float, striking: bool) -> void:
	if _clock < 0.0:
		if striking:
			_clock = RESUME_AT
		return
	var before := _clock
	_clock += delta / _period
	if before < WHOOSH_AT and _clock >= WHOOSH_AT and ToolGrip.has_handle(_key):
		Sounds.play_self("souffle_outil", -4.0)
	if _clock >= 1.0:
		_clock = fmod(_clock, 1.0) if striking else -1.0
	elif not striking and _clock > 0.3 and _clock < RESUME_AT:
		_clock = -1.0


## (inclinaison, avancée) du geste en cours.
func _pose() -> Vector2:
	if _clock < 0.0:
		return Vector2(REST_DEG, 0.0)
	for i in range(1, SWING.size()):
		if _clock <= SWING[i][0]:
			var from: Array = SWING[i - 1]
			var to: Array = SWING[i]
			var t: float = (_clock - from[0]) / (to[0] - from[0])
			t = t * t if i == SWING.size() - 1 else smoothstep(0.0, 1.0, t) # le coup accélère
			return Vector2(lerpf(from[1], to[1], t), lerpf(from[2], to[2], t))
	return Vector2(REST_DEG, 0.0)


func _on_fired(player: int, item: String) -> void:
	if player != Game.connection.get_player_id():
		return
	_recoil = 1.0
	_just_loaded = 0.0
	if item == "shotgun" and item == _key:
		_gesture.start(ReloadMoves.SHOTGUN_PUMP, ReloadMoves.SHOTGUN_PUMP_SECONDS, ReloadMoves.SHOTGUN_PUMP_AT)


## Le serveur donne la durée ; changer d'objet interrompt le geste, comme chez lui.
func _on_reloading(player: int, item: String, seconds: float) -> void:
	if player == Game.connection.get_player_id() and item == _key and _rig and seconds > 0.0:
		_gesture.start(ReloadMoves.OF[item], seconds)


func _on_animal_hit(_animal: int, player: int, kind: int, _damage: int) -> void:
	if kind != AnimalBody.CARVED:
		_on_struck(0, player)
	elif player == Game.connection.get_player_id():
		_clock = -1.0
		_carving.start()


func _on_struck(_entity: int, player: int) -> void:
	if player != Game.connection.get_player_id() or RANGED.has(_key):
		return
	if _since_strike < SLOWEST_HIT + 0.4:
		_period = clampf(_since_strike, 0.25, SLOWEST_HIT) # la cadence du serveur, d'un coup à l'autre
	_since_strike = 0.0
	_clock = 0.0


func _show_item(key: String) -> void:
	if key == _key:
		return
	_key = key
	_gesture.stop()
	_carving.stop()
	_just_loaded = 0.0
	_hand.position = HIDDEN # le nouvel objet remonte dans la main
	if _tool:
		_tool.queue_free()
		_tool = null
	_rig = WeaponRig.create(key)
	var model: Node3D = _rig
	if model == null and _models.get(key, "") != "":
		model = Models.instantiate(_models[key])
	_grip = GripPose.of(key, model)
	_arm.shape(_grip.right_hand, _grip.right)
	if _grip.left_hand != "":
		_left_arm.shape(_grip.left_hand, Transform3D.IDENTITY)
	if model:
		_tool = _grip.object
		HeldLight.add_to(_tool, key)
		_hand.add_child(_tool)
		Sounds.play_self("sort_objet", -4.0)
	for part: GeometryInstance3D in _hand.find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
