extends Control
## Le bracelet de stase (docs/BRACELET.md) : l'hologramme en écusson, posé au-dessus de la barre
## d'outils. Tab l'ouvre sur le dernier onglet, I, C et J directement sur le leur (M : la
## grande carte, big_map.gd) ; la même touche le referme, Échap aussi. Le temps continue pendant qu'il est ouvert.

const TABS := [
	["Sac", "sac_a_dos", "res://scripts/ui/bag_page.gd", "bracelet_bag"],
	["Fabrication", "etabli", "res://scripts/ui/craft_page.gd", "bracelet_craft"],
	["Survie", "gourde", "res://scripts/ui/survival_page.gd", ""],
	["Histoire", "journal", "res://scripts/ui/story_page.gd", "bracelet_story"],
	["Carte", "carte", "res://scripts/ui/map_page.gd", ""],
]
const BAG_TAB := 0
const CRAFT_TAB := 1
const MAP_TAB := 4
const PAGE_SIZE := Vector2(720, 380)
const ABOVE_HOTBAR := 96

var _current := 0
var _tabs: Array[TabButton] = []
var _pages: Array[Control] = []
var _shield: Shield
var _name: Label
var _capsule: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_build()
	visible = false
	Game.session.survivors_changed.connect(func(_awakening: bool) -> void: _show_survivor())
	_show_survivor()
	Game.session.chest_changed.connect(_on_chest)
	Game.session.craft_changed.connect(_on_craft)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("bracelet"):
		_toggle(_current)
	elif visible and event.is_action_pressed("release_mouse"):
		close()
	else:
		for i in TABS.size():
			if TABS[i][3] != "" and event.is_action_pressed(TABS[i][3]):
				_toggle(i)
				break
		return
	get_viewport().set_input_as_handled()


## Ouvre sur l'onglet `tab`, ou referme si c'est déjà lui qui est ouvert.
func _toggle(tab: int) -> void:
	if visible and tab == _current:
		close()
		return
	if Game.menu_open and not visible:
		return # un autre menu est ouvert
	open_tab(tab)


## L'onglet Fabrication, sur les recettes de ce poste.
func open_crafting(station: String) -> void:
	_pages[CRAFT_TAB].focus_station(station)
	open_tab(CRAFT_TAB)


## Une fabrication commence : on baisse le bracelet pour voir ses mains travailler.
func _on_craft(_recipe: String, outcome: int, _seconds: float) -> void:
	if visible and outcome == OdysseeSession.CRAFT_STARTED:
		close()


## Un coffre s'ouvre à côté du sac ; quand il se referme (trop loin), le sac reste.
func _on_chest() -> void:
	if not Game.session.get_chest().is_empty() and not (visible and _current == BAG_TAB):
		Sounds.play_self("caisse")
		open_tab(BAG_TAB)


func open_tab(tab: int) -> void:
	_current = tab
	for i in _pages.size():
		_pages[i].visible = i == tab
		_tabs[i].active = i == tab
	_pages[tab].refresh()
	if not visible:
		Sounds.play_ui("bracelet_ouvre")
	visible = true
	Game.menu_open = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func close() -> void:
	Sounds.play_ui("bracelet_ferme")
	if not Game.session.get_chest().is_empty():
		Game.session.request_use_station(0)
	visible = false
	Game.menu_open = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _build() -> void:
	_shield = Shield.new()
	_shield.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM, PRESET_MODE_MINSIZE, ABOVE_HOTBAR)
	_shield.grow_horizontal = GROW_DIRECTION_BOTH
	_shield.grow_vertical = GROW_DIRECTION_BEGIN
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	column.add_child(_build_header())
	column.add_child(_build_tabs())
	column.add_child(_build_pages())
	column.add_child(_build_keys())
	_shield.add_child(column)
	add_child(_shield)


func _build_header() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	_name = UiStyle.label("", 24)
	_capsule = UiStyle.label("", 15, UiStyle.DIM)
	_capsule.size_flags_vertical = SIZE_SHRINK_END
	row.add_child(_name)
	row.add_child(_capsule)
	return row


func _build_tabs() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	for i in TABS.size():
		var tab := TabButton.new(i, TABS[i][0], TABS[i][1])
		tab.pressed.connect(open_tab)
		_tabs.append(tab)
		row.add_child(tab)
	return row


func _build_pages() -> Control:
	var holder := Control.new()
	holder.custom_minimum_size = PAGE_SIZE
	for spec: Array in TABS:
		var page: Control = load(spec[2]).new()
		page.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		_pages.append(page)
		holder.add_child(page)
	return holder


func _build_keys() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	row.add_child(UiStyle.keycap(KeyBindings.text("bracelet"), "Fermer"))
	for spec: Array in TABS:
		if spec[3] != "":
			row.add_child(UiStyle.keycap(KeyBindings.text(spec[3]), spec[0]))
	row.add_child(UiStyle.keycap(KeyBindings.text("bracelet_map"), "Grande carte"))
	return row


## En-tête et soulignement dans la couleur du survivant incarné.
func _show_survivor() -> void:
	var mine := Game.session.get_my_survivor()
	var survivor := {}
	for shown: Dictionary in Game.session.get_survivors():
		if shown.index == mine:
			survivor = shown
	var accent := UiStyle.survivor_accent(survivor.get("key", ""))
	_name.text = survivor.get("name", "Bracelet de stase")
	_name.add_theme_color_override("font_color", accent)
	_capsule.text = "Capsule %s" % survivor.capsule if survivor.has("capsule") else ""
	for tab in _tabs:
		tab.accent = accent
		tab.queue_redraw()
	for page in _pages:
		if page.has_method("set_accent"):
			page.set_accent(accent)
