class_name TruckBody
extends BossBody
## Le fourgon U-12 (art/blender/boss/fourgon.py) : un engin en pièces (caisse, roues, tourelle) qu'on anime ici, faute de
## squelette. Durées et instants : art/blender/boss/fourgon_moves.py.

const HEADLIGHT := Color(1.0, 0.9, 0.68)
const GAIA := Color(0.35, 1.0, 0.5)
const RED := Color(1.0, 0.12, 0.08)
const BLUE := Color(0.15, 0.35, 1.0)
const WAVE := Color(0.75, 0.85, 1.0, 0.5)
const DUST := Color(0.55, 0.50, 0.42, 0.7)
const WHEEL_RADIUS := 0.62
const SPIN_TURNS := 2.0 # tours du dérapage

var _parts := {} # nom -> Node3D
var _rests := {} # nom -> Transform3D
var _beacons: Array[OmniLight3D] = []
var _heart: Light3D
var _before := Vector3.ZERO
var _rolled := 0.0
var _speed := 0.0
var _clock := 0.0


func _model_name() -> String:
	return "fourgon"


func _furnish() -> void:
	for name: String in ["corps", "tourelle", "roue_0", "roue_1", "roue_2", "roue_3"]:
		_parts[name] = _model.find_child(name, true, false)
		_rests[name] = _parts[name].transform
	for side: float in [0.88, -0.88]:
		_lamp(Vector3(3.7, 1.55, side), HEADLIGHT, 14.0, 30.0, 24.0)
	_heart = _lamp(Vector3(3.3, 2.5, 0.0), GAIA, 0.5, 4.0)
	for side: float in [0.6, -0.6]:
		_beacons.append(_lamp(Vector3(0.9, 3.4, side), RED if side > 0.0 else BLUE, 4.0, 9.0) as OmniLight3D)
	_jet = BossJet.new("water", 23.0, 8.0)
	add_child(_jet)
	_loop("fourgon_eau", FAR, true)
	_loop("fourgon_ralenti", 70.0)
	_loop("fourgon_course", FAR)
	_before = global_position


func core() -> Vector3:
	return global_position + forward() * 3.3 + Vector3.UP * 1.9


func _mouth() -> Vector3:
	return _parts["tourelle"].global_position + forward() * 1.2 + Vector3.UP * 0.3


func _process(delta: float) -> void:
	super(delta)
	_clock += delta
	_measure(delta)
	_pose_body()
	_pose_wheels(delta)
	_pose_turret()
	_flash()
	var running := awake > 0.5 and not moves.current in ["ouvre_debut", "ouvert", "mort"]
	_loops["fourgon_ralenti"].stream_paused = not running or moves.current == "charge"
	_loops["fourgon_course"].stream_paused = moves.current != "charge"


## Sa vitesse, d'après le chemin parcouru : les roues tournent d'autant.
func _measure(delta: float) -> void:
	var moved := (global_position - _before).dot(forward())
	_before = global_position
	_speed = lerpf(_speed, moved / maxf(delta, 0.001), 0.2)


# --- La caisse ----------------------------------------------------------------------------------------

## [tangage (degrés, > 0 : le nez se lève), roulis, hauteur (m), tour sur place (tours)].
func _pose_body() -> void:
	var lean := _lean(moves.current, moves.time())
	var tremble := sin(_clock * 34.0) * 0.12 * awake + sin(_clock * 71.0) * 0.25 * clampf(absf(_speed) / 12.0, 0.0, 1.0)
	var turn := Basis(Vector3.BACK, deg_to_rad(lean[0] + tremble)) * Basis(Vector3.RIGHT, deg_to_rad(lean[1] + tremble * 0.6))
	for name: String in ["corps", "tourelle"]:
		_parts[name].transform = Transform3D(turn, Vector3.UP * lean[2]) * _rests[name]
	_model.rotation.y = FACING - TAU * lean[3]


func _lean(move: String, t: float) -> Array:
	match move:
		"eteint": return [-1.5, 1.0, -0.10, 0.0]
		"reveil": return [_bump(t, 1.2, 1.6, 2.2) * 5.0, sin(t * 26.0) * 1.2 * _bump(t, 1.1, 1.5, 2.6), 0.0, 0.0]
		"ouvre_debut": return [_bump(t, 0.0, 0.2, 0.7) * -4.0, sin(t * 21.0) * 2.0 * _bump(t, 0.0, 0.3, 1.2), -0.08 * _step(t, 0.6, 1.0), 0.0]
		"ouvert": return [-2.0, sin(t * TAU) * 0.5, -0.08, 0.0]
		"touche": return [-3.0 * _bump(t, 0.0, 0.12, 0.8), 6.0 * _bump(t, 0.0, 0.12, 0.8), 0.0, 0.0]
		"canon": return [2.0 * _bump(t, 1.2, 1.5, 4.5), sin(t * 41.0) * 0.5 * _bump(t, 1.2, 1.5, 4.4), 0.0, 0.0]
		"derapage":
			var spun := _step(t, 0.7, 1.75)
			return [0.0, 9.0 * _bump(t, 0.6, 1.1, 2.0), 0.0, SPIN_TURNS * spun]
		"racines": return [15.0 * _bump(t, 0.4, 1.2, 1.42) - 5.0 * _bump(t, 1.38, 1.46, 2.2), 0.0, 0.25 * _bump(t, 0.4, 1.2, 1.42), 0.0]
		"charge_elan": return [4.5 * _bump(t, 0.1, 1.0, 1.7), sin(t * 47.0) * 1.0, 0.0, 0.0]
		"charge": return [2.5, sin(t * TAU * 2.0) * 0.8, 0.0, 0.0]
		"charge_choc": return [-7.0 * _bump(t, 0.0, 0.12, 0.7), sin(t * 18.0) * 2.5 * _bump(t, 0.0, 0.1, 1.2), 0.0, 0.0]
		"sirene": return [sin(t * 55.0) * 0.6 * _bump(t, 1.2, 1.5, 3.2), 0.0, 0.0, 0.0]
		"mort":
			var sunk := _step(t, 2.6, 3.0)
			return [6.0 * _bump(t, 1.1, 1.3, 2.0) - 4.0 * sunk, sin(t * 13.0) * 3.0 * _bump(t, 0.0, 0.4, 2.6) + 7.0 * sunk, -0.38 * sunk, 0.0]
	return [0.0, 0.0, 0.0, 0.0]


## 0 avant `from`, 1 à `peak`, 0 après `until`, sans à-coup.
static func _bump(t: float, from: float, peak: float, until: float) -> float:
	return smoothstep(from, peak, t) * (1.0 - smoothstep(peak, until, t))


static func _step(t: float, from: float, until: float) -> float:
	return smoothstep(from, until, t)


# --- Les roues, la tourelle, les gyrophares -----------------------------------------------------------

func _pose_wheels(delta: float) -> void:
	var slipping := 22.0 if moves.current in ["charge_elan", "derapage"] else 0.0
	_rolled += (_speed + slipping) / WHEEL_RADIUS * delta
	for k in 4:
		var name := "roue_%d" % k
		var rest: Transform3D = _rests[name]
		_parts[name].transform = Transform3D(Basis(Vector3.BACK, -_rolled) * rest.basis, rest.origin)


func _pose_turret() -> void:
	var yaw := 0.0
	if moves.current == "canon":
		var t := moves.time()
		var swept := lerpf(50.0, -50.0, clampf(inverse_lerp(1.3, 4.2, t), 0.0, 1.0))
		yaw = swept * smoothstep(0.2, 1.1, t) * (1.0 - smoothstep(4.3, 5.0, t))
	elif awake > 0.5 and moves.current in ["repos", "roule"]:
		yaw = sin(_clock * 0.8) * 14.0
	_parts["tourelle"].transform *= Transform3D(Basis(Vector3.UP, -deg_to_rad(yaw)), Vector3.ZERO)


func _flash() -> void:
	var fast := 9.0 if moves.current in ["sirene", "charge_elan", "charge"] else 4.0
	for k in 2:
		_beacons[k].light_energy = awake * 7.0 * maxf(0.0, sin(_clock * fast + PI * k))
	var bare := moves.current in ["ouvre_debut", "ouvert"]
	_heart.light_energy = awake * (7.0 + 2.5 * sin(_clock * TAU) if bare else 0.5)


# --- Ce qu'on entend et ce qu'on voit -----------------------------------------------------------------

func _sounds() -> Dictionary:
	return {"allume": ["robot_volets", NEAR, 0.0], "moteur": ["fourgon_accelere", FAR, 0.1], "klaxonne": ["fourgon_klaxon", FAR, 0.0], "cale": ["robot_eteint", NEAR, 0.0], "capot": ["robot_volets", NEAR, 0.1],
		"vapeur": ["robot_vapeur", NEAR, 0.0], "ferme": ["robot_volets", NEAR, 0.0], "tole": ["robot_choc", NEAR, 0.2], "explose": ["robot_explose", FAR, 0.9], "s_effondre": ["robot_bouclier", FAR, 0.6],
		"s_eteint": ["robot_eteint", NEAR, 0.0], "vise": ["robot_verin", NEAR, 0.0], "accelere": ["fourgon_accelere", FAR, 0.1], "derape": ["fourgon_derape", FAR, 0.4], "leve": ["fourgon_racines", FAR, 0.0],
		"impact": ["mere_ecrase", FAR, 1.0], "phares": ["fourgon_klaxon", FAR, 0.0], "choc": ["robot_choc", FAR, 0.9], "sirene": ["fourgon_sirene", FAR, 0.0]}


func _show_event(event: String) -> void:
	match event:
		"vapeur", "capot": BossFx.steam(get_parent(), core(), (forward() + Vector3.UP).normalized())
		"eau_debut": _start_jet(1.3, 4.2, 50.0, -50.0, "fourgon_eau")
		"eau_fin": _stop_jet()
		"derape": BossFx.shockwave(get_parent(), ground(), 6.4, 0.8, DUST, "dust")
		"accelere": Burst.spawn(get_parent(), "dust", ground(-3.0), -forward(), 0.8)
		"impact": _whip()
		"onde": BossFx.shockwave(get_parent(), ground(), 26.0, 0.7, WAVE, "", true)
		"choc": Burst.spawn(get_parent(), "metal", global_position + forward() * 4.0 + Vector3.UP, -forward(), 0.6, 3.0)
		"explose": Burst.spawn(get_parent(), "spark", core(), Vector3.UP, 0.6, 5.0)
		"s_effondre": BossFx.shockwave(get_parent(), ground(), 5.0, 0.6, DUST, "dust")


func _whip() -> void:
	var at := ground(6.0)
	BossRoots.crown(get_parent(), at, 1.2, 7, 2.2)
	BossFx.shockwave(get_parent(), at, 13.0, 0.9, DUST, "earth", true)
