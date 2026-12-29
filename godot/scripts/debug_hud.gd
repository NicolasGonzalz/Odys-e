extends Label
## Ligne d'état, cachée par défaut (F3) : connexion, ping, pertes, position, images par seconde.


func _ready() -> void:
	visible = false
	grow_horizontal = GROW_DIRECTION_BOTH
	set_anchors_and_offsets_preset(PRESET_CENTER_TOP, PRESET_MODE_MINSIZE, 8)
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_theme_font_size_override("font_size", 14)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_line"):
		visible = not visible


func _process(_delta: float) -> void:
	if not visible:
		return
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
