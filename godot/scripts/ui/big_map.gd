extends Control
## La grande carte (docs/GAMEPLAY.md § 3), plein écran : molette pour approcher, glisser pour se déplacer, clic sur un
## lieu pour y pointer la boussole. Le temps continue. Même touche ou Échap pour refermer.

const MARGIN := 46.0
const FOOT := 40.0

var _view := MapView.new()
var _choice := UiStyle.label("", 17, UiStyle.GOAL)

@onready var _bracelet: Control = $"../Bracelet"


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.01, 0.06, 0.08, 0.93)
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(shade)
	_view.set_anchors_and_offsets_preset(PRESET_FULL_RECT, PRESET_MODE_MINSIZE, MARGIN)
	_view.offset_bottom = -MARGIN - FOOT
	_view.movable = true
	_view.place_picked.connect(_aim)
	add_child(_view)
	add_child(_build_foot())
	visible = false
	if LaunchOptions.all().has("map"): # essais de rendu
		_open.call_deferred()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("bracelet_map"):
		if visible:
			_close()
		elif _bracelet.visible or not Game.menu_open:
			_open()
		else:
			return
	elif visible and event.is_action_pressed("release_mouse"):
		_close()
	else:
		return
	get_viewport().set_input_as_handled()


func _open() -> void:
	if _bracelet.visible:
		_bracelet.close()
	Sounds.play_ui("bracelet_ouvre")
	_view.show_all()
	_view.rebuild_fog()
	_say()
	visible = true
	Game.menu_open = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _close() -> void:
	Sounds.play_ui("bracelet_ferme")
	visible = false
	Game.menu_open = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Cliquer de nouveau sur le lieu visé l'oublie.
func _aim(id: String) -> void:
	PlacesKnown.target = "" if PlacesKnown.target == id else id
	Sounds.play_ui("clic")
	_say()


func _say() -> void:
	_choice.text = "Boussole : %s" % PlacesKnown.name_of(PlacesKnown.target) if PlacesKnown.target != "" else "Cliquez sur un lieu pour y pointer la boussole"


func _build_foot() -> Control:
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE, PRESET_MODE_MINSIZE, 22)
	row.grow_vertical = GROW_DIRECTION_BEGIN
	row.add_theme_constant_override("separation", 26)
	row.add_child(UiStyle.keycap(KeyBindings.text("bracelet_map"), "Fermer"))
	row.add_child(UiStyle.keycap("Molette", "Approcher"))
	row.add_child(UiStyle.label("Clair : carte commune   ·   Brumeux : à reporter à une table de cartographie", 14, UiStyle.DIM))
	_choice.size_flags_horizontal = SIZE_EXPAND_FILL
	_choice.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(_choice)
	return row
