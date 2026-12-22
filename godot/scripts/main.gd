extends Node3D
## La partie : la carte, le joueur, les autres joueurs, l'interface.
##
## Lancée par le menu (solo ou rejoindre), ou directement en ligne de commande pour les essais :
## `-- --connect 192.168.1.61 --name Nico --invite CODE`, `-- --solo`, ou seul sans serveur
## (`-- --offline`, `-- --spawn ferme`). Voir godot/README.md.

@onready var _player := $Player


func _ready() -> void:
	var options := LaunchOptions.all()
	var spawn := Game.spawn_point(options.get("spawn", ""))
	_player.place_at(spawn.position, spawn.heading)
	_player.auto_walk = options.has("walk")
	if options.has("bracelet"):
		$Hud/Bracelet.open_tab.call_deferred(int(options.bracelet))
	if options.has("screenshot"):
		var capture := preload("res://scripts/screenshot.gd").new()
		capture.path = options.screenshot
		capture.wait_seconds = float(options.get("wait", "4"))
		add_child(capture)
