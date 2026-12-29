extends VBoxContainer
## Options, son : une ligne par voie, appliquée tout de suite et retenue.


func _init() -> void:
	add_theme_constant_override("separation", 12)
	for setting: Array in SoundBuses.SETTINGS:
		var bus: String = setting[0]
		add_child(SettingRow.slider(setting[1], SoundBuses.volume(bus), Vector2(0.0, 1.0), 0.05,
			func(value: float) -> String: return "%d %%" % roundi(value * 100.0),
			func(value: float) -> void: SoundBuses.set_volume(bus, value)))
