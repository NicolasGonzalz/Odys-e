class_name ResourceFx
## Ce que l'on voit quand on récolte : la ressource encaisse le coup, puis l'arbre tombe, le rocher se brise,
## le caillou saute dans la main. Seulement de l'affichage : le serveur a déjà décidé.

const STRIKE_HEIGHT_M := 1.15 # où la hache mord le tronc
const TREE_CROWN_M := 4.5
const FALL_SECONDS := 1.9
const FALL_DEG := 86.0
const LIE_SECONDS := 2.2
const FADE_SECONDS := 1.0
const GROW_SECONDS := 1.4

## Forme -> [éclats, hauteur du coup (m), rayon où il porte (m), balancement (°)].
const HITS := {
	"tree": ["wood", STRIKE_HEIGHT_M, 0.32, 1.3],
	"rock": ["stone", 0.55, 0.62, 1.2],
	"vein": ["ore", 0.7, 0.7, 1.0],
	"bush": ["leaves", 0.5, 0.35, 9.0],
	"crate": ["wood", 0.55, 0.45, 1.5],
	"cabinet": ["metal", 1.1, 0.35, 1.0],
	"shelf": ["dust", 1.0, 0.3, 1.0],
	"pebble": ["dust", 0.08, 0.05, 0.0],
	"log": ["wood", 0.15, 0.1, 0.0],
}


## Un coup porté depuis `from` (monde) avec l'objet `tool` : éclats vers le joueur, et la ressource vacille.
static func strike(view: Node3D, shape: String, from: Vector3, tool := "") -> void:
	var hit: Array = HITS.get(shape, ["dust", 0.5, 0.3, 1.0])
	var toward := _flat(from - view.global_position)
	var at: Vector3 = view.global_position + toward * hit[2] + Vector3.UP * hit[1]
	Burst.spawn(view.get_parent(), hit[0], at, (toward + Vector3.UP * 0.6).normalized(), 0.06, 0.35 if hit[0] == "dust" else 1.0)
	if shape == "tree":
		Burst.spawn(view.get_parent(), "leaves", view.global_position + Vector3.UP * TREE_CROWN_M, Vector3.DOWN, 1.6, 0.6)
	HarvestSounds.strike(view.get_parent(), shape, tool, at)
	var body: Node3D = view.get_node("Body")
	if FurnitureLooks.has(shape):
		FurnitureLooks.open(body)
	_wobble(view, body, toward, hit[3])


## La ressource vient d'être épuisée : `view`, encore entière, joue sa fin puis disparaît.
static func finish(view: Node3D, shape: String, from: Vector3) -> void:
	HarvestSounds.finish(view.get_parent(), shape, view.global_position)
	match shape:
		"tree":
			_fell(view, _flat(view.global_position - from))
		"rock", "vein":
			_shatter(view, "stone" if shape == "rock" else "ore")
		"bush":
			Burst.spawn(view.get_parent(), "leaves", view.global_position + Vector3.UP * 0.5, Vector3.UP, 0.4, 1.6)
			view.queue_free()
		_:
			view.queue_free()


## La repousse : la ressource sort de terre.
static func grow(view: Node3D) -> void:
	var body: Node3D = view.get_node("Body")
	body.scale = Vector3.ONE * 0.15
	body.create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(body, "scale", Vector3.ONE, GROW_SECONDS)


## Un objet récolté vole jusqu'à `target` (un Callable qui donne sa position du moment).
static func fly_to(parent: Node3D, model_path: String, from: Vector3, target: Callable) -> void:
	var item := Models.instantiate(model_path) if model_path != "" else null
	if item == null:
		return
	item.scale *= 0.7
	parent.add_child(item)
	item.global_position = from
	var spin := randf_range(-4.0, 4.0)
	var move := func(t: float) -> void:
		item.global_position = from.lerp(target.call(), t * t) + Vector3.UP * 0.7 * sin(t * PI)
		item.rotation = Vector3(t * 3.0, t * spin, 0.0)
	var tween := item.create_tween()
	tween.tween_method(move, 0.0, 1.0, 0.5)
	tween.parallel().tween_property(item, "scale", item.scale * 0.35, 0.18).set_delay(0.32)
	tween.tween_callback(item.queue_free)


# --- Détails ------------------------------------------------------------------------------------

static func _flat(direction: Vector3) -> Vector3:
	direction.y = 0.0
	return direction.normalized() if direction.length() > 0.01 else Vector3.FORWARD


## Balancement amorti autour du pied, dans le sens du coup.
static func _wobble(view: Node3D, body: Node3D, toward: Vector3, degrees: float) -> void:
	if degrees <= 0.0:
		return
	if body.has_meta("wobble") and (body.get_meta("wobble") as Tween).is_valid():
		(body.get_meta("wobble") as Tween).kill()
	var axis := (view.global_basis.inverse() * Vector3.UP.cross(-toward)).normalized()
	var sway := func(t: float) -> void:
		body.basis = Basis(axis, deg_to_rad(degrees) * sin(t * 19.0) * exp(-t * 5.0))
	var tween := body.create_tween()
	tween.tween_method(sway, 0.0, 0.9, 0.9)
	body.set_meta("wobble", tween)


## L'arbre craque, penche de plus en plus vite, frappe le sol, rebondit à peine, puis s'efface.
static func _fell(view: Node3D, away: Vector3) -> void:
	var body: Node3D = view.get_node("Body")
	if body.has_meta("wobble"):
		(body.get_meta("wobble") as Tween).kill()
	var world := view.get_parent()
	var axis := (view.global_basis.inverse() * Vector3.UP.cross(away)).normalized()
	var lean := func(degrees: float) -> void: body.basis = Basis(axis, deg_to_rad(degrees))
	var at := view.global_position
	Burst.spawn(world, "wood", at + Vector3.UP * 0.4, Vector3.UP, 0.25, 1.5)
	_swap_for_felled(body)
	var tween := view.create_tween()
	tween.tween_method(lean, 0.0, 4.0, 0.45).set_trans(Tween.TRANS_SINE)
	tween.tween_method(lean, 4.0, FALL_DEG, FALL_SECONDS - 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tween.parallel().tween_property(body, "position", view.global_basis.inverse() * away * 0.45 + Vector3.UP * 0.3, FALL_SECONDS - 0.45).set_ease(Tween.EASE_IN)
	tween.tween_callback(_land.bind(world, at, away))
	tween.tween_method(lean, FALL_DEG, FALL_DEG - 3.0, 0.14).set_ease(Tween.EASE_OUT)
	tween.tween_method(lean, FALL_DEG - 3.0, FALL_DEG, 0.16).set_ease(Tween.EASE_IN)
	tween.tween_interval(LIE_SECONDS)
	_fade(view, tween)


## Le tronc se sépare de sa souche (déjà affichée dessous).
static func _swap_for_felled(body: Node3D) -> void:
	var felled := ResourceLooks.build_felled_tree()
	if felled == null:
		return
	for child in body.get_children():
		body.remove_child(child)
		child.queue_free()
	body.add_child(felled)
	body.position.y = ResourceLooks.TREE_CUT_M


## Le choc : poussière tout le long du tronc, feuilles arrachées, sol qui tremble.
static func _land(world: Node3D, at: Vector3, away: Vector3) -> void:
	for k in 4:
		Burst.spawn(world, "dust", at + away * (1.2 + k * 1.3) + Vector3.UP * 0.2, Vector3.UP, 0.7, 0.8)
	Burst.spawn(world, "leaves", at + away * 4.6 + Vector3.UP * 0.8, Vector3.UP, 1.6, 3.0)
	HarvestSounds.trunk_lands(world, at + away * 3.0)
	Game.shake.emit(at + away * 3.0, 1.0)


static func _fade(view: Node3D, tween: Tween) -> void:
	var parts := view.find_children("*", "GeometryInstance3D", true, false)
	var vanish := func(amount: float) -> void:
		for part: GeometryInstance3D in parts:
			part.transparency = amount
	tween.tween_method(vanish, 0.0, 1.0, FADE_SECONDS)
	tween.tween_callback(view.queue_free)


## Le rocher se tasse en gravats.
static func _shatter(view: Node3D, kind: String) -> void:
	var world := view.get_parent()
	var at := view.global_position + Vector3.UP * 0.35
	Burst.spawn(world, kind, at, Vector3.UP, 0.5, 2.5)
	Burst.spawn(world, "dust", at, Vector3.UP, 0.5, 0.7)
	Game.shake.emit(at, 0.35)
	var body: Node3D = view.get_node("Body")
	var tween := view.create_tween().set_ease(Tween.EASE_IN)
	tween.tween_property(body, "scale", Vector3(1.1, 0.2, 1.1), 0.16)
	tween.tween_callback(view.queue_free)
