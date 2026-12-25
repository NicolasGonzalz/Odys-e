class_name InputActions
## Les touches du jeu. Déplacements en touches physiques (ZQSD sur un clavier AZERTY, WASD sur un
## QWERTY, sans rien changer) ; le joueur peut les changer (KeyBindings) ; raccourcis du bracelet et R (recharger) d'après la lettre écrite sur la touche.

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
	"mask": KEY_G,
}

const MOUSE_BUTTONS := {
	"primary": MOUSE_BUTTON_LEFT,
	"secondary": MOUSE_BUTTON_RIGHT,
}


static func install() -> void:
	for action: String in KEYS.keys() + LETTERS.keys() + MOUSE_BUTTONS.keys():
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		InputMap.action_add_event(action, default_event(action))
	KeyBindings.restore()


static func default_event(action: String) -> InputEvent:
	if MOUSE_BUTTONS.has(action):
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTONS[action]
		return click
	var key := InputEventKey.new()
	if LETTERS.has(action):
		key.keycode = LETTERS[action]
	else:
		key.physical_keycode = KEYS[action][0]
	return key
