class_name MapView
extends Control
## La carte du bracelet (T074) : les couleurs du relief, voilées là où l'on n'est jamais allé.
## Clair : la carte commune (reportée aux tables de cartographie). Brumeux : ses souvenirs, pas
## encore reportés. Sombre : inconnu. Par-dessus : soi (flèche), les autres joueurs, les lieux.

const UNKNOWN := Color(0.01, 0.06, 0.08, 0.94)
const PENDING := Color(0.05, 0.22, 0.26, 0.55)

signal place_picked(id: String)

const ZOOM_MAX := 8.0
const PICK_PX := 22.0

var accent := UiStyle.ACCENT
var movable := false # la grande carte : molette, glisser, clic
var _zoom := 1.0
var _shift := Vector2.ZERO # du centre de la carte, en pixels
var _dragged := 0.0
var _fog: ImageTexture


func _init() -> void:
	custom_minimum_size = Vector2(560, 330)
	clip_contents = true
	Game.session.map_changed.connect(rebuild_fog)


func _process(_delta: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


func show_all() -> void:
	_zoom = 1.0
	_shift = Vector2.ZERO


func _gui_input(event: InputEvent) -> void:
	if not movable:
		return
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_shift += event.relative
		_dragged += event.relative.length()
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_dragged = 0.0
		elif _dragged < 6.0:
			_pick(event.position)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom_at(event.position, 1.2)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom_at(event.position, 1.0 / 1.2)


## Le point sous la souris reste sous la souris.
func _zoom_at(at: Vector2, factor: float) -> void:
	var before := _zoom
	_zoom = clampf(_zoom * factor, 1.0, ZOOM_MAX)
	var from := at - size / 2.0
	_shift = from - (from - _shift) * (_zoom / before)
	if _zoom == 1.0:
		_shift = Vector2.ZERO


func _pick(at: Vector2) -> void:
	var nearest := PICK_PX
	var found := ""
	for place in PlacesKnown.seen():
		var away := _to_map(place.position, _map_area()).distance_to(at)
		if away < nearest:
			nearest = away
			found = place.id
	if found != "":
		place_picked.emit(found)


## Une image d'un pixel par carré de carte (64 m), transparente là où le carré est connu.
func rebuild_fog() -> void:
	var chunk := float(OdysseeSession.get_map_chunk_meters())
	var world := Game.world.get_size()
	var count := Vector2i(ceili(world.x / chunk), ceili(world.y / chunk))
	if count.x <= 0 or count.y <= 0:
		return
	var image := Image.create(count.x, count.y, false, Image.FORMAT_RGBA8)
	image.fill(UNKNOWN)
	for cell: Vector2i in Game.session.get_map_chunks(false):
		_paint(image, cell, PENDING)
	for cell: Vector2i in Game.session.get_map_chunks(true):
		_paint(image, cell, Color.TRANSPARENT)
	_fog = ImageTexture.create_from_image(image)
	queue_redraw()


func _paint(image: Image, cell: Vector2i, color: Color) -> void:
	if cell.x >= 0 and cell.y >= 0 and cell.x < image.get_width() and cell.y < image.get_height():
		image.set_pixelv(cell, color)


func _draw() -> void:
	var area := _map_area()
	if area.size == Vector2.ZERO:
		draw_string(get_theme_default_font(), Vector2(10, 30), "Pas de carte chargée.",
			HORIZONTAL_ALIGNMENT_LEFT, -1, 15, UiStyle.DIM)
		return
	if Game.colormap:
		draw_texture_rect(Game.colormap, area, false)
	if _fog == null:
		rebuild_fog()
	if _fog:
		draw_texture_rect(_fog, area, false)
	draw_rect(area, UiStyle.GLASS_EDGE, false, 1.0)
	_draw_places(area)
	for player: Dictionary in Game.connection.get_remote_players():
		draw_circle(_to_map(player.position, area), 4.0, UiStyle.TEXT)
	_draw_self(area)


## La carte entière, à l'échelle, centrée dans le contrôle (sauf approchée ou déplacée).
func _map_area() -> Rect2:
	var world := Game.world.get_size()
	if world.x <= 0.0 or world.y <= 0.0:
		return Rect2()
	var scale := minf(size.x / world.x, size.y / world.y) * _zoom
	var shown := world * scale
	return Rect2((size - shown) / 2.0 + _shift, shown)


func _to_map(position: Vector3, area: Rect2) -> Vector2:
	var world := Game.world.get_size()
	return area.position + Vector2(position.x / world.x, position.z / world.y) * area.size


## Les lieux nommés déjà vus (pas de nom sur l'inconnu : la carte se découvre).
func _draw_places(area: Rect2) -> void:
	var letters := 17 if movable else 12
	for place in PlacesKnown.seen():
		var at := _to_map(place.position, area)
		var aimed: bool = place.id == PlacesKnown.target
		var color := UiStyle.GOAL if aimed else UiStyle.PAPER
		draw_circle(at, letters * 0.28, Color(0, 0, 0, 0.6))
		draw_circle(at, letters * 0.2, color)
		if aimed:
			draw_arc(at, letters * 0.6, 0.0, TAU, 24, color, 2.0, true)
		var name := PlacesKnown.name_of(place.id)
		draw_string_outline(UiStyle.PLAIN, at + Vector2(9, -5), name, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, 5, Color(0, 0, 0, 0.55))
		draw_string(UiStyle.PLAIN, at + Vector2(9, -5), name, HORIZONTAL_ALIGNMENT_LEFT, -1, letters, color)


func _draw_self(area: Rect2) -> void:
	var camera := get_viewport().get_camera_3d()
	var at := _to_map(Game.motion.get_feet_position(), area)
	var heading := camera.global_rotation.y if camera else 0.0
	var forward := Vector2(-sin(heading), -cos(heading)) # -Z de Godot = haut de la carte
	var side := Vector2(-forward.y, forward.x)
	var arrow := PackedVector2Array([at + forward * 9.0, at - forward * 5.0 + side * 5.0,
		at - forward * 5.0 - side * 5.0])
	draw_colored_polygon(arrow, accent)
