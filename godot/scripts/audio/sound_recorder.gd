extends Node
## Enregistre tout ce que le jeu fait entendre dans un fichier WAV (`-- --record fichier.wav`), pour
## vérifier les sons sans haut-parleurs. Marche sans fenêtre (`godot --headless`) : la partie se
## ferme alors seule après `--wait` secondes.

var path := ""
var wait_seconds := 0.0 # 0 : jusqu'à la fermeture du jeu
var _effect := AudioEffectRecord.new()


func _ready() -> void:
	AudioServer.add_bus_effect(0, _effect)
	_effect.set_recording_active(true)


func _process(delta: float) -> void:
	if wait_seconds > 0.0:
		wait_seconds -= delta
		if wait_seconds <= 0.0:
			get_tree().quit()


func _exit_tree() -> void:
	_effect.set_recording_active(false)
	var sound := _effect.get_recording()
	if sound:
		sound.save_to_wav(path)
