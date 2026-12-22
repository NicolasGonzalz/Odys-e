class_name InputActions
## Les touches du jeu, déclarées en touches physiques : ZQSD sur un clavier AZERTY, WASD sur un
## QWERTY, sans rien changer.

const KEYS := {
	"move_forward": [KEY_W],
	"move_back": [KEY_S],
	"move_left": [KEY_A],
	"move_right": [KEY_D],
	"jump": [KEY_SPACE],
	"sprint": [KEY_SHIFT],
	"crouch": [KEY_CTRL, KEY_C],
	"use": [KEY_E],
	"release_mouse": [KEY_ESCAPE],
}

const MOUSE_BUTTONS := {
	"primary": MOUSE_BUTTON_LEFT,
	"secondary": MOUSE_BUTTON_RIGHT,
}


static func install() -> void:
	for action: String in KEYS:
		_add_action(action)
		for key: Key in KEYS[action]:
			var event := InputEventKey.new()
			event.physical_keycode = key
			InputMap.action_add_event(action, event)
	for action: String in MOUSE_BUTTONS:
		_add_action(action)
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTONS[action]
		InputMap.action_add_event(action, event)


static func _add_action(action: String) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
