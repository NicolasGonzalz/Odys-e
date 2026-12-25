extends Node3D
## Essai : un boss devant le joueur, qui enchaîne tous ses mouvements (`-- --boss`, `-- --boss foreur`), ou en répète un seul
## (`-- --boss coup_bouclier`, `-- --boss foreur:seisme`). Aucun dégât : c'est une répétition.

const DISTANCE_M := 24.0
const ORDER := ["eteinte", "reveil", "repos", "marche", "rafale", "coup_bouclier", "balayage", "charge_elan", "charge", "charge_choc",
	"touchee", "surchauffe_debut", "surchauffe", "surchauffe_fin", "repos", "mort"]
const SPECIES := {"mere": 1, "decontamineur": 2, "fourgon": 3, "foreur": 4} # celles de BossesView.body_of
const LOOP_TIMES := {"eteinte": 0.6, "repos": 1.0, "marche": 2.0, "charge": 1.6, "surchauffe": 2.0}
const STILL_SECONDS := 4.0 # après la mort, avant de recommencer

var only := ""
var _body: Node3D
var _order := ORDER
var _rank := -1
var _left := 0.0
var _home := Vector3.ZERO


## `from` : le joueur ; `heading` : là où il regarde.
func place(from: Vector3, heading: float) -> void:
	_choose()
	_home = from + Vector3.FORWARD.rotated(Vector3.UP, heading) * DISTANCE_M
	add_child(_body)
	if not _body is SentinelBody:
		_order = _body.moves.names()
	_stand_at(_home)
	rotation.y = heading + PI
	_next()


## « espèce », « espèce:mouvement », ou un mouvement de la Sentinelle.
func _choose() -> void:
	var words := only.split(":")
	_body = BossesView.body_of(SPECIES.get(words[0], 0))
	if SPECIES.has(words[0]):
		only = words[1] if words.size() > 1 else ""


func _process(delta: float) -> void:
	_left -= delta
	var speed: float = _body.moves.ground_speed()
	if speed > 0.0:
		_stand_at(position - global_basis.z * speed * delta)
	if _left <= 0.0:
		_next()


func _next() -> void:
	_rank = (_rank + 1) % _order.size()
	var move: String = only if only != "" else _order[_rank]
	if move in ["eteinte", "charge_elan"] or only != "":
		_stand_at(_home)
	_left = _body.moves.seconds(move) * LOOP_TIMES.get(move, 1.0) + (STILL_SECONDS if move == "mort" else 0.0)
	_body.play(move)


func _stand_at(at: Vector3) -> void:
	position = Vector3(at.x, Game.world.ground_below(Vector3(at.x, at.y + 4.0, at.z)), at.z)
