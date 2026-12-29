class_name MotherBody
extends BossBody
## La Mère des marais (art/blender/boss/mere_des_marais.py) : racines, spores, et ce cœur vert derrière ses côtes.

const GAIA := Color(0.35, 1.0, 0.5)
const SPORE := Color(1.0, 0.72, 0.3)
const GAS := Color(0.70, 0.66, 0.20, 0.55)
const EARTH := Color(0.40, 0.33, 0.22, 0.75)
const ROOT_FAN := [-26.0, 0.0, 26.0] # degrés, comme server/src/boss/sheets/Mere.cpp

var _heart: Light3D


func _model_name() -> String:
	return "mere_des_marais"


func _size() -> float:
	return 0.8 # le modèle fait 15,6 m


func _furnish() -> void:
	_lamp(Vector3(4.2, 9.4, 0.0), GAIA, 1.6, 8.0, 0.0, "tete")
	_lamp(Vector3(3.0, 10.5, 2.5), SPORE, 3.0, 8.0, 0.0, "poitrine")
	_heart = _lamp(Vector3(2.2, 8.0, 0.0), GAIA, 1.2, 7.0, 0.0, "poitrine")
	_jet = BossJet.new("spores", 24.0, 11.0)
	add_child(_jet)
	_loop("mere_souffle", FAR, true)


func core() -> Vector3:
	return _bone_at("coeur")


func _mouth() -> Vector3:
	return _bone_at("machoire") + forward() * 0.6 + Vector3.DOWN * 0.4


func _process(delta: float) -> void:
	super(delta)
	var bare := moves.current in ["ouvre_debut", "ouverte"]
	_heart.light_energy = awake * (6.0 + 3.0 * sin(moves.time() * TAU) if bare else 1.2)


func _sounds() -> Dictionary:
	return {"craque": ["mere_craque", NEAR, 0.0], "rugit": ["mere_rugit", FAR, 0.7], "rampe": ["mere_craque", NEAR, 0.05], "gemit": ["mere_gemit", FAR, 0.0], "ouvre": ["mere_cage", NEAR, 0.1],
		"bat": ["mere_coeur", NEAR, 0.1], "ferme": ["mere_cage", NEAR, 0.0], "leve": ["mere_gemit", NEAR, 0.0], "fauche": ["mere_fauche", FAR, 0.2], "impact": ["mere_ecrase", FAR, 1.1],
		"racines": ["mere_racines", FAR, 0.4], "inspire": ["mere_gemit", NEAR, 0.0], "enfle": ["mere_enfle", FAR, 0.0], "creve": ["mere_poches", FAR, 0.6], "cri": ["mere_cri", FAR, 1.0],
		"s_effondre": ["mere_tombe", FAR, 1.2]}


func _show_event(event: String) -> void:
	match event:
		"rampe": Burst.spawn(get_parent(), "earth", ground(randf_range(-2.5, 2.5), randf_range(-2.5, 2.5)), Vector3.UP, 1.0, 0.7)
		"racle": Burst.spawn(get_parent(), "earth", ground(6.0, 2.0), global_basis.x * -1.0, 1.5, 2.0)
		"impact": _slam()
		"racines": _send_roots()
		"souffle_debut": _start_jet(1.4, 4.2, -38.0, 38.0, "mere_souffle")
		"souffle_fin": _stop_jet()
		"creve": _burst_pods()
		"cri": _ripple()
		"s_effondre": _fall()


func _slam() -> void:
	var at := ground(5.5)
	BossFx.shockwave(get_parent(), at, 5.0, 0.45, EARTH, "earth")
	Burst.spawn(get_parent(), "earth", at, Vector3.UP, 2.0, 3.0)


func _send_roots() -> void:
	for turn: float in ROOT_FAN:
		BossRoots.run(get_parent(), global_position, forward().rotated(Vector3.UP, -deg_to_rad(turn)), 9.0, 38.0, 1.3)


func _burst_pods() -> void:
	for n in 6:
		Burst.spawn(get_parent(), "spores", _bone_at("poche_%d" % n), (_bone_at("poche_%d" % n) - _bone_at("poitrine")).normalized(), 0.5, 1.0)
	BossFx.shockwave(get_parent(), ground(), 17.0, 1.1, GAS, "spores", true)


func _ripple() -> void:
	BossFx.shockwave(get_parent(), ground(), 28.0, 1.4, EARTH, "earth", true)
	for step in 5:
		var reach := 4.5 + 5.0 * step
		get_tree().create_timer(0.05 + 1.4 * reach / 28.0).timeout.connect(BossRoots.crown.bind(get_parent(), global_position, reach, 10 + 4 * step, 1.1))


func _fall() -> void:
	BossFx.shockwave(get_parent(), ground(3.0), 9.0, 0.8, EARTH, "earth")
	Burst.spawn(get_parent(), "spores", core(), Vector3.UP, 2.0, 3.0)
	Burst.spawn(get_parent(), "leaves", core(), Vector3.UP, 3.0, 4.0)
