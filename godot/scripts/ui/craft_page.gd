extends HBoxContainer
## Onglet Fabrication : les recettes (data/recipes.txt), ce qu'il faut et ce qu'on a, la durée.
## Le serveur vérifie tout (ingrédients, poste à côté) et répond par craft_changed.

const STATIONS := {"hand": "À la main", "workbench": "Établi", "forge": "Forge", "campfire": "Feu de camp"}
const NEEDS := {"workbench": "Il faut un établi à côté de vous", "forge": "Il faut une forge à côté de vous",
	"campfire": "Il faut un feu de camp à côté de vous"}

var _recipes: Array = []
var _chosen := 0
var _list: VBoxContainer
var _scroll: ScrollContainer
var _headings := {} # poste -> son titre dans la liste
var _entries: Array[Button] = []
var _detail: VBoxContainer
var _progress: ProgressBar
var _craft_left := 0.0
var _craft_total := 0.0


func _ready() -> void:
	add_theme_constant_override("separation", 16)
	_recipes = Game.catalog.get_recipes()
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(250, 360)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = SIZE_EXPAND_FILL
	scroll.add_child(_list)
	add_child(scroll)
	_scroll = scroll
	_detail = VBoxContainer.new()
	_detail.size_flags_horizontal = SIZE_EXPAND_FILL
	_detail.add_theme_constant_override("separation", 8)
	add_child(_detail)
	_fill_list()
	Game.session.inventory_changed.connect(refresh)
	Game.session.craft_changed.connect(_on_craft)
	Game.session.quest_changed.connect(func(_news: String, _player: int) -> void: refresh())


func _process(delta: float) -> void:
	if _craft_left <= 0.0 or _progress == null:
		return
	_craft_left -= delta
	_progress.value = 1.0 - maxf(_craft_left, 0.0) / _craft_total


## Choisit la première recette de ce poste et l'amène en vue.
func focus_station(station: String) -> void:
	for i in _recipes.size():
		if _recipes[i].station == station:
			_chosen = i
			_scroll.ensure_control_visible.call_deferred(_entries.back())
			_scroll.ensure_control_visible.call_deferred(_headings[station])
			return


func refresh() -> void:
	for child in _detail.get_children():
		child.queue_free()
	_progress = null
	if _recipes.is_empty():
		_detail.add_child(UiStyle.label("Aucune recette (data/recipes.txt introuvable ?)", 15, UiStyle.DIM))
		return
	_show_recipe(_recipes[_chosen])


func _fill_list() -> void:
	for i in _recipes.size():
		var recipe: Dictionary = _recipes[i]
		if not _headings.has(recipe.station):
			_headings[recipe.station] = UiStyle.label(STATIONS.get(recipe.station, recipe.station), 14, UiStyle.DIM)
			_list.add_child(_headings[recipe.station])
		var entry := UiStyle.button(recipe.name)
		entry.alignment = HORIZONTAL_ALIGNMENT_LEFT
		entry.icon = UiStyle.icon(recipe.output.get("icon", ""))
		entry.expand_icon = true
		entry.custom_minimum_size = Vector2(0, 40)
		entry.pressed.connect(func() -> void:
			_chosen = i
			refresh())
		_entries.append(entry)
		_list.add_child(entry)


func _show_recipe(recipe: Dictionary) -> void:
	var title := HBoxContainer.new()
	var output := ItemSlot.new()
	output.show_item(recipe.output)
	title.add_child(output)
	title.add_child(UiStyle.label("%s\n%s · %.0f s" % [recipe.name, STATIONS.get(recipe.station, recipe.station), recipe.seconds], 18))
	_detail.add_child(title)
	_detail.add_child(UiStyle.label("Il faut :", 14, UiStyle.DIM))
	var owned := _owned_counts()
	var ready := true
	for input: Dictionary in recipe.inputs:
		var have: int = owned.get(input.get("key", ""), 0)
		ready = ready and have >= input.count
		var color := UiStyle.TEXT if have >= input.count else UiStyle.WARNING
		_detail.add_child(_ingredient_row(input, have, color))
	for step: String in recipe.needs:
		var found := Quest.has(step)
		ready = ready and found
		var part := {"name": Quest.name_of(step), "icon": Quest.icon_of(step), "count": 1}
		_detail.add_child(_ingredient_row(part, int(found), UiStyle.TEXT if found else UiStyle.WARNING))
	if recipe.milestone != "" and Quest.has(recipe.milestone):
		ready = false
		_detail.add_child(UiStyle.label("Le groupe l'a déjà.", 15, UiStyle.DIM))
	var at_station: bool = recipe.station == "hand" or Game.nearby_stations().has(recipe.station)
	if not at_station:
		_detail.add_child(UiStyle.label(NEEDS[recipe.station], 15, UiStyle.WARNING))
	var craft := UiStyle.button("Fabriquer")
	craft.disabled = not (ready and at_station)
	craft.pressed.connect(func() -> void: Game.session.request_craft(recipe.key))
	_detail.add_child(craft)
	_progress = ProgressBar.new()
	_progress.max_value = 1.0
	_progress.show_percentage = false
	_progress.visible = _craft_left > 0.0
	_detail.add_child(_progress)


## Une ligne « icône  nom  possédé / requis ».
func _ingredient_row(input: Dictionary, have: int, color: Color) -> HBoxContainer:
	var row := HBoxContainer.new()
	var picture := TextureRect.new()
	picture.texture = UiStyle.icon(input.get("icon", ""))
	picture.custom_minimum_size = Vector2(28, 28)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	row.add_child(picture)
	row.add_child(UiStyle.label("%s  %d / %d" % [input.get("name", "?"), have, input.count], 15, color))
	return row


func _owned_counts() -> Dictionary:
	var owned := {}
	for slot: Dictionary in Game.session.get_inventory():
		if slot.get("count", 0) > 0:
			owned[slot.key] = owned.get(slot.key, 0) + slot.count
	return owned


func _on_craft(_recipe_key: String, outcome: int, seconds: float) -> void:
	if outcome == OdysseeSession.CRAFT_STARTED:
		_craft_total = maxf(seconds, 0.01)
		_craft_left = seconds
	elif outcome == OdysseeSession.CRAFT_DONE:
		_craft_left = 0.0
	refresh()
