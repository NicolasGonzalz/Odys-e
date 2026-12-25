class_name OptionsPanel
extends VBoxContainer
## Les options (menu principal et pause) : touches, souris, son, image, une page à la fois.

signal closed

const PAGES := [
	["Touches", "res://scripts/ui/options/keys_page.gd"],
	["Souris", "res://scripts/ui/options/mouse_page.gd"],
	["Son", "res://scripts/ui/options/sound_page.gd"],
	["Image", "res://scripts/ui/options/image_page.gd"],
]
const PAGE_SIZE := Vector2(720, 400)

var _tabs: Array[Button] = []
var _pages: Array[Control] = []


func _init() -> void:
	add_theme_constant_override("separation", 14)
	add_child(UiStyle.label("Options", 26, UiStyle.ACCENT))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var holder := Control.new()
	holder.custom_minimum_size = PAGE_SIZE
	for i in PAGES.size():
		var tab := UiStyle.button(PAGES[i][0])
		tab.custom_minimum_size = Vector2(130, 38)
		tab.pressed.connect(show_page.bind(i))
		_tabs.append(tab)
		row.add_child(tab)
		var page: Control = load(PAGES[i][1]).new()
		page.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		_pages.append(page)
		holder.add_child(page)
	add_child(row)
	add_child(holder)
	var back := UiStyle.button("Retour")
	back.custom_minimum_size = Vector2(160, 40)
	back.size_flags_horizontal = SIZE_SHRINK_BEGIN
	back.pressed.connect(func() -> void: closed.emit())
	add_child(back)
	show_page(0)


func show_page(shown: int) -> void:
	SettingRow.mark(_tabs, shown)
	for i in _pages.size():
		_pages[i].visible = i == shown
