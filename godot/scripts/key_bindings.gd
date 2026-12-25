class_name KeyBindings
## Les touches choisies par le joueur : leur nom à l'écran, leur changement, et leur souvenir (PlayerSettings).
## Une touche ne sert qu'à une action : la donner à une autre échange les deux.

## [action, ce qu'on en dit au joueur], dans l'ordre des options.
const ACTIONS := [
	["move_forward", "Avancer"], ["move_back", "Reculer"], ["move_left", "Aller à gauche"], ["move_right", "Aller à droite"],
	["sprint", "Courir"], ["jump", "Sauter"], ["crouch", "S'accroupir"], ["use", "Interagir, ramasser"],
	["primary", "Attaquer, récolter"], ["secondary", "Viser, poser"], ["reload", "Recharger"], ["mask", "Masque à gaz"],
	["hotbar_1", "Outil 1"], ["hotbar_2", "Outil 2"], ["hotbar_3", "Outil 3"], ["hotbar_4", "Outil 4"], ["hotbar_5", "Outil 5"],
	["bracelet", "Bracelet (dernier onglet)"], ["bracelet_bag", "Sac"], ["bracelet_craft", "Fabrication"], ["bracelet_story", "Histoire"],
	["bracelet_map", "Grande carte"],
]
const NAMES := {
	KEY_SPACE: "Espace", KEY_SHIFT: "Maj", KEY_CTRL: "Ctrl", KEY_ALT: "Alt", KEY_TAB: "Tab", KEY_ESCAPE: "Échap", KEY_ENTER: "Entrée",
	KEY_BACKSPACE: "Retour", KEY_CAPSLOCK: "Verr. maj", KEY_UP: "Haut", KEY_DOWN: "Bas", KEY_LEFT: "Gauche", KEY_RIGHT: "Droite",
	KEY_DELETE: "Suppr", KEY_INSERT: "Inser", KEY_HOME: "Début", KEY_END: "Fin", KEY_PAGEUP: "Page haut", KEY_PAGEDOWN: "Page bas",
}
const MOUSE := {
	MOUSE_BUTTON_LEFT: "Clic gauche", MOUSE_BUTTON_RIGHT: "Clic droit", MOUSE_BUTTON_MIDDLE: "Clic molette",
	MOUSE_BUTTON_XBUTTON1: "Souris 4", MOUSE_BUTTON_XBUTTON2: "Souris 5",
}


## À appeler après InputActions.install : remet les touches choisies.
static func restore() -> void:
	for spec: Array in ACTIONS:
		var event := _read(PlayerSettings.get_value("touche_" + spec[0]))
		if event:
			_set_event(spec[0], event)


static func event_of(action: String) -> InputEvent:
	var events := InputMap.action_get_events(action)
	return events[0] if not events.is_empty() else null


## « E », « Clic droit », « Maj »…
static func text(action: String) -> String:
	return _text_of(event_of(action))


static func can_use(event: InputEvent) -> bool:
	if event is InputEventMouseButton:
		return MOUSE.has(event.button_index)
	return event is InputEventKey and event.physical_keycode != KEY_ESCAPE and event.physical_keycode != KEY_F3


## Donne cette touche à `action`. Renvoie le nom de l'action qui l'avait (et reçoit l'ancienne), ou « ».
static func rebind(action: String, pressed: InputEvent) -> String:
	var wanted := _clean(pressed)
	var before := event_of(action)
	var swapped := ""
	for spec: Array in ACTIONS:
		if spec[0] != action and _text_of(event_of(spec[0])) == _text_of(wanted):
			_choose(spec[0], before)
			swapped = spec[1]
	_choose(action, wanted)
	return swapped


static func reset() -> void:
	for spec: Array in ACTIONS:
		_set_event(spec[0], InputActions.default_event(spec[0]))
		PlayerSettings.set_values({"touche_" + spec[0]: ""})


static func _choose(action: String, event: InputEvent) -> void:
	_set_event(action, event)
	PlayerSettings.set_values({"touche_" + action: _write(event)})


static func _set_event(action: String, event: InputEvent) -> void:
	InputMap.action_erase_events(action)
	InputMap.action_add_event(action, event)


## Une copie sans l'état des autres touches (Maj tenue…).
static func _clean(pressed: InputEvent) -> InputEvent:
	if pressed is InputEventMouseButton:
		var click := InputEventMouseButton.new()
		click.button_index = pressed.button_index
		return click
	var key := InputEventKey.new()
	key.physical_keycode = pressed.physical_keycode
	return key


static func _write(event: InputEvent) -> String:
	if event is InputEventMouseButton:
		return "souris:%d" % event.button_index
	return "lettre:%d" % event.keycode if event.keycode != KEY_NONE else "place:%d" % event.physical_keycode


static func _read(saved: String) -> InputEvent:
	var parts := saved.split(":")
	if parts.size() != 2 or not parts[1].is_valid_int():
		return null
	if parts[0] == "souris":
		var click := InputEventMouseButton.new()
		click.button_index = int(parts[1]) as MouseButton
		return click
	var key := InputEventKey.new()
	if parts[0] == "lettre":
		key.keycode = int(parts[1]) as Key
	else:
		key.physical_keycode = int(parts[1]) as Key
	return key


static func _text_of(event: InputEvent) -> String:
	if event == null:
		return "—"
	if event is InputEventMouseButton:
		return MOUSE.get(event.button_index, "Souris %d" % event.button_index)
	var code: Key = event.keycode
	if code == KEY_NONE:
		code = event.physical_keycode
		if code < KEY_0 or code > KEY_9: # la rangée des chiffres garde son chiffre, même sur un AZERTY
			var here := DisplayServer.keyboard_get_keycode_from_physical(code)
			code = here if here != KEY_NONE else code
	return NAMES.get(code, OS.get_keycode_string(code))
