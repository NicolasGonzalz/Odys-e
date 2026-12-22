extends VBoxContainer
## Onglet Carte : la carte commune et ses souvenirs à reporter (T087).


func _ready() -> void:
	add_child(UiStyle.label("À venir (T087).", 15, UiStyle.DIM))


func refresh() -> void:
	pass
