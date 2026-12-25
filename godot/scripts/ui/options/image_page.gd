extends VBoxContainer
## Options, image : appliquées tout de suite, pour voir la différence derrière le panneau.


func _init() -> void:
	add_theme_constant_override("separation", 12)
	var qualities := ImageSettings.QUALITIES
	add_child(SettingRow.choice("Qualité", qualities, qualities.find(ImageSettings.value("qualite")),
		func(i: int) -> void: ImageSettings.choose("qualite", qualities[i])))
	add_child(SettingRow.slider("Netteté du décor", float(ImageSettings.value("nettete")), Vector2(0.5, 1.0), 0.05,
		func(value: float) -> String: return "%d %%" % roundi(value * 100.0),
		func(value: float) -> void: ImageSettings.choose("nettete", str(value))))
	add_child(SettingRow.slider("Champ de vision", ImageSettings.field_of_view(), Vector2(60, 100), 1.0,
		func(value: float) -> String: return "%d°" % roundi(value),
		func(value: float) -> void: ImageSettings.choose("champ", str(value))))
	add_child(SettingRow.toggle("Plein écran", ImageSettings.value("plein_ecran") == "oui",
		func(on: bool) -> void: ImageSettings.choose("plein_ecran", "oui" if on else "non")))
	add_child(SettingRow.toggle("Synchronisation verticale", ImageSettings.value("synchro") == "oui",
		func(on: bool) -> void: ImageSettings.choose("synchro", "oui" if on else "non")))
	add_child(_frame_limits())
	add_child(UiStyle.label("Si le jeu rame : baissez d'abord la qualité, puis la netteté.", 14, UiStyle.DIM))


func _frame_limits() -> Control:
	var names := []
	var chosen := 0
	for i in ImageSettings.FRAME_LIMITS.size():
		names.append(ImageSettings.FRAME_LIMITS[i][0])
		if str(ImageSettings.FRAME_LIMITS[i][1]) == ImageSettings.value("limite"):
			chosen = i
	return SettingRow.choice("Images par seconde", names, chosen,
		func(i: int) -> void: ImageSettings.choose("limite", str(ImageSettings.FRAME_LIMITS[i][1])))
