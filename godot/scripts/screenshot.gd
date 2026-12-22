extends Node
## Capture d'écran automatique (vérifier le rendu sans jouer) : `-- --screenshot fichier.png`.
## Attend quelques secondes que le relief se construise, enregistre l'image et quitte.

const WAIT_SECONDS := 4.0

var path := ""
var _elapsed := 0.0


func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed < WAIT_SECONDS:
		return
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()
