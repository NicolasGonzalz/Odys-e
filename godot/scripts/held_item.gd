class_name HeldItem
extends Node3D
## L'objet tenu, vu à la 1re personne, et son geste. Clic gauche maintenu : l'outil frappe
## en boucle ; le serveur dit quand le coup porte (Game.session.resource_struck) et le geste se cale dessus.

const REST := Vector3(0.30, -0.30, -0.52)
const HIDDEN := Vector3(0.30, -0.75, -0.40)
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
const RANGED := ["bow", "crossbow", "pistol", "shotgun"] # ne frappent pas : ils reculent

var _hand: Node3D
var _arm := FirstPersonArm.new()
var _tool: Node3D
var _key := "?"
var _models := {} # clé d'objet -> modèle
var _angle := REST_DEG
var _reach := 0.0
var _clock := -1.0 # avancement du coup, < 0 : au repos
var _period := DEFAULT_PERIOD
var _since_strike := 10.0
var _bob := 0.0
var _recoil := 0.0 # 1 au départ du coup, puis revient à 0


func _ready() -> void:
	_hand = Node3D.new()
	_hand.position = HIDDEN
	add_child(_hand)
	add_child(_arm)
	_arm.attach(_hand, REST)
	for item: Dictionary in Game.catalog.get_items():
		_models[item.key] = item.model
	Game.session.resource_struck.connect(_on_struck)
	Game.session.boss_hit.connect(func(_boss: int, player: int, _kind: int, _damage: int) -> void: _on_struck(0, player))
	Game.session.weapon_fired.connect(_on_fired)


## `striking` : le bouton est tenu ; `speed` : vitesse au sol (m/s).
## `busy` : les mains fabriquent, l'objet reste rangé.
func animate(delta: float, striking: bool, speed: float, busy := false) -> void:
	_show_item(Game.held_key())
	_since_strike += delta
	_recoil = move_toward(_recoil, 0.0, delta * 4.0)
	_advance(delta, striking and not RANGED.has(_key))
	var pose := _pose() if ToolGrip.has_handle(_key) else _reach_out()
	if RANGED.has(_key):
		pose = Vector2(14.0, -0.12) * _recoil
	var follow := minf(1.0, delta * (EASE if _clock < 0.0 else 60.0))
	_angle = lerpf(_angle, pose.x, follow)
	_reach = lerpf(_reach, pose.y, follow)
	_bob += delta * speed * 2.2
	var sway := Vector3(cos(_bob) * 0.008, -absf(sin(_bob)) * 0.012, 0.0) * minf(speed / 4.0, 1.5)
	var place := HIDDEN if busy or (_tool == null and _clock < 0.0) else REST # mains vides : le bras ne sort que pour agir
	var goal := place + sway + Vector3(-_reach * 0.7, _reach * 0.35, -_reach)
	_hand.position = _hand.position.lerp(goal, minf(1.0, delta * 14.0))
	_hand.basis = _swing_basis(_angle)
	_arm.follow(_hand)
	visible = not (busy and _hand.position.distance_to(HIDDEN) < 0.05) # rien ne dépasse pendant l'ouvrage


## Sans outil, la main ne frappe pas : elle se tend puis revient.
func _reach_out() -> Vector2:
	var out := 0.0 if _clock < 0.0 else exp(-_clock * 5.0)
	return Vector2(REST_DEG - 14.0 * out, 0.14 * out)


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


func _on_fired(player: int, _item: String) -> void:
	if player == Game.connection.get_player_id():
		_recoil = 1.0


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
	_hand.position = HIDDEN # le nouvel objet remonte dans la main
	if _tool:
		_tool.queue_free()
		_tool = null
	var model := Models.instantiate(_models.get(key, "")) if _models.get(key, "") != "" else null
	if model:
		_tool = ToolGrip.hold(key, model)
		_hand.add_child(_tool)
		Sounds.play_self("sort_objet", -4.0)
	for part: GeometryInstance3D in _hand.find_children("*", "GeometryInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
