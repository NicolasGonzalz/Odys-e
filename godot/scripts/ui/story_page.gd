extends VBoxContainer
## Onglet Histoire : la frise des indices lus et les souvenirs (T087).


func _ready() -> void:
	add_child(UiStyle.label("À venir (T087).", 15, UiStyle.DIM))


func refresh() -> void:
	pass
