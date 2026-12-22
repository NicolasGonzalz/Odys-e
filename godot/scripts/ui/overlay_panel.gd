class_name OverlayPanel
## Panneau centré à l'allure de l'hologramme, pour les écrans par-dessus la partie : connexion,
## choix du survivant, lecture d'un indice, pause.


## Un fond assombri plein écran, et le panneau centré (à remplir) dedans.
static func build(parent: Control, width := 560.0) -> VBoxContainer:
	parent.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0, 0.03, 0.05, 0.55)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	parent.add_child(shade)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiStyle.box(UiStyle.GLASS, UiStyle.GLASS_EDGE, 16, 2))
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	panel.custom_minimum_size = Vector2(width, 0)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 12)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 18)
	margin.add_child(column)
	panel.add_child(margin)
	parent.add_child(panel)
	return column


## Un texte qui passe à la ligne, de la largeur du panneau.
static func paragraph(text: String, font_size := 16, color := UiStyle.TEXT) -> Label:
	var shown := UiStyle.label(text, font_size, color)
	shown.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	shown.custom_minimum_size = Vector2(300, 0)
	return shown
