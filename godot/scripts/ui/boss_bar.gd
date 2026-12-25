extends Control
## La vie du boss qu'on combat, en haut de l'écran : son nom, une barre qui se vide (le blanc montre ce
## qu'on vient d'enlever), un éclat quand on touche le point faible.

## Par espèce (net::kBossSpeciesShift) : son nom, et ce qu'on lit à sa mort.
const NAMES := [["La Sentinelle des Portes", "est vaincue"], ["La Mère des marais", "est vaincue"], ["Le Décontamineur", "est vaincu"],
	["Le Gardien du recrutement", "est vaincu"], ["Le Foreur", "est vaincu"]]
const WIDTH := 520.0
const HEIGHT := 14.0
const TOP := 54.0
const LIFE := Color8(232, 92, 60)
const WEAK := 2
const DEFEATED_SECONDS := 6.0

var _species := 0
var _health := 0
var _max := 0
var _trail := 1.0 # la partie blanche, qui suit avec du retard
var _shown := 0.0
var _flash := 0.0
var _defeated_left := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	Game.session.boss_status.connect(_on_status)
	Game.session.boss_hit.connect(_on_hit)


func _process(delta: float) -> void:
	_defeated_left -= delta
	var wanted := _max > 0 and (_health > 0 or _defeated_left > 0.0)
	if not wanted and _shown == 0.0:
		return
	_shown = move_toward(_shown, 1.0 if wanted else 0.0, delta * 1.5)
	_trail = maxf(_fraction(), move_toward(_trail, _fraction(), delta * 0.25))
	_flash = move_toward(_flash, 0.0, delta * 3.0)
	queue_redraw()


func _draw() -> void:
	if _shown == 0.0:
		return
	var area := Rect2((size.x - WIDTH) / 2.0, TOP, WIDTH, HEIGHT)
	var font := get_theme_default_font()
	var title: String = NAMES[_species][0] if _health > 0 else " ".join(NAMES[_species])
	draw_string_outline(font, area.position + Vector2(0, -10), title, HORIZONTAL_ALIGNMENT_CENTER, WIDTH, 20, 5, Color(0, 0, 0, 0.55 * _shown))
	draw_string(font, area.position + Vector2(0, -10), title, HORIZONTAL_ALIGNMENT_CENTER, WIDTH, 20, Color(UiStyle.TEXT, _shown))
	draw_style_box(UiStyle.box(Color(0.05, 0.05, 0.06, 0.8 * _shown), Color(1, 1, 1, 0.35 * _shown), 5), area)
	var inner := area.grow(-3.0)
	draw_rect(Rect2(inner.position, Vector2(inner.size.x * _trail, inner.size.y)), Color(1, 1, 1, 0.7 * _shown))
	draw_rect(Rect2(inner.position, Vector2(inner.size.x * _fraction(), inner.size.y)), Color(LIFE.lerp(Color(1.0, 0.9, 0.5), _flash), _shown))


func _fraction() -> float:
	return float(_health) / _max if _max > 0 else 0.0


func _on_status(boss: int, health: int, max_health: int) -> void:
	if max_health == 0: # le combat est fini : la barre s'efface telle quelle
		_max = 0
		return
	if _max == 0:
		_trail = 1.0
	for shown: Dictionary in Game.connection.get_bosses():
		if shown.id == boss:
			_species = shown.species
	if health == 0 and _health > 0:
		_defeated_left = DEFEATED_SECONDS
	_health = health
	_max = max_health


func _on_hit(_boss: int, _player: int, kind: int, _damage: int) -> void:
	if kind == WEAK:
		_flash = 1.0
