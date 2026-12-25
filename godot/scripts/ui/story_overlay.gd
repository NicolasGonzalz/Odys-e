extends Control
## Les moments d'histoire par-dessus la partie : le réveil dans la capsule (texte d'introduction
## du survivant) et la lecture d'un indice (texte complet, version abîmée, ou souvenir). Le temps
## continue : l'écran se referme seul, ou d'un clic, ou avec la touche d'interaction.

const INTRO_SECONDS := 14.0
const READING_SECONDS := 16.0

var _column: VBoxContainer
var _left := 0.0


func _ready() -> void:
	_column = OverlayPanel.build(self, 640.0)
	mouse_filter = MOUSE_FILTER_IGNORE
	for child in get_children():
		child.mouse_filter = MOUSE_FILTER_IGNORE
	visible = false
	Game.session.survivors_changed.connect(_on_survivors)
	Game.session.clue_read.connect(_on_clue_read)
	Game.session.clue_locked.connect(_on_clue_locked)


func _process(delta: float) -> void:
	if not visible:
		return
	_left -= delta
	if _left <= 0.0:
		visible = false


func _unhandled_input(event: InputEvent) -> void:
	if visible and (event.is_action_pressed("use") or event.is_action_pressed("primary")):
		visible = false


func _on_survivors(awakening: bool) -> void:
	var mine := Game.session.get_my_survivor()
	if not awakening or mine < 0 or LaunchOptions.all().has("trial"): # essai : droit au but
		return
	var lines := Game.catalog.get_intro(mine)
	_show("Réveil", "\n\n".join(lines), INTRO_SECONDS)


func _on_clue_read(index: int, fresh: bool) -> void:
	if not fresh:
		return # tout le journal revient à la connexion : rien à montrer
	var clue := Game.catalog.get_clue(index)
	var entry := _journal_entry(index)
	_show("%s · %s" % [clue.get("date", ""), clue.get("title", "")], ClueText.of(clue, entry), READING_SECONDS)


func _on_clue_locked(_index: int, owner: int) -> void:
	var name := ""
	for survivor: Dictionary in Game.catalog.get_survivors():
		if survivor.index == owner:
			name = survivor.name
	Game.notify("Ce document est chiffré pour un autre bracelet%s." % (" (%s)" % name if name else ""))


func _journal_entry(index: int) -> Dictionary:
	for entry: Dictionary in Game.session.get_journal():
		if entry.clue == index:
			return entry
	return {}


func _show(title: String, text: String, seconds: float) -> void:
	for child in _column.get_children():
		child.queue_free()
	_column.add_child(UiStyle.label(title, 22, UiStyle.ACCENT))
	_column.add_child(OverlayPanel.paragraph(text, 16))
	_column.add_child(UiStyle.label("%s ou clic : fermer" % KeyBindings.text("use"), 13, UiStyle.DIM))
	_left = seconds
	visible = true
