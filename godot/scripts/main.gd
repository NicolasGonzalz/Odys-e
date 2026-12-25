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
	if options.has("at"): # essais de rendu : « --at 1500,2300[,12] » (mètres de la carte, x est,
		# y sud ; la hauteur, facultative, choisit le sol en dessous : une grotte sous une butte)
		var at: PackedFloat64Array = options.at.split_floats(",")
		var from := at[2] + 1.0 if at.size() > 2 else 500.0
		spawn.position = Vector3(at[0], Game.world.ground_below(Vector3(at[0], from, at[1])), at[1])
	_player.place_at(spawn.position, spawn.heading)
	if options.has("look"): # « --look 45,-20 » : cap et inclinaison de la caméra, en degrés
		var look: PackedFloat64Array = options.look.split_floats(",")
		var turn := func(_spawn_heading := 0.0) -> void: _player.look(deg_to_rad(look[0]), deg_to_rad(look[1]))
		turn.call()
		Game.motion.spawned.connect(turn) # en ligne, le serveur nous tourne à l'apparition
	if options.has("no-hud"):
		$Hud.visible = false
	_player.auto_walk = options.has("walk")
	_player.auto_strike = options.has("strike")
	_player.auto_aim = options.has("aim")
	for button: Array in [["sprint", OdysseeMotion.BUTTON_SPRINT], ["crouch", OdysseeMotion.BUTTON_CROUCH], ["jump", OdysseeMotion.BUTTON_JUMP]]:
		_player.auto_buttons |= button[1] if options.has(button[0]) else 0
	Game.held_slot = int(options.get("slot", "0"))
	if options.has("bracelet"):
		$Hud/Bracelet.open_tab.call_deferred(int(options.bracelet))
	if options.has("camp") or options.has("hold") or options.has("open") or options.has("craft") or options.has("use"):
		_rehearse_stations(options)
	if options.has("boss"):
		_rehearse_boss.call_deferred(options.boss)
	if options.has("faune"):
		_rehearse_animals.call_deferred(options.faune)
	if options.has("record"):
		var recorder := preload("res://scripts/audio/sound_recorder.gd").new()
		recorder.path = options.record
		recorder.wait_seconds = 0.0 if options.has("screenshot") else float(options.get("wait", "8"))
		add_child(recorder)
	if options.has("screenshot"):
		var capture := preload("res://scripts/screenshot.gd").new()
		capture.path = options.screenshot
		capture.every_seconds = float(options.get("every", "0"))
		capture.wait_seconds = float(options.get("wait", "4"))
		add_child(capture)


## Un camp posé tout seul, un objet en main, un poste ouvert, une recette lancée (`--camp`, `--hold`, `--open`, `--craft`).
func _rehearse_stations(options: Dictionary) -> void:
	var rehearsal := preload("res://scripts/stations/station_rehearsal.gd").new()
	rehearsal.player = _player
	rehearsal.camp = options.get("camp", "-")
	rehearsal.hold = options.get("hold", "")
	rehearsal.open = options.get("open", "")
	rehearsal.craft = options.get("craft", "")
	rehearsal.uses = int(options.get("use", "0"))
	add_child(rehearsal)


## La Sentinelle devant le joueur, pour voir ses mouvements (`--boss`).
func _rehearse_boss(move: String) -> void:
	var demo := preload("res://scripts/boss/boss_demo.gd").new()
	demo.only = move
	add_child(demo)
	demo.place(Game.motion.get_feet_position(), _player.heading())


## Les animaux devant le joueur, chacun avec tous ses mouvements (`--faune`, `--faune loup`, `--faune loup:course`).
func _rehearse_animals(wanted: String) -> void:
	var from := Game.motion.get_feet_position()
	for demo: Node3D in preload("res://scripts/animals/animal_demo.gd").line_up(wanted, from, _player.heading()):
		add_child(demo)
