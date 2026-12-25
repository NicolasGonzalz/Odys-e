class_name DecontaminatorBody
extends BossBody
## Le Décontamineur (art/blender/boss/decontamineur.py) : sa lance, ses griffes, et le hublot fragile de sa cuve, dans son dos.

const SPORE := Color(1.0, 0.72, 0.3)
const GAS := Color(0.62, 0.78, 0.22, 0.55)

var _tank: Light3D


func _model_name() -> String:
	return "decontamineur"


func _furnish() -> void:
	_lamp(Vector3(1.3, 4.0, 0.0), SPORE, 1.2, 3.0, 0.0, "tete")
	_tank = _lamp(Vector3(-1.9, 3.1, 0.0), SPORE, 1.6, 3.5, 0.0, "cuve")
	_jet = BossJet.new("acid", 9.5, 10.0)
	add_child(_jet)
	_loop("deconta_jet", NEAR, true)


func core() -> Vector3:
	return _bone_at("cuve") - forward() * 0.7 + Vector3.UP * 0.8


func _mouth() -> Vector3:
	return _bone_at("lance") + forward() * 1.9


func _process(delta: float) -> void:
	super(delta)
	var bare := moves.current in ["ouvre_debut", "ouvert"]
	_tank.light_energy = awake * (5.0 + 2.0 * sin(moves.time() * TAU) if bare else 1.6)


func _sounds() -> Dictionary:
	return {"souffle": ["deconta_souffle", 40.0, 0.0], "rugit": ["deconta_grogne", NEAR, 0.2], "pas": ["deconta_pas", 45.0, 0.08], "tousse": ["deconta_tousse", NEAR, 0.0], "genou": ["deconta_pas", NEAR, 0.25],
		"grogne": ["deconta_grogne", NEAR, 0.0], "pompe": ["deconta_pompe", NEAR, 0.0], "leve": ["deconta_souffle", 40.0, 0.0], "griffe": ["deconta_griffe", 50.0, 0.1], "choc": ["deconta_tombe", NEAR, 0.4],
		"valve": ["deconta_pompe", NEAR, 0.0], "nuage": ["deconta_nuage", NEAR, 0.4], "s_effondre": ["deconta_tombe", NEAR, 0.6], "fuit": ["deconta_nuage", NEAR, 0.0]}


func _show_event(event: String) -> void:
	match event:
		"genou": Burst.spawn(get_parent(), "ground_dust", ground(), Vector3.UP, 0.8)
		"tousse": Burst.spawn(get_parent(), "spores", _bone_at("tete") + forward() * 0.6, forward(), 0.15, 0.3)
		"jet_debut": _start_jet(1.2, 3.4, 42.0, -42.0, "deconta_jet")
		"jet_fin": _stop_jet()
		"choc": Burst.spawn(get_parent(), "dust", ground(1.0), forward(), 0.6)
		"nuage": BossFx.shockwave(get_parent(), ground(), 8.0, 0.8, GAS, "spores", true)
		"fuit": Burst.spawn(get_parent(), "spores", core(), Vector3.UP, 0.5, 2.0)
