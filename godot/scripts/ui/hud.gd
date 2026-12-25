extends Control
## Le HUD : viseur, besoins vitaux et endurance, barre d'outils (touches 1 à 5, molette). Annonce
## la fabrication et la mort (voir notifications.gd).

const CRAFT_TEXTS := {
	OdysseeSession.CRAFT_DONE: "Fabriqué : %s",
	OdysseeSession.CRAFT_BUSY: "Une fabrication est déjà en cours",
	OdysseeSession.CRAFT_NEED_STATION: "Il faut le bon poste à côté",
	OdysseeSession.CRAFT_MISSING_INGREDIENTS: "Il manque des ingrédients",
	OdysseeSession.CRAFT_UNKNOWN_RECIPE: "Recette inconnue du serveur",
}

## Ces jauges ne se montrent que quand elles comptent.
const WORRIES := [["warmth", "froid", Color8(150, 200, 226)], ["toxin", "toxine", Color8(150, 190, 62)], ["filter", "filtre", Color8(176, 170, 150)]]
const CHILLY_C := 8 # en dessous, le froid entame la chaleur (server/src/survival/Exposure)

var _gauges := {}
var _signs := UiStyle.label("", 16, UiStyle.PAPER)
var _hotbar: Array[ItemSlot] = []
var _crosshair_shown := true


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	_build_gauges()
	_build_hotbar()
	Game.session.inventory_changed.connect(_show_hotbar)
	Game.magazines.changed.connect(_show_hotbar)
	Game.session.craft_changed.connect(_on_craft)
	Game.session.player_died.connect(_on_died)
	_show_hotbar()


func _process(_delta: float) -> void:
	var vitals := Game.connection.get_vitals()
	_gauges.health.value = vitals.health
	_gauges.hunger.value = vitals.hunger
	_gauges.thirst.value = vitals.thirst
	_gauges.stamina.value = Game.motion.get_stamina()
	_show_worries(vitals)
	for slot in _hotbar:
		slot.selected = slot.index == Game.held_slot
	if _crosshair_shown == Game.menu_open:
		_crosshair_shown = not Game.menu_open
		queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if Game.menu_open:
		return
	for i in _hotbar.size():
		if event.is_action_pressed("hotbar_%d" % (i + 1)):
			Game.held_slot = i
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			Game.held_slot = (Game.held_slot + 1) % _hotbar.size()
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			Game.held_slot = (Game.held_slot + _hotbar.size() - 1) % _hotbar.size()


func _draw() -> void:
	if Game.menu_open:
		return
	var center := size / 2.0
	for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		draw_line(center + way * 5.0, center + way * 15.0, Color(0, 0, 0, 0.45), 4.0)
		draw_line(center + way * 6.0, center + way * 14.0, UiStyle.PAPER, 2.0)
	draw_circle(center, 1.2, UiStyle.PAPER)


func _build_gauges() -> void:
	var column := VBoxContainer.new()
	column.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT, PRESET_MODE_MINSIZE, 30)
	column.grow_vertical = GROW_DIRECTION_BEGIN
	column.add_theme_constant_override("separation", 7)
	column.add_child(_signs)
	for spec: Array in WORRIES:
		_gauges[spec[0]] = Gauge.new(spec[1], spec[2])
		column.add_child(_gauges[spec[0]])
	_gauges.toxin.bad_when_full = true
	for spec: Array in [["health", "sante", Color8(196, 62, 52)], ["stamina", "endurance", Color8(204, 186, 84)],
			["hunger", "faim", Color8(190, 116, 58)], ["thirst", "soif", Color8(74, 134, 160)]]:
		_gauges[spec[0]] = Gauge.new(spec[1], spec[2])
		column.add_child(_gauges[spec[0]])
	add_child(column)


## La chaleur quand on a froid, la toxine quand on en a, le filtre quand on porte le masque ; et le froid qu'il fait.
func _show_worries(vitals: Dictionary) -> void:
	for key: String in ["warmth", "toxin", "filter"]:
		_gauges[key].value = vitals[key]
	_gauges.warmth.visible = vitals.warmth < 0.98
	_gauges.toxin.visible = vitals.toxin > 0.01
	_gauges.filter.visible = vitals.masked
	var chilly: bool = vitals.temperature < CHILLY_C
	var text := "SIGNES VITAUX     %d °C" % vitals.temperature if chilly else "SIGNES VITAUX"
	if _signs.text != text:
		_signs.text = text
		_signs.add_theme_color_override("font_color", Color8(176, 216, 240) if chilly else UiStyle.PAPER)


func _build_hotbar() -> void:
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM, PRESET_MODE_MINSIZE, 24)
	row.grow_horizontal = GROW_DIRECTION_BOTH
	row.grow_vertical = GROW_DIRECTION_BEGIN
	row.add_theme_constant_override("separation", 6)
	for i in 5:
		var slot := ItemSlot.new()
		slot.index = i
		slot.show_number = true
		slot.custom_minimum_size = Vector2.ONE * ItemSlot.HUD_SIZE
		slot.mouse_filter = MOUSE_FILTER_IGNORE
		_hotbar.append(slot)
		row.add_child(slot)
	add_child(row)


func _show_hotbar() -> void:
	var inventory := Game.session.get_inventory()
	for slot in _hotbar:
		var item: Dictionary = inventory[slot.index] if slot.index < inventory.size() else {}
		slot.rounds = _rounds_of(item, inventory)
		slot.show_item(item)


## « 4/44 » : dans le chargeur, et en réserve ; vide si l'objet ne se recharge pas.
func _rounds_of(item: Dictionary, inventory: Array) -> String:
	var key: String = item.get("key", "") if item.get("count", 0) > 0 else ""
	if not Game.magazines.has(key):
		return ""
	return "%d/%d" % [Game.magazines.loaded(key, inventory), Game.magazines.reserve(key, inventory)]


func _on_craft(recipe_key: String, outcome: int, _seconds: float) -> void:
	if CRAFT_TEXTS.has(outcome):
		var name := _recipe_name(recipe_key)
		Game.notify(CRAFT_TEXTS[outcome] % name if "%s" in CRAFT_TEXTS[outcome] else CRAFT_TEXTS[outcome])


func _on_died(left_bag: bool) -> void:
	Game.notify("Vous êtes mort. " + ("Votre sac est resté sur place." if left_bag else ""))


func _recipe_name(key: String) -> String:
	for recipe: Dictionary in Game.catalog.get_recipes():
		if recipe.key == key:
			return recipe.name
	return key
