class_name VolumeSliders
extends VBoxContainer
## Les réglages du son (menu pause) : une ligne par voie, appliquée tout de suite et retenue.


func _init() -> void:
	add_theme_constant_override("separation", 6)
	for setting: Array in SoundBuses.SETTINGS:
		add_child(_row(setting[0], setting[1]))


func _row(bus: String, text: String) -> Control:
	var row := HBoxContainer.new()
	var name := UiStyle.label(text, 15, UiStyle.DIM)
	name.custom_minimum_size.x = 140
	row.add_child(name)
	var slider := HSlider.new()
	slider.max_value = 1.0
	slider.step = 0.05
	slider.value = SoundBuses.volume(bus)
	slider.size_flags_horizontal = SIZE_EXPAND_FILL
	slider.size_flags_vertical = SIZE_SHRINK_CENTER
	slider.focus_mode = FOCUS_NONE
	slider.value_changed.connect(func(value: float) -> void: SoundBuses.set_volume(bus, value))
	slider.drag_ended.connect(func(_changed: bool) -> void: Sounds.play_ui("onglet"))
	row.add_child(slider)
	return row
