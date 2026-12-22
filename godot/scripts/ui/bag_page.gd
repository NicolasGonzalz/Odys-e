extends HBoxContainer
## Onglet Sac : les 25 cases (la première ligne est la barre d'outils) et la fiche de l'objet
## choisi. Un clic prend un objet, un second clic le pose (échange ou regroupement, vérifié par le
## serveur).

const COLUMNS := 5

var _slots: Array[ItemSlot] = []
var _picked := -1
var _detail: VBoxContainer


func _ready() -> void:
	add_theme_constant_override("separation", 24)
	add_child(_build_grid())
	_detail = VBoxContainer.new()
	_detail.size_flags_horizontal = SIZE_EXPAND_FILL
	_detail.add_theme_constant_override("separation", 8)
	add_child(_detail)
	Game.session.inventory_changed.connect(refresh)


func refresh() -> void:
	var inventory := Game.session.get_inventory()
	for slot in _slots:
		slot.show_item(inventory[slot.index] if slot.index < inventory.size() else {})
		slot.selected = slot.index == _picked
	_show_detail()


func set_accent(color: Color) -> void:
	for slot in _slots:
		slot.accent = color


func _build_grid() -> Control:
	var column := VBoxContainer.new()
	column.add_child(UiStyle.label("Barre d'outils, puis le sac", 13, UiStyle.DIM))
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	for i in COLUMNS * 5:
		var slot := ItemSlot.new()
		slot.index = i
		slot.pressed.connect(_on_slot)
		_slots.append(slot)
		grid.add_child(slot)
	column.add_child(grid)
	return column


func _on_slot(index: int) -> void:
	if _picked < 0:
		if _slots[index].item.get("count", 0) > 0:
			_picked = index
	elif _picked == index:
		_picked = -1
	else:
		Game.session.request_move_item(_picked, index)
		_picked = -1
	refresh()


func _show_detail() -> void:
	for child in _detail.get_children():
		child.queue_free()
	if _picked < 0:
		_detail.add_child(UiStyle.label("Cliquez un objet pour le prendre,\npuis une case pour l'y poser.", 15, UiStyle.DIM))
		return
	var item: Dictionary = _slots[_picked].item
	var picture := TextureRect.new()
	picture.texture = UiStyle.icon(item.get("icon", ""))
	picture.custom_minimum_size = Vector2(128, 128)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_detail.add_child(picture)
	_detail.add_child(UiStyle.label("%s × %d" % [item.get("name", "?"), item.get("count", 0)], 20))
	_detail.add_child(UiStyle.label("Cliquez une case pour l'y poser.", 14, UiStyle.DIM))
