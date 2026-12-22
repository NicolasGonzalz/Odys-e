extends Control
## Choix du survivant (T049) : à la première connexion à un monde, on incarne l'un des quatre,
## s'il n'est pas déjà pris par un autre joueur. Le serveur confirme par survivors_changed.

var _cards: HBoxContainer


func _ready() -> void:
	var column := OverlayPanel.build(self, 1100.0)
	var title := UiStyle.label("Qui êtes-vous ?", 28, UiStyle.ACCENT)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(title)
	column.add_child(OverlayPanel.paragraph("Quatre capsules de stase se sont ouvertes. Choisissez votre survivant : chacun a son passé, ses souvenirs et ce qu'il sait faire.", 15, UiStyle.DIM))
	_cards = HBoxContainer.new()
	_cards.add_theme_constant_override("separation", 14)
	column.add_child(_cards)
	visible = false
	Game.session.survivors_changed.connect(func(_awakening: bool) -> void: _update())


func _process(_delta: float) -> void:
	if _must_choose() != visible:
		_update()


func _must_choose() -> bool:
	return Game.connection.get_state() == OdysseeConnection.CONNECTED \
		and Game.session.knows_survivors() and Game.session.get_my_survivor() < 0


func _update() -> void:
	var was_visible := visible
	visible = _must_choose()
	if not visible:
		if was_visible: # choisi : retour au jeu
			Game.menu_open = false
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	if LaunchOptions.all().has("survivor"): # essais : choix sans clic
		Game.session.request_choose_survivor(int(LaunchOptions.all().survivor))
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Game.menu_open = true
	for child in _cards.get_children():
		child.queue_free()
	for survivor: Dictionary in Game.session.get_survivors():
		_cards.add_child(_card(survivor))


func _card(survivor: Dictionary) -> Control:
	var accent := UiStyle.survivor_accent(survivor.key)
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(250, 280)
	panel.add_theme_stylebox_override("panel", UiStyle.box(UiStyle.SLOT, accent, 10, 2))
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 8)
	column.add_child(UiStyle.label(survivor.name, 22, accent))
	column.add_child(UiStyle.label("Capsule %s" % survivor.capsule, 14, UiStyle.DIM))
	column.add_child(UiStyle.label(survivor.specialty, 17))
	var skill := OverlayPanel.paragraph(survivor.skill, 14, UiStyle.DIM)
	skill.custom_minimum_size = Vector2(220, 0)
	skill.size_flags_vertical = SIZE_EXPAND_FILL
	column.add_child(skill)
	var choose := UiStyle.button("Déjà incarné" if survivor.taken else "Incarner")
	choose.disabled = survivor.taken
	choose.pressed.connect(func() -> void: Game.session.request_choose_survivor(survivor.index))
	column.add_child(choose)
	panel.add_child(column)
	return panel
