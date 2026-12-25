class_name BossMoves
extends RefCounted
## Les mouvements d'un boss (art/exports/boss/<nom>.json) : durées, boucles, vitesses au sol, et les
## instants où il se passe quelque chose (pas, coup, sons). Annonce ces instants quand ils arrivent.

signal happened(event: String)
signal finished(move: String)

var current := ""
var _moves := {}
var _player: AnimationPlayer
var _time := 0.0


func _init(name: String, player: AnimationPlayer) -> void:
	_player = player
	_player.playback_default_blend_time = 0.2
	_moves = (load("res://assets/boss/%s.json" % name) as JSON).data
	for move: String in _moves:
		_player.get_animation(move).loop_mode = Animation.LOOP_LINEAR if _moves[move].loop else Animation.LOOP_NONE


func play(move: String) -> void:
	current = move
	_time = 0.0
	_player.play(move)
	_announce(-0.001, 0.0)


## Le mouvement de ce rang : c'est ainsi que le serveur le désigne (server/src/boss/SentinelMoves.hpp).
func at_rank(rank: int) -> String:
	return _moves.keys()[rank] if rank < _moves.size() else "repos"


## Saute à la fin du mouvement en cours, sans annoncer ses événements.
func skip_to_end() -> void:
	_time = seconds(current)
	_player.seek(_time, true)


func seconds(move: String) -> float:
	return _moves[move].seconds


## Vitesse au sol (m/s) à laquelle ses pieds ne glissent pas.
func ground_speed() -> float:
	return _moves[current].speed if current != "" else 0.0


func advance(delta: float) -> void:
	if current == "":
		return
	var length: float = _moves[current].seconds
	var before := _time
	_time += delta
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
