class_name SheetMoves
extends RefCounted
## Les mouvements d'un boss ou d'un animal (art/exports/<nom>.json, « boss/sentinelle », « faune/loup ») : durées, boucles, vitesses au sol, et les
## instants où il se passe quelque chose (pas, coup, sons). Annonce ces instants quand ils arrivent.

signal happened(event: String)
signal finished(move: String)

var current := ""
var rate := 1.0: # 1 : la vitesse à laquelle le mouvement a été dessiné
	set(value):
		rate = value
		if _player:
			_player.speed_scale = value
var _moves := {}
var _player: AnimationPlayer
var _time := 0.0


func _init(name: String, player: AnimationPlayer) -> void:
	_player = player
	_moves = (load("res://assets/%s.json" % name) as JSON).data
	if _player == null: # un engin en pièces, que son corps anime lui-même (boss/truck_body.gd)
		return
	_player.playback_default_blend_time = 0.2
	for move: String in _moves:
		_player.get_animation(move).loop_mode = Animation.LOOP_LINEAR if _moves[move].loop else Animation.LOOP_NONE


func play(move: String) -> void:
	current = move
	_time = 0.0
	if _player:
		_player.play(move)
	_announce(-0.001, 0.0)


## Le mouvement de ce rang : c'est ainsi que le serveur le désigne (server/src/boss/SentinelMoves.hpp).
func at_rank(rank: int) -> String:
	return _moves.keys()[rank] if rank < _moves.size() else "repos"


## Saute à la fin du mouvement en cours, sans annoncer ses événements.
func skip_to_end() -> void:
	_time = seconds(current)
	if _player:
		_player.seek(_time, true)


## Où en est le mouvement en cours (s).
func time() -> float:
	return _time


func names() -> Array:
	return _moves.keys()


func has(move: String) -> bool:
	return _moves.has(move)


## Ce que la fiche dit d'autre du mouvement (les ailes d'un oiseau : « wings »).
func note(move: String, key: String, otherwise: String) -> String:
	return _moves[move].get(key, otherwise)


func seconds(move: String) -> float:
	return _moves[move].seconds


## Vitesse au sol (m/s) à laquelle ses pieds ne glissent pas.
func ground_speed() -> float:
	return speed_of(current) * rate if current != "" else 0.0


func speed_of(move: String) -> float:
	return _moves[move].speed if has(move) else 0.0


func advance(delta: float) -> void:
	if current == "":
		return
	var length: float = _moves[current].seconds
	var before := _time
	_time += delta * rate
	_announce(before, minf(_time, length))
	if _time < length:
		return
	if _moves[current].loop:
		_time = fmod(_time, length)
		_announce(-0.001, _time)
	elif before < length:
		finished.emit(current)


## Les événements dans l'intervalle ]from, to].
func _announce(from: float, to: float) -> void:
	var events: Dictionary = _moves[current].events
	for event: String in events:
		for instant: float in (events[event] if events[event] is Array else [events[event]]):
			if instant > from and instant <= to:
				happened.emit(event)
