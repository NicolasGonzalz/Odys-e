extends VBoxContainer
## Options, souris.

var _speed := MouseSettings.sensitivity()
var _inverted := MouseSettings.is_inverted()


func _init() -> void:
	add_theme_constant_override("separation", 12)
	add_child(SettingRow.slider("Sensibilité", _speed, Vector2(0.2, 3.0), 0.05,
		func(value: float) -> String: return "%.2f" % value,
		func(value: float) -> void:
			_speed = value
			MouseSettings.choose(_speed, _inverted)))
	add_child(SettingRow.toggle("Axe vertical inversé", _inverted,
		func(on: bool) -> void:
			_inverted = on
			MouseSettings.choose(_speed, _inverted)))
