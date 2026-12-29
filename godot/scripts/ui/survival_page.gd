extends HBoxContainer
## Onglet Survie : à gauche l'heure, le temps qu'il fait et les besoins vitaux ; à droite le carnet de survie, ce que le
## survivant a appris en faisant.

const GAUGES := [["health", "sante", Color8(230, 90, 90)], ["stamina", "endurance", Color8(200, 230, 120)],
	["hunger", "faim", Color8(230, 170, 80)], ["thirst", "soif", Color8(90, 170, 230)],
	["warmth", "froid", Color8(170, 215, 240)], ["toxin", "toxine", Color8(160, 205, 70)], ["filter", "filtre", Color8(190, 184, 160)]]
const LEFT_WIDTH := 290.0
const ICON := Vector2(38, 38)

var _gauges := {}
var _hour := UiStyle.label("", 26)
var _weather := UiStyle.label("", 15, UiStyle.DIM)
var _air := UiStyle.label("", 15, UiStyle.DIM)
var _pages: VBoxContainer


func _ready() -> void:
	add_theme_constant_override("separation", 26)
	add_child(_build_state())
	add_child(_build_notebook())
	Game.session.note_written.connect(_on_note)


func refresh() -> void:
	for page in _pages.get_children():
		page.queue_free()
	var notes := Game.session.get_notes()
	notes.reverse() # la dernière chose apprise en premier
	for note: Dictionary in notes:
		_pages.add_child(_page(note))
	if notes.is_empty():
		_pages.add_child(UiStyle.label("Rien encore : récoltez, fabriquez, goûtez, chassez.", 14, UiStyle.DIM))


func _process(_delta: float) -> void:
	if not is_visible_in_tree():
		return
	var vitals := Game.connection.get_vitals()
	for key: String in _gauges:
		_gauges[key].value = vitals.get(key, Game.motion.get_stamina())
	_hour.text = "Jour %d   %s" % [Game.sky.day, Game.sky.clock_text()]
	_weather.text = "%s   ·   %d °C ressentis" % [Game.sky.weather_name(vitals.temperature <= 0 and not vitals.sheltered), vitals.temperature]
	_air.text = "Air toxique !" if vitals.gas > 0.02 else ("À l'abri" if vitals.sheltered else "Dehors")


func _build_state() -> Control:
	var column := VBoxContainer.new()
	column.custom_minimum_size.x = LEFT_WIDTH
	column.add_theme_constant_override("separation", 9)
	for line: Label in [_hour, _weather, _air]:
		column.add_child(line)
	for spec: Array in GAUGES:
		var gauge := Gauge.new(spec[1], spec[2])
		gauge.custom_minimum_size = Vector2(LEFT_WIDTH, 22)
		gauge.bad_when_full = spec[0] == "toxin"
		_gauges[spec[0]] = gauge
		column.add_child(gauge)
	return column


func _build_notebook() -> Control:
	var column := VBoxContainer.new()
	column.size_flags_horizontal = SIZE_EXPAND_FILL
	column.add_child(UiStyle.label("Carnet de survie", 18))
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_pages = VBoxContainer.new()
	_pages.size_flags_horizontal = SIZE_EXPAND_FILL
	_pages.add_theme_constant_override("separation", 8)
	scroll.add_child(_pages)
	column.add_child(scroll)
	return column


## Une page : l'icône, ce que c'est, ce qu'on en sait.
func _page(note: Dictionary) -> Control:
	var written := SurvivalNotes.page(note.kind, note.subject)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var picture := TextureRect.new()
	picture.texture = UiStyle.icon(written.icon)
	picture.custom_minimum_size = ICON
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	row.add_child(picture)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = SIZE_EXPAND_FILL
	words.add_theme_constant_override("separation", 0)
	words.add_child(UiStyle.label("%s   ·   %s" % [written.title, SurvivalNotes.TITLES.get(note.kind, "")], 15))
	var known := UiStyle.label(written.text, 13, UiStyle.DIM)
	known.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(known)
	row.add_child(words)
	return row


func _on_note(kind: int, subject: int, fresh: bool) -> void:
	if fresh:
		Game.notify("Carnet : %s" % SurvivalNotes.page(kind, subject).title, "journal")
	if is_visible_in_tree():
		refresh()
