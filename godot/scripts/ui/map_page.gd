extends VBoxContainer
## Onglet Carte : la carte commune et ses souvenirs à reporter (T074), sa position, celle des
## autres joueurs.

var _view: MapView


func _ready() -> void:
	add_theme_constant_override("separation", 8)
	_view = MapView.new()
	_view.size_flags_vertical = SIZE_EXPAND_FILL
	add_child(_view)
	add_child(UiStyle.label("Clair : carte commune   ·   Brumeux : vos souvenirs, à reporter à une table de cartographie", 13, UiStyle.DIM))


func refresh() -> void:
	_view.rebuild_fog()


func set_accent(color: Color) -> void:
	_view.accent = color
