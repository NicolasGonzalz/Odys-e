extends Node
## Capture d'écran automatique (vérifier le rendu sans jouer) : `-- --screenshot fichier.png`.
## Attend quelques secondes (`--wait`, 4 par défaut) que le relief se construise, enregistre
## l'image et quitte.

var path := ""
var wait_seconds := 4.0
var every_seconds := 0.0 # `--every 0.3` : aussi une image numérotée à cet intervalle, pour voir une animation
var _taken := 0
var _elapsed := 0.0


func _process(delta: float) -> void:
	_elapsed += delta
	if every_seconds > 0.0 and _elapsed > (_taken + 1) * every_seconds:
		_taken += 1
		get_viewport().get_texture().get_image().save_jpg("%s_%02d.jpg" % [path.get_basename(), _taken])
	if _elapsed < wait_seconds:
		return
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()
