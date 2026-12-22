extends Node3D
## Scène de jeu provisoire (T084) : la carte, le joueur, les autres joueurs.
##
## `godot --path godot -- --connect 192.168.1.61 --name Nico --invite CODE` rejoint un serveur ;
## sans `--connect`, on marche seul sur la carte (sans serveur), au point d'apparition ou au
## marqueur `--spawn ferme`.

@onready var _player := $Player


func _ready() -> void:
	var options := _parse_options(OS.get_cmdline_user_args())
	var spawn := Game.spawn_point(options.get("spawn", ""))
	_player.place_at(spawn.position, spawn.heading)
	_player.auto_walk = options.has("walk")
	if options.has("connect"):
		Game.connection.connect_to_server(options.connect, options.get("name", "Survivant"),
			options.get("invite", ""))
	if options.has("bracelet"):
		$Hud/Bracelet.open_tab.call_deferred(int(options.bracelet))
	if options.has("screenshot"):
		var capture := preload("res://scripts/screenshot.gd").new()
		capture.path = options.screenshot
		capture.wait_seconds = float(options.get("wait", "4"))
		add_child(capture)


## « --clé valeur » → {clé: valeur}.
func _parse_options(args: PackedStringArray) -> Dictionary:
	var options := {}
	for i in args.size():
		if args[i].begins_with("--"):
			var has_value := i + 1 < args.size() and not args[i + 1].begins_with("--")
			options[args[i].trim_prefix("--")] = args[i + 1] if has_value else ""
	return options
