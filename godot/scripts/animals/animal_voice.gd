class_name AnimalVoice
extends Node
## Ce qu'on entend d'un animal, au moment où son mouvement l'annonce : sa voix, ses pas, ses ailes.

const STEP_REACH_M := 26.0
const WOLF := {
	"grogne": ["loup_grogne", 45.0, 0.0], "hurle": ["loup_hurle", 170.0, 0.0], "coup": ["loup_mord", 45.0, 0.0],
	"touche": ["loup_gemit", 45.0, 0.0], "pas": ["pas_terre", STEP_REACH_M, -8.0], "tombe": ["bete_tombe", 40.0, 0.0]}
const DOG := {
	"grogne": ["loup_grogne", 35.0, -4.0], "coup": ["chien_aboie", 60.0, 0.0], "touche": ["loup_gemit", 45.0, 0.0],
	"pas": ["pas_terre", STEP_REACH_M, -10.0], "tombe": ["bete_tombe", 35.0, 0.0]}
const DEER := {"pas": ["pas_terre", STEP_REACH_M, -4.0], "tombe": ["bete_tombe", 40.0, 0.0]}
const SMALL := {"tombe": ["bete_tombe", 15.0, -14.0]}
const BIRD := {"aile": ["aile_bat", 28.0, 0.0], "tombe": ["bete_tombe", 20.0, -10.0]}
## Modèle -> ce qui arrive (SheetMoves.happened) -> [son, portée (m), volume (dB)].
const SOUNDS := {
	"cerf": DEER, "biche": DEER, "loup": WOLF, "loup_blanc": WOLF, "chien": DOG,
	"loup_gaia": {
		"grogne": ["gaia_grogne", 60.0, 0.0], "hurle": ["gaia_hurle", 190.0, 0.0], "coup": ["loup_mord", 50.0, 0.0],
		"touche": ["loup_gemit", 45.0, 0.0], "pas": ["pas_terre", STEP_REACH_M, -5.0], "tombe": ["bete_tombe", 45.0, 0.0]},
	"sanglier": {
		"grogne": ["sanglier_grogne", 45.0, 0.0], "touche": ["sanglier_crie", 60.0, 0.0],
		"pas": ["pas_terre", STEP_REACH_M, -4.0], "tombe": ["bete_tombe", 45.0, 0.0]},
	"corbeau": BIRD, "aigle": BIRD, "lapin": SMALL, "lapin_blanc": SMALL, "ecureuil": SMALL,
}
## Un cri s'ajoute au bruit de l'envol.
const TAKE_OFF_CRIES := {"corbeau": ["corbeau_crie", 90.0], "aigle": ["aigle_crie", 160.0]}

var _body: AnimalBody
var _sounds := {}


func _init(body: AnimalBody) -> void:
	_body = body
	_sounds = SOUNDS[body.species]


func _ready() -> void:
	_body.moves.happened.connect(_on_event)


func _on_event(event: String) -> void:
	if event == "envol":
		_take_off()
	elif _sounds.has(event):
		_say(_sounds[event][0], _sounds[event][1], _sounds[event][2])


func _take_off() -> void:
	_say("oiseau_envol", 45.0)
	if TAKE_OFF_CRIES.has(_body.species):
		_say(TAKE_OFF_CRIES[_body.species][0], TAKE_OFF_CRIES[_body.species][1])


## Hors de portée, le son n'est même pas créé.
func _say(sound: String, reach: float, db := 0.0) -> void:
	var at := _body.global_position + Vector3.UP * 0.5
	if at.distance_to(get_viewport().get_camera_3d().global_position) < reach:
		Sounds.play_at(_body.get_parent(), sound, at, reach, db)
