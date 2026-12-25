extends Node3D
## Essai : la Sentinelle devant le joueur, qui enchaîne tous ses mouvements (`-- --boss`, ou
## `-- --boss coup_bouclier` pour en répéter un seul). Aucun dégât : c'est une répétition.

const DISTANCE_M := 24.0
const ORDER := ["eteinte", "reveil", "repos", "marche", "rafale", "coup_bouclier", "balayage", "charge_elan", "charge", "charge_choc",
	"touchee", "surchauffe_debut", "surchauffe", "surchauffe_fin", "repos", "mort"]
const LOOP_TIMES := {"eteinte": 0.6, "repos": 1.0, "marche": 2.0, "charge": 1.6, "surchauffe": 2.0}
const STILL_SECONDS := 4.0 # après la mort, avant de recommencer

var only := ""
var _body := SentinelBody.new()
var _rank := -1
var _left := 0.0
var _home := Vector3.ZERO


## `from` : le joueur ; `heading` : là où il regarde.
func place(from: Vector3, heading: float) -> void:
	_home = from + Vector3.FORWARD.rotated(Vector3.UP, heading) * DISTANCE_M
	add_child(_body)
	_stand_at(_home)
	rotation.y = heading + PI
	_next()


func _process(delta: float) -> void:
	_left -= delta
	var speed := _body.moves.ground_speed()
	if speed > 0.0:
		_stand_at(position - global_basis.z * speed * delta)
	if _left <= 0.0:
		_next()


func _next() -> void:
	_rank = (_rank + 1) % ORDER.size()
	var move: String = only if only != "" else ORDER[_rank]
	if move in ["eteinte", "charge_elan"] or only != "":
		_stand_at(_home)
	_left = _body.moves.seconds(move) * LOOP_TIMES.get(move, 1.0) + (STILL_SECONDS if move == "mort" else 0.0)
	_body.play(move)


func _stand_at(at: Vector3) -> void:
	position = Vector3(at.x, Game.world.ground_below(Vector3(at.x, at.y + 4.0, at.z)), at.z)
