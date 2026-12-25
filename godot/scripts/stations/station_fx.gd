class_name StationFx
## Un poste qu'on pose ou qu'on reprend : il se tasse au sol dans un nuage de poussière.

const DROP_M := 0.22
const DROP_SECONDS := 0.13
const PUFFS := 7
const WIDTH_M := {"forge": 1.15, "workbench": 0.75, "cartography_table": 0.8, "sleeping_bag": 0.8, "campfire": 0.5, "terminal": 0.6}
const DEFAULT_WIDTH_M := 0.45


## `view` vient d'être placé dans le monde : il tombe des mains, s'écrase un peu, puis se redresse.
static func settle(view: Node3D, key: String) -> void:
	var body: Node3D = view.get_child(0)
	body.position.y = DROP_M
	var tween := body.create_tween()
	tween.tween_property(body, "position:y", 0.0, DROP_SECONDS).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_callback(func() -> void: _land(view, key))
	tween.tween_property(body, "scale", Vector3(1.05, 0.88, 1.05), 0.06)
	tween.tween_property(body, "scale", Vector3.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Repris : il ne reste qu'un nuage à sa place.
static func vanish(view: Node3D, key: String) -> void:
	_ring(view, key, 0.6)
	Burst.spawn(view.get_parent(), "dust", view.global_position + Vector3.UP * 0.4, Vector3.UP, 0.3, 0.5)


static func _land(view: Node3D, key: String) -> void:
	_ring(view, key, 1.0)
	Sounds.play_at(view.get_parent(), "atterrit", view.global_position, 30.0)
	Game.shake.emit(view.global_position, 0.35 if key == "forge" else 0.15)


## La poussière s'échappe tout autour, au ras du sol.
static func _ring(view: Node3D, key: String, amount: float) -> void:
	var width: float = WIDTH_M.get(key, DEFAULT_WIDTH_M)
	for i in PUFFS:
		var angle := TAU * i / PUFFS
		var out := view.global_basis * Vector3(cos(angle), 0.0, sin(angle) * 0.65)
		var at := view.global_position + out * width + Vector3.UP * 0.1
		Burst.spawn(view.get_parent(), "ground_dust", at, (out.normalized() + Vector3.UP * 0.25).normalized(), 0.12, amount)
