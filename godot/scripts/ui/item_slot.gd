class_name ItemSlot
extends Control
## Une case d'objet : icône, quantité, case choisie. Sac, barre d'outils, recettes.

signal pressed(index: int)

const SIZE := 64.0
const HUD_SIZE := 52.0

var index := 0
var item := {} # voir OdysseeSession.get_inventory
var selected := false:
	set(value):
		selected = value
		queue_redraw()
var accent := UiStyle.ACCENT
var rounds := "" # chargeur et réserve d'une arme (« 4/44 »)
var show_number := false # numéro de la touche (barre d'outils)


func _init() -> void:
	custom_minimum_size = Vector2(SIZE, SIZE)
	tooltip_text = ""


func show_item(shown: Dictionary) -> void:
	item = shown
	tooltip_text = shown.get("name", "")
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Sounds.play_ui("clic")
		pressed.emit(index)
		accept_event()


func _draw() -> void:
	var area := Rect2(Vector2.ZERO, size)
	if show_number:
		_draw_plain(area)
	else:
		draw_style_box(UiStyle.box(UiStyle.SLOT, accent if selected else UiStyle.SLOT_EDGE, 8, 2 if selected else 1), area)
	if item.get("count", 0) <= 0:
		return
	var texture := UiStyle.icon(item.get("icon", ""))
	if texture:
		draw_texture_rect(texture, area.grow(-6.0), false)
	else:
		draw_string(get_theme_default_font(), Vector2(6, size.y / 2.0), item.get("name", "?"),
			HORIZONTAL_ALIGNMENT_LEFT, size.x - 12.0, 11, UiStyle.TEXT)
	if item.count > 1 or rounds != "":
		draw_string(get_theme_default_font(), Vector2(0, size.y - 6.0), rounds if rounds != "" else str(item.count),
			HORIZONTAL_ALIGNMENT_RIGHT, size.x - 6.0, 14, UiStyle.TEXT)


## Sur le HUD : une case sombre et droite, effacée quand elle n'est ni pleine ni choisie.
func _draw_plain(area: Rect2) -> void:
	var strength := 1.0 if selected else (0.75 if item.get("count", 0) > 0 else 0.4)
	draw_rect(area, Color(UiStyle.SHADE, UiStyle.SHADE.a * strength))
	draw_rect(area.grow(-1.0), Color(UiStyle.GOAL if selected else Gauge.EDGE, strength if selected else 0.35 * strength), false, 2.0 if selected else 1.0)
	draw_string(get_theme_default_font(), Vector2(5, 14), str(index + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(UiStyle.PAPER, strength))
