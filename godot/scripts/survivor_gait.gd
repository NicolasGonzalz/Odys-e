class_name SurvivorGait
extends RefCounted
## La foulée : où sont les chevilles à chaque instant. Un pied posé recule exactement à la vitesse du sol,
## donc ne glisse pas ; l'autre repasse devant. Trois allures (accroupi, marche, course), en continu.

const CROUCH := {"cycle": 1.35, "contact": 0.60, "lift": 0.09, "kick": 18.0}
const WALK := {"cycle": 1.75, "contact": 0.44, "lift": 0.12, "kick": 32.0}
const RUN := {"cycle": 3.05, "contact": 0.30, "lift": 0.30, "kick": 62.0}
const CROUCH_SPEED := 1.7
const WALK_SPEED := 3.5
const RUN_SPEED := 6.0

var phase := 0.0 # tour complet : 1, pied droit posé devant à 0
var running := 0.0 # 0 : marche, 1 : course
var _style := WALK.duplicate()


func advance(delta: float, speed: float) -> void:
	running = smoothstep(WALK_SPEED + 0.4, RUN_SPEED - 0.4, speed)
	var slow := clampf((speed - CROUCH_SPEED) / (WALK_SPEED - CROUCH_SPEED), 0.0, 1.0)
	for key: String in _style:
		_style[key] = lerpf(lerpf(CROUCH[key], WALK[key], slow), RUN[key], running)
	phase = fposmod(phase + delta * speed / _style.cycle, 1.0)


## [décalage le long de la marche (m), hauteur (m), pointe du pied (°)] de la cheville d'un côté.
func foot(side: String) -> Array:
	var t := fposmod(phase + (0.0 if side == "r" else 0.5), 1.0)
	var contact: float = _style.contact
	var half: float = _style.cycle * contact * 0.5
	if t < contact:
		var k := t / contact
		var toe_off := smoothstep(0.62, 1.0, k)
		var landing := 1.0 - smoothstep(0.0, 0.22, k)
		return [lerpf(half, -half, k), toe_off * 0.06, landing * lerpf(16.0, 4.0, running) - toe_off * 34.0]
	var k := (t - contact) / (1.0 - contact)
	var lift: float = sin(PI * pow(k, 0.75)) * _style.lift + (1.0 - k) * (1.0 - k) * 0.06
	var kick: float = sin(PI * pow(k, 0.6)) * _style.kick
	return [lerpf(-half, half, smoothstep(0.0, 1.0, k)), lift, lerpf(-34.0, 14.0, k) - kick]


## Balancement, 1 : le bras droit est devant (à l'opposé de la jambe droite).
func swing() -> float:
	return -cos((phase - 0.06) * TAU)


## Hauteur du bassin (m) : la marche monte sur la jambe d'appui, la course rebondit entre deux appuis.
func bounce() -> float:
	var middle: float = _style.contact * 0.5
	return cos((phase - middle) * 2.0 * TAU) * lerpf(0.014, -0.042, running)
