class_name DrillerBody
extends BossBody
## Le Foreur (art/blender/boss/foreur.py) : la foreuse, la queue, et ce moteur brûlant à l'arrière.

const HEAT := Color(1.0, 0.36, 0.08)
const EYES := Color(1.0, 0.25, 0.10)
const FROST := Color(0.86, 0.93, 1.0, 0.8)
## [instant, devant, à droite] : même tableau que `ice` dans server/src/boss/sheets/Foreur.cpp.
const ICE := [[1.9, 5.0, 0.0], [2.1, 8.0, 4.0], [2.3, 8.0, -4.0], [2.5, 1.0, 6.5], [2.7, 1.0, -6.5], [2.9, 11.0, 0.5], [3.1, -6.5, 3.5], [3.3, -6.5, -3.5]]
const ICE_REACH := 1.7
const TRUNK := "corps_2" # l'os du corps : Godot le renomme, son maillage s'appelle déjà « corps »

var _engine: Light3D


func _model_name() -> String:
	return "foreur"


func _furnish() -> void:
	_engine = _lamp(Vector3(-1.9, 2.2, 0.0), HEAT, 3.0, 6.0, 0.0, TRUNK)
	_lamp(Vector3(2.0, 3.3, 0.0), EYES, 6.0, 16.0, 26.0, "tete")
	_loop("foreur_foreuse", 60.0)


func core() -> Vector3:
	return _bone_at(TRUNK) - forward() * 2.0 + Vector3.UP * 0.2


func _process(delta: float) -> void:
	super(delta)
	var bare := moves.current in ["ouvre_debut", "ouvert"]
	_engine.light_energy = awake * (9.0 + 3.0 * sin(moves.time() * TAU * 2.0) if bare else 3.0)
	_loops["foreur_foreuse"].stream_paused = awake < 0.5 or bare or moves.current == "mort"


func _sounds() -> Dictionary:
	return {"allume": ["robot_volets", NEAR, 0.0], "verins": ["robot_verin", NEAR, 0.0], "rugit": ["foreur_elan", FAR, 0.5], "pas": ["foreur_pas", 55.0, 0.08], "cale": ["robot_eteint", NEAR, 0.0],
		"s_affaisse": ["robot_choc", NEAR, 0.4], "vapeur": ["robot_vapeur", NEAR, 0.0], "choc": ["robot_choc", NEAR, 0.7], "explose": ["robot_explose", FAR, 0.8], "s_effondre": ["robot_bouclier", FAR, 0.8],
		"elan": ["foreur_elan", FAR, 0.0], "leve": ["robot_verin", NEAR, 0.0], "fauche": ["mere_fauche", NEAR, 0.2], "alarme": ["foreur_elan", FAR, 0.0], "racle": ["robot_racle", NEAR, 0.0], "cogne": ["foreur_cogne", FAR, 0.5],
		"impact": ["foreur_mord", FAR, 0.8]}


func _show_event(event: String) -> void:
	match event:
		"impact": _bite()
		"racle": BossFx.snow(get_parent(), ground(2.5, 2.5), 0.6)
		"vapeur": BossFx.steam(get_parent(), core(), -forward())
		"choc": Burst.spawn(get_parent(), "ice", ground(4.0) + Vector3.UP * 1.5, -forward(), 0.8, 2.0)
		"explose": Burst.spawn(get_parent(), "metal", core(), -forward(), 0.5, 4.0)
		"s_effondre": BossFx.shockwave(get_parent(), ground(), 6.0, 0.6, FROST, "snow")
		"cogne": _knock()


## La foreuse mord le sol (séisme) ou le vide devant elle.
func _bite() -> void:
	var at := ground(4.4)
	Burst.spawn(get_parent(), "ice", at + Vector3.UP * 0.4, Vector3.UP, 0.6, 2.0)
	if moves.current == "seisme":
		BossFx.shockwave(get_parent(), at, 17.0, 1.1, FROST, "snow", true)


## Le deuxième coup fait tout tomber ; au premier, il ne pleut que de la neige.
func _knock() -> void:
	Burst.spawn(get_parent(), "snow", _bone_at("queue_3") + Vector3.UP, Vector3.DOWN, 1.5, 1.0)
	if moves.time() < 1.2:
		return
	for spot: Array in ICE:
		BossIcefall.drop(get_parent(), ground(spot[1], spot[2]), spot[0] - moves.time(), ICE_REACH)
