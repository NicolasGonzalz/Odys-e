extends HBoxContainer
## Onglet Sac : les 25 cases (la première ligne est la barre d'outils) et la fiche de l'objet choisi, ou le
## coffre ouvert à sa place. Un clic prend un objet, un second clic le pose (échange ou regroupement, vérifié
## par le serveur) ; Maj + clic l'envoie de l'autre côté.

const COLUMNS := 5
const BAG_SLOTS := COLUMNS * 5

var _slots: Array[ItemSlot] = [] # le sac, puis les cases du coffre
var _picked := -1
var _side: VBoxContainer # à droite : fiche ou coffre
var _accent := UiStyle.ACCENT


func _ready() -> void:
	add_theme_constant_override("separation", 24)
	add_child(_build_grid("Barre d'outils, puis le sac", 0, BAG_SLOTS))
	_side = VBoxContainer.new()
	_side.size_flags_horizontal = SIZE_EXPAND_FILL
	_side.add_theme_constant_override("separation", 8)
	add_child(_side)
	Game.session.inventory_changed.connect(refresh)
	Game.session.chest_changed.connect(_on_chest)


func refresh() -> void:
	var items := Game.session.get_inventory()
	items.append_array(Game.session.get_chest())
	for slot in _slots:
		slot.show_item(items[slot.index] if slot.index < items.size() else {})
		slot.selected = slot.index == _picked
	if _slots.size() == BAG_SLOTS:
		_show_detail()


func set_accent(color: Color) -> void:
	_accent = color
	for slot in _slots:
		slot.accent = color


## Le coffre s'ouvre, change ou se referme.
func _on_chest() -> void:
	var chest := Game.session.get_chest()
	if _slots.size() != BAG_SLOTS + chest.size():
		_slots.resize(BAG_SLOTS)
		_picked = -1
		_clear_side()
		if not chest.is_empty():
			_side.add_child(_build_grid("Coffre · Maj + clic : tout envoyer", BAG_SLOTS, chest.size()))
	refresh()


func _build_grid(title: String, first: int, count: int) -> Control:
	var column := VBoxContainer.new()
	column.add_child(UiStyle.label(title, 13, UiStyle.DIM))
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	for i in range(first, first + count):
		var slot := ItemSlot.new()
		slot.index = i
		slot.accent = _accent
		slot.pressed.connect(_on_slot)
		if count > BAG_SLOTS: # coffre de métal : une ligne de plus dans la même hauteur
			slot.custom_minimum_size *= 0.82
		_slots.append(slot)
		grid.add_child(slot)
	column.add_child(grid)
	return column


func _on_slot(index: int) -> void:
	var full: bool = _slots[index].item.get("count", 0) > 0
	if Input.is_key_pressed(KEY_SHIFT) and full and _slots.size() > BAG_SLOTS:
		_send_across(index)
		_picked = -1
	elif _picked < 0:
		_picked = index if full else -1
	elif _picked == index:
		_picked = -1
	else:
		_move(_picked, index)
		_picked = -1
	refresh()


## Vers l'autre rangement : une pile du même objet, sinon la première case vide.
func _send_across(index: int) -> void:
	var others := range(BAG_SLOTS, _slots.size()) if index < BAG_SLOTS else range(BAG_SLOTS)
	var empty := -1
	for other: int in others:
		var item := _slots[other].item
		if item.get("count", 0) == 0:
			empty = other if empty < 0 else empty
		elif item.key == _slots[index].item.key and item.count + _slots[index].item.count <= item.stack:
			_move(index, other)
			return
	if empty >= 0:
		_move(index, empty)


func _move(from: int, to: int) -> void:
	if maxi(from, to) >= BAG_SLOTS:
		Game.session.request_move_chest_item(from, to)
	else:
		Game.session.request_move_item(from, to)


func _clear_side() -> void:
	for child in _side.get_children():
		child.queue_free()


func _show_detail() -> void:
	_clear_side()
	if _picked < 0:
		_side.add_child(UiStyle.label("Cliquez un objet pour le prendre,\npuis une case pour l'y poser.", 15, UiStyle.DIM))
		return
	var item: Dictionary = _slots[_picked].item
	var picture := TextureRect.new()
	picture.texture = UiStyle.icon(item.get("icon", ""))
	picture.custom_minimum_size = Vector2(128, 128)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_side.add_child(picture)
	_side.add_child(UiStyle.label("%s × %d" % [item.get("name", "?"), item.get("count", 0)], 20))
	_side.add_child(UiStyle.label("Cliquez une case pour l'y poser.", 14, UiStyle.DIM))
