class_name InputActions
## Les touches du jeu. Déplacements en touches physiques (ZQSD sur un clavier AZERTY, WASD sur un
## QWERTY, sans rien changer) ; raccourcis du bracelet et R (recharger) d'après la lettre écrite sur la touche.

const KEYS := {
	"move_forward": [KEY_W],
	"move_back": [KEY_S],
	"move_left": [KEY_A],
	"move_right": [KEY_D],
	"jump": [KEY_SPACE],
	"sprint": [KEY_SHIFT],
	"crouch": [KEY_CTRL],
	"use": [KEY_E],
	"release_mouse": [KEY_ESCAPE],
	"hotbar_1": [KEY_1],
	"hotbar_2": [KEY_2],
	"hotbar_3": [KEY_3],
	"hotbar_4": [KEY_4],
	"hotbar_5": [KEY_5],
	"bracelet": [KEY_TAB],
	"debug_line": [KEY_F3],
}

## docs/BRACELET.md § 6 : I sac, C fabrication, J histoire, M carte.
const LETTERS := {
	"bracelet_bag": KEY_I,
	"bracelet_craft": KEY_C,
	"bracelet_story": KEY_J,
	"bracelet_map": KEY_M,
	"reload": KEY_R,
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
	for action: String in LETTERS:
		_add_action(action)
		var letter := InputEventKey.new()
		letter.keycode = LETTERS[action]
		InputMap.action_add_event(action, letter)
	for action: String in MOUSE_BUTTONS:
		_add_action(action)
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTONS[action]
		InputMap.action_add_event(action, event)


static func _add_action(action: String) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
