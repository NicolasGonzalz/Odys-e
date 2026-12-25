class_name ArenaGates
extends Node3D
## Les arènes qui se ferment : ronces, barrières, grille, éboulement, chacune avec son mouvement et son bruit. Affichage
## seulement : le mur invisible vient de l'enceinte (shared/src/sim/Enclosure.cpp), qu'on franchit pour entrer, jamais pour
## sortir ; la fermeture s'écarte donc devant celui qui arrive de dehors. Le blizzard de la Sentinelle : snow_air.gd.

const MAKERS := {1: "_brambles", 2: "_portcullis", 3: "_barriers", 4: "_rockfall"}
const SOUNDS := {0: "arene_blizzard", 1: "arene_ronces", 2: "arene_grille", 3: "arene_barriere", 4: "arene_eboulement"}
const REACH := 200.0
const COME_IN_M := 7.0 # à cette distance, elle s'écarte
const LOOK_SECONDS := 0.2

## Tracés de tools/worldgen/odyssee_world/arenas.py (_root_circle, _square).
const ROOTS_M := 43.0
const BREACH_DEG := 198.0
const ROOTS_CENTER := Vector3(0.0, 0.0, -2.0) # le cercle de racines est centré sur la centrale, la Mère 2 m plus au sud
const SQUARE_M := 44.0
const PANEL_M := 6.05
const GATE_M := 13.0
const STREETS := [0, 90, 180]
const BARRIER_SINK := 0.3
const DOOR := Vector2(3.2, 3.1) # largeur, hauteur de la porte de la cave
const STEEL := [0.16, 0.18, 0.19]
const RUST := [0.34, 0.20, 0.12]

var _gates := {} # espèce -> {pieces, closed, open, center, arena}
var _until_look := 0.0


func _ready() -> void:
	Game.session.arena_changed.connect(_on_arena)


func _on_arena(arena: Dictionary) -> void:
	var gate: Dictionary = _gates.get(arena.species, {})
	if gate.get("closed", false) == arena.closed:
		return
	if gate.is_empty():
		gate = {"pieces": _make(arena), "arena": arena}
		_gates[arena.species] = gate
	gate.closed = arena.closed
	gate.open = not arena.closed
	_sound(gate, SOUNDS.get(arena.species, "") if arena.closed else "arene_rouvre")
	_move(gate, arena.closed)


func _make(arena: Dictionary) -> Array:
	return call(MAKERS[arena.species], arena) if MAKERS.has(arena.species) else []


func _sound(gate: Dictionary, sound: String) -> void:
	var at: Vector3 = gate.pieces[0].shown.origin if not gate.pieces.is_empty() else gate.arena.center
	Sounds.play_at(self, sound, at, REACH)


# --- S'écarter devant celui qui arrive ----------------------------------------------------------------

func _process(delta: float) -> void:
	_until_look -= delta
	if _until_look > 0.0:
		return
	_until_look = LOOK_SECONDS
	for gate: Dictionary in _gates.values():
		if gate.closed:
			_let_in(gate, Game.motion.get_feet_position())


func _let_in(gate: Dictionary, feet: Vector3) -> void:
	var wanted := not _inside(gate.arena, feet) and _gap(gate, feet) < COME_IN_M
	if wanted != gate.open:
		gate.open = wanted
		_move(gate, not wanted)


static func _gap(gate: Dictionary, feet: Vector3) -> float:
	var nearest := INF
	for piece: Dictionary in gate.pieces:
		nearest = minf(nearest, piece.shown.origin.distance_to(feet))
	return nearest


## Un disque si `half_width` est nul, sinon une boîte tournée (sim::Enclosure).
static func _inside(arena: Dictionary, feet: Vector3) -> bool:
	var away: Vector3 = (feet - arena.center).rotated(Vector3.UP, -arena.heading)
	if arena.half_width <= 0.0:
		return Vector2(away.x, away.z).length() < arena.half_length
	return absf(away.z) < arena.half_length and absf(away.x) < arena.half_width


# --- Le mouvement des pièces --------------------------------------------------------------------------

func _move(gate: Dictionary, shut: bool) -> void:
	for piece: Dictionary in gate.pieces:
		if piece.has("tween"):
			piece.tween.kill()
		piece.tween = _shut(piece) if shut else _withdraw(piece)


func _shut(piece: Dictionary) -> Tween:
	var node: Node3D = piece.node
	var tween := node.create_tween()
	tween.tween_interval(piece.delay + 0.001)
	tween.tween_callback(node.show)
	tween.tween_property(node, "transform", piece.shown, piece.seconds).set_trans(piece.pace).set_ease(piece.ease)
	if piece.dust != "":
		tween.tween_callback(func() -> void:
			Burst.spawn(self, piece.dust, piece.shown.origin + Vector3.UP * 0.3, Vector3.UP, 1.2, 1.5)
			Game.shake.emit(piece.shown.origin, 0.2))
	return tween


func _withdraw(piece: Dictionary) -> Tween:
	var tween := (piece.node as Node3D).create_tween()
	tween.tween_property(piece.node, "transform", piece.hidden, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tween.tween_callback(piece.node.hide)
	return tween


## `from` et `to` : la pièce cachée, puis en place. Elle commence cachée.
func _piece(node: Node3D, from: Transform3D, to: Transform3D, delay: float, seconds: float, pace: Tween.TransitionType, ease: Tween.EaseType, dust := "") -> Dictionary:
	add_child(node)
	node.transform = from
	node.hide()
	return {"node": node, "hidden": from, "shown": to, "delay": delay, "seconds": seconds, "pace": pace, "ease": ease, "dust": dust}


# --- La Mère : des racines et des ronces poussent dans la brèche --------------------------------------

func _brambles(arena: Dictionary) -> Array:
	var pieces := []
	var center: Vector3 = arena.center + ROOTS_CENTER
	for k in 2:
		var at := _around(center, ROOTS_M, BREACH_DEG + (3.4 if k else -3.4))
		var basis := Basis(Vector3.UP, -deg_to_rad(BREACH_DEG))
		var low := Transform3D(basis, at + Vector3.DOWN * 7.5)
		pieces.append(_piece(_model("vegetation/racines_arene" + ("_b" if k else "")), low, Transform3D(basis, at + Vector3.DOWN * 1.2), 0.25 * k, 1.5, Tween.TRANS_CUBIC, Tween.EASE_OUT, "earth"))
	for k in 16:
		pieces.append(_thorn(center, k))
	return pieces


func _thorn(center: Vector3, k: int) -> Dictionary:
	var thorn := MeshInstance3D.new()
	thorn.mesh = BossRoots.root_shape()
	var at := _around(center, ROOTS_M + randf_range(-1.6, 1.6), BREACH_DEG + lerpf(-6.0, 6.0, k / 15.0)) + Vector3.DOWN * 0.3
	var basis := Basis.from_euler(Vector3(randf_range(-0.5, 0.5), randf() * TAU, randf_range(-0.5, 0.5)))
	var tall := randf_range(2.4, 4.6)
	var small := Transform3D(basis.scaled_local(Vector3(0.6, 0.01, 0.6)), at)
	return _piece(thorn, small, Transform3D(basis.scaled_local(Vector3(tall * 0.5, tall, tall * 0.5)), at), 0.4 + 0.06 * k, 0.6, Tween.TRANS_BACK, Tween.EASE_OUT)


# --- Le Gardien du recrutement : des barrières sortent de la chaussée ---------------------------------

func _barriers(arena: Dictionary) -> Array:
	var pieces := []
	var count := roundi(TAU * SQUARE_M / PANEL_M)
	for k in count:
		var angle := 360.0 * (k + 0.5) / count
		if STREETS.any(func(street: int) -> bool: return _arc(angle, street) < GATE_M / 2.0):
			pieces.append(_barrier(arena.center, angle, pieces.size() % 3))
	return pieces


func _barrier(center: Vector3, angle: float, rank: int) -> Dictionary:
	var at := _around(center, SQUARE_M, angle)
	var basis := Basis(Vector3.UP, -deg_to_rad(angle + 180.0))
	return _piece(_model("ruines/barriere_police"), Transform3D(basis, at + Vector3.DOWN * 4.6), Transform3D(basis, at + Vector3.DOWN * BARRIER_SINK), 0.18 * rank, 0.7, Tween.TRANS_BOUNCE, Tween.EASE_OUT, "dust")


static func _arc(angle: float, other: float) -> float:
	return deg_to_rad(absf(fposmod(angle - other + 180.0, 360.0) - 180.0)) * SQUARE_M


# --- Le Décontamineur : une grille tombe dans la porte de l'escalier ----------------------------------

func _portcullis(arena: Dictionary) -> Array:
	var at := _mouth(arena, 0.25)
	var grid := MeshInstance3D.new()
	grid.mesh = DecorShapes.build(_bars(), 0.0)
	var basis := Basis(Vector3.UP, arena.heading)
	return [_piece(grid, Transform3D(basis, at + Vector3.UP * DOOR.y), Transform3D(basis, at), 0.1, 0.55, Tween.TRANS_BOUNCE, Tween.EASE_OUT, "metal")]


## Barreaux et traverses, au format des formes du décor (largeur, épaisseur, hauteur).
static func _bars() -> Array:
	var parts := []
	for k in 11:
		var x := lerpf(-DOOR.x / 2.0 + 0.08, DOOR.x / 2.0 - 0.08, k / 10.0)
		parts.append({"shape": "cube", "color": STEEL if k % 3 else RUST, "size": [0.07, 0.07, DOOR.y], "offset": [x, 0.0, DOOR.y / 2.0]})
	for k in 4:
		parts.append({"shape": "cube", "color": STEEL, "size": [DOOR.x, 0.12, 0.10], "offset": [0.0, 0.0, 0.25 + 0.87 * k]})
	return parts


# --- Le Foreur : la bouche du tunnel s'éboule ---------------------------------------------------------

func _rockfall(arena: Dictionary) -> Array:
	var pieces := []
	var side := Vector3.RIGHT.rotated(Vector3.UP, arena.heading)
	var spots := [[-2.1, 0.0, 1.1], [0.0, 0.0, 1.25], [2.1, 0.0, 1.1], [-1.1, 1.5, 1.0], [1.2, 1.5, 1.0], [-2.2, 2.4, 0.85], [0.1, 2.7, 0.95], [2.2, 2.4, 0.85]]
	for k in spots.size():
		var at: Vector3 = _mouth(arena, 1.0) + side * spots[k][0] + Vector3.UP * spots[k][1]
		var basis := Basis(Vector3.UP, randf() * TAU).scaled(Vector3.ONE * spots[k][2])
		var spun := basis * Basis(Vector3.RIGHT, randf_range(-1.5, 1.5))
		pieces.append(_piece(_model("vegetation/rocher_neige"), Transform3D(spun, at + Vector3.UP * 7.0), Transform3D(basis, at + Vector3.DOWN * 0.3), 0.11 * k, 0.5, Tween.TRANS_QUAD, Tween.EASE_IN, "snow" if k % 2 else "dust"))
	return pieces


# --- Où les poser -------------------------------------------------------------------------------------

## La sortie d'une arène en boîte : au milieu du côté vers lequel elle est tournée. `back` : en retrait vers l'intérieur (m).
static func _mouth(arena: Dictionary, back: float) -> Vector3:
	var at: Vector3 = arena.center + Vector3.FORWARD.rotated(Vector3.UP, arena.heading) * (arena.half_length - back)
	return Vector3(at.x, Game.world.ground_below(at + Vector3.UP * 2.5), at.z)


## Sur un cercle, à l'angle du plan (0 = est, 90 = sud).
static func _around(center: Vector3, reach: float, degrees: float) -> Vector3:
	var turn := deg_to_rad(degrees)
	var at := center + Vector3(cos(turn), 0.0, sin(turn)) * reach
	return Vector3(at.x, Game.world.ground_below_without_decor(at + Vector3.UP * 12.0), at.z)


static func _model(path: String) -> Node3D:
	var holder := Node3D.new()
	for look: Array in Models.meshes(path):
		var part := MeshInstance3D.new()
		part.mesh = look[0]
		part.transform = look[1]
		holder.add_child(part)
	return holder
