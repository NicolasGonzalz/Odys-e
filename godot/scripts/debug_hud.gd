extends Label
## Ligne d'état provisoire : connexion, ping, pertes, position, images par seconde.


func _process(_delta: float) -> void:
	var connection := Game.connection
	var feet := Game.motion.get_feet_position()
	var lines := [
		"%s   ping %d ms   pertes %.0f %%   corrections %d   autres joueurs %d" % [
			connection.get_status(), connection.get_ping_ms(), connection.get_loss_percent(),
			Game.motion.get_corrections(), connection.get_remote_players().size()],
		"x %.1f   y %.1f   z %.1f   endurance %.0f %%   entités %d   %d i/s" % [
			feet.x, feet.y, feet.z, Game.motion.get_stamina() * 100.0,
			connection.get_fixed_entities().size(), Engine.get_frames_per_second()],
	]
	text = "\n".join(lines)
