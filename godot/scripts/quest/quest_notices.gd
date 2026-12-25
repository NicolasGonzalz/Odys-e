extends Node
## Quand le groupe avance dans la trame : une annonce et un son pour tout le monde, où qu'on soit.


func _ready() -> void:
	Game.session.quest_changed.connect(_on_changed)


func _on_changed(news: String, player: int) -> void:
	if news == "":
		return # l'état à l'arrivée
	var text: String = Quest.STEPS[news][2]
	if player != Game.connection.get_player_id():
		text += " (%s)" % Game.session.get_player_look(player).get("name", "un coéquipier")
	Game.notify(text, Quest.icon_of(news))
	Sounds.play_ui("indice")
	if news in Quest.SHARDS and Quest.SHARDS.all(Quest.has):
		Game.notify("Les trois morceaux sont réunis : refondez la clé à la forge", "grande_cle")
