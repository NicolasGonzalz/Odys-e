class_name Sounds
## Jouer un son : quelque part dans le monde, dans la tête du joueur, ou pour l'interface.

const PITCH_SPREAD := 0.06 # chaque coup est un peu plus grave ou plus aigu que le précédent


## Dans le monde, à `at`. `reach` : distance (m) où il s'éteint.
static func play_at(parent: Node, name: String, at: Vector3, reach := 60.0, db := 0.0) -> void:
	var stream := SoundBank.pick(name)
	if stream == null or not parent.is_inside_tree():
		return
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.bus = SoundBuses.EFFECTS
	player.max_distance = reach
	player.unit_size = reach / 9.0
	player.max_db = 0.0
	player.volume_db = db
	player.pitch_scale = _vary()
	player.attenuation_filter_cutoff_hz = 7000.0 # l'air mange les aigus
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.global_position = at
	player.play()


## Ce que le joueur fait lui-même : ses pas, son souffle, son outil.
static func play_self(name: String, db := 0.0) -> void:
	_play_flat(name, SoundBuses.EFFECTS, db, _vary())


static func play_ui(name: String, db := 0.0) -> void:
	_play_flat(name, SoundBuses.INTERFACE, db, 1.0)


static func _play_flat(name: String, bus: String, db: float, pitch: float) -> void:
	var stream := SoundBank.pick(name)
	if stream == null:
		return
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.bus = bus
	player.volume_db = db
	player.pitch_scale = pitch
	player.finished.connect(player.queue_free)
	Game.add_child(player)
	player.play()


static func _vary() -> float:
	return randf_range(1.0 - PITCH_SPREAD, 1.0 + PITCH_SPREAD)
