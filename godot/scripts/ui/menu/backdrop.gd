extends Control
## Le fond du menu : des vues du jeu qui se fondent l'une dans l'autre en avançant doucement, plus sombres à
## gauche, là où sont les entrées. Images : art/ui/menu_*.jpg.

const VIEWS := ["ville", "plaine", "marais", "neige"]
const SECONDS := 14.0
const FADE := 2.5
const DRIFT := 0.05 # agrandissement pendant qu'une vue est là

var _images: Array[Texture2D] = []
var _elapsed := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	for view: String in VIEWS:
		var file := "res://assets/ui/menu_%s.jpg" % view
		if ResourceLoader.exists(file):
			_images.append(load(file))
	_elapsed = randi_range(0, VIEWS.size() - 1) * SECONDS


func _process(delta: float) -> void:
	_elapsed += delta
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.07, 0.09))
	if not _images.is_empty():
		var turn := int(_elapsed / SECONDS)
		var here := fmod(_elapsed, SECONDS)
		_draw_view(turn, here + FADE, 1.0)
		if here > SECONDS - FADE:
			_draw_view(turn + 1, here - (SECONDS - FADE), (here - (SECONDS - FADE)) / FADE)
	_draw_shade()


func _draw_view(turn: int, age: float, strength: float) -> void:
	var image := _images[turn % _images.size()]
	var fit := maxf(size.x / image.get_width(), size.y / image.get_height()) * (1.0 + DRIFT * age / SECONDS)
	var shown := image.get_size() * fit
	draw_texture_rect(image, Rect2((size - shown) / 2.0, shown), false, Color(1, 1, 1, strength))


func _draw_shade() -> void:
	var dark := Color(0.01, 0.04, 0.05, 0.86)
	var clear := Color(dark, 0.12)
	var edge := size.x * 0.62
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(edge, 0), Vector2(edge, size.y), Vector2(0, size.y)]), PackedColorArray([dark, clear, clear, dark]))
	draw_rect(Rect2(edge, 0, size.x - edge, size.y), clear)
