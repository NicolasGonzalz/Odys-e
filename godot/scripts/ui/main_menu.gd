extends Control
## Menu principal (docs/MODES.md) : Solo, Rejoindre, Héberger, Options, Quitter. À gauche les entrées, à côté la page
## ouverte. Les options d'essai de la ligne de commande le sautent.

const EDGE := Vector2(70.0, 56.0)
const PAGE_LEFT := 470.0

var _name: LineEdit
var _page: Control
var _status := UiStyle.label("", 16, UiStyle.WARNING)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if LaunchOptions.skips_menu():
		_start_from_options.call_deferred()
		return
	add_child(preload("res://scripts/ui/menu/backdrop.gd").new())
	_build()
	var wanted: String = LaunchOptions.all().get("menu", Game.menu_page) # « --menu solo » : essais de rendu
	Game.menu_page = ""
	_open(wanted)
	if LaunchOptions.all().has("menu-shot"):
		var capture := preload("res://scripts/screenshot.gd").new()
		capture.path = LaunchOptions.all()["menu-shot"]
		capture.wait_seconds = 2.0
		add_child(capture)


func _start_from_options() -> void:
	var options := LaunchOptions.all()
	var player_name: String = options.get("name", PlayerSettings.get_value("name", "Survivant"))
	if options.has("solo"):
		var world := SoloWorlds.folder().path_join(SoloWorlds.clean(options.get("save", "monde")) + SoloWorlds.SUFFIX)
		Game.play_solo(player_name, world, options.get("trial", ""))
	elif options.has("connect"):
		Game.join_game(options.connect, player_name, options.get("invite", ""))
	else:
		get_tree().change_scene_to_file(Game.GAME_SCENE) # seul, sans serveur


func _build() -> void:
	var column := VBoxContainer.new()
	column.position = EDGE
	column.add_theme_constant_override("separation", 2)
	var title := UiStyle.label("ODYSSÉE", 78, UiStyle.PAPER)
	title.add_theme_font_override("font", UiStyle.BOLD)
	column.add_child(title)
	column.add_child(UiStyle.label("Le monde a repris ses droits.", 19, Color(UiStyle.PAPER, 0.7)))
	column.add_child(_gap(26))
	for spec: Array in [["Jouer seul", "solo"], ["Rejoindre une partie", "rejoindre"], ["Héberger ma partie", "heberger"], ["Options", "options"]]:
		column.add_child(MenuParts.entry(spec[0], _open.bind(spec[1])))
	column.add_child(MenuParts.entry("Quitter", func() -> void: get_tree().quit()))
	column.add_child(_gap(22))
	_name = MenuParts.field(column, "Votre nom", PlayerSettings.get_value("name", "Survivant"))
	_name.custom_minimum_size.x = 330
	_name.text_changed.connect(func(text: String) -> void: PlayerSettings.set_values({"name": text.strip_edges()}))
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.custom_minimum_size.x = 330
	column.add_child(_status)
	add_child(column)


func _open(page: String) -> void:
	if _page:
		_page.queue_free()
		_page = null
	var content := _content(page)
	if content == null:
		return
	var parts := MenuParts.panel(620.0)
	_page = parts[0]
	_page.position = Vector2(PAGE_LEFT, EDGE.y)
	parts[1].add_child(content)
	add_child(_page)


func _content(page: String) -> Control:
	match page:
		"solo":
			var solo := preload("res://scripts/ui/menu/solo_page.gd").new()
			solo.chosen.connect(_play)
			return _titled("Vos mondes", "Seul, le jeu se met vraiment en pause. Un monde peut être ouvert plus tard à des amis.", solo)
		"heberger":
			var host := preload("res://scripts/ui/menu/solo_page.gd").new()
			host.button_text = "Ouvrir"
			host.chosen.connect(_host)
			return _titled("Héberger ma partie", "Votre monde, ouvert à trois amis. L'adresse et le code à leur donner s'affichent dans le menu pause.", host)
		"rejoindre":
			var join := preload("res://scripts/ui/menu/join_page.gd").new()
			join.joined.connect(_join)
			return _titled("Rejoindre une partie", "", join)
		"options":
			var options := OptionsPanel.new()
			options.closed.connect(_open.bind(""))
			return options
	return null


func _titled(title: String, text: String, content: Control) -> Control:
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	column.add_child(UiStyle.label(title, 26, UiStyle.ACCENT))
	if text != "":
		column.add_child(OverlayPanel.paragraph(text, 15, UiStyle.DIM))
	column.add_child(content)
	return column


func _play(world: String) -> void:
	if not Game.play_solo(_player_name(), world):
		_status.text = "Impossible de lancer le serveur local (odyssee_server introuvable ?)."


func _host(world: String) -> void:
	if not Game.host_game(_player_name(), world):
		_status.text = "Impossible de lancer le serveur local (odyssee_server introuvable ?)."


func _join(address: String, invite: String) -> void:
	if not Game.join_game(address, _player_name(), invite):
		_status.text = Game.connection.get_status()


func _player_name() -> String:
	var shown := _name.text.strip_edges()
	return shown if shown != "" else "Survivant"


func _gap(height: float) -> Control:
	var gap := Control.new()
	gap.custom_minimum_size.y = height
	return gap
