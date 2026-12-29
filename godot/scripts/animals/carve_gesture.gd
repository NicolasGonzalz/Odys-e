class_name CarveGesture
extends RefCounted
## Dépecer, vu à la 1re personne : on se penche, la main gauche tient la bête, la droite taille par
## va-et-vient. Le serveur annonce chaque entaille ; elles s'enchaînent sans que les mains remontent.

const SECONDS := 0.95 # une entaille (0,7 s côté serveur, Animal.hpp) et le temps d'annoncer la suivante
const SAWS_PER_SECOND := 2.9
const RIGHT_AT := Vector3(0.15, -0.19, -0.54)
const LEFT_AT := Vector3(0.10, -0.19, -0.64) # vue en miroir : x vers la gauche
const PRESSED := Vector3(-24.0, 22.0, 165.0) # la paume à plat sur la bête (°)
const SAW_M := 0.055
const EASE := 7.0 # par seconde

var _left := 0.0 # secondes restantes
var _clock := 0.0
var _weight := 0.0


func start() -> void:
	_left = SECONDS


func stop() -> void:
	_left = 0.0


func advance(delta: float) -> void:
	_left -= delta
	_clock += delta
	_weight = move_toward(_weight, 1.0 if _left > 0.0 else 0.0, delta * EASE)


func is_playing() -> bool:
	return _weight > 0.0


## 0 : debout, 1 : penché sur la bête.
func weight() -> float:
	return smoothstep(0.0, 1.0, _weight)


## La main droite : la lame couchée en travers, qui va et vient.
func right() -> Transform3D:
	var saw := sin(_clock * SAWS_PER_SECOND * TAU)
	var basis := Basis(Vector3.UP, deg_to_rad(34.0 + 7.0 * saw)) * Basis(Vector3.RIGHT, deg_to_rad(-76.0 + 6.0 * saw))
	return Transform3D(basis, RIGHT_AT + Vector3(-0.5, -0.12, -1.0) * SAW_M * saw)


## La main gauche appuie, et tire un peu la peau à chaque passage.
func left() -> Transform3D:
	var pull := 0.5 + 0.5 * sin(_clock * SAWS_PER_SECOND * TAU * 0.5)
	return Transform3D(Basis.from_euler(PRESSED * (PI / 180.0)), LEFT_AT + Vector3(0.025, 0.012, 0.01) * pull)
