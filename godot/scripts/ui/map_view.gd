class_name MapView
extends Control
## La carte du bracelet (T074) : les couleurs du relief, voilées là où l'on n'est jamais allé.
## Clair : la carte commune (reportée aux tables de cartographie). Brumeux : ses souvenirs, pas
## encore reportés. Sombre : inconnu. Par-dessus : soi (flèche), les autres joueurs, les lieux.

const UNKNOWN := Color(0.01, 0.06, 0.08, 0.94)
const PENDING := Color(0.05, 0.22, 0.26, 0.55)

var accent := UiStyle.ACCENT
var _fog: ImageTexture
var _known := {} # Vector2i -> true : carrés vus (carte commune ou souvenirs)


func _init() -> void:
	custom_minimum_size = Vector2(560, 330)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST # un pixel de brume par carré de carte
	Game.session.map_changed.connect(rebuild_fog)


func _process(_delta: float) -> void:
	if is_visible_in_tree():
		queue_redraw()


## Une image d'un pixel par carré de carte (64 m), transparente là où le carré est connu.
func rebuild_fog() -> void:
	var chunk := float(OdysseeSession.get_map_chunk_meters())
	var world := Game.world.get_size()
	var count := Vector2i(ceili(world.x / chunk), ceili(world.y / chunk))
	if count.x <= 0 or count.y <= 0:
		return
	var image := Image.create(count.x, count.y, false, Image.FORMAT_RGBA8)
	image.fill(UNKNOWN)
	_known.clear()
	for cell: Vector2i in Game.session.get_map_chunks(false):
		_paint(image, cell, PENDING)
	for cell: Vector2i in Game.session.get_map_chunks(true):
		_paint(image, cell, Color.TRANSPARENT)
	_fog = ImageTexture.create_from_image(image)
	queue_redraw()


func _paint(image: Image, cell: Vector2i, color: Color) -> void:
	if cell.x >= 0 and cell.y >= 0 and cell.x < image.get_width() and cell.y < image.get_height():
		image.set_pixelv(cell, color)
		_known[cell] = true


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


## La carte entière, à l'échelle, centrée dans le contrôle.
func _map_area() -> Rect2:
	var world := Game.world.get_size()
	if world.x <= 0.0 or world.y <= 0.0:
		return Rect2()
	var scale := minf(size.x / world.x, size.y / world.y)
	var shown := world * scale
	return Rect2((size - shown) / 2.0, shown)


func _to_map(position: Vector3, area: Rect2) -> Vector2:
	var world := Game.world.get_size()
	return area.position + Vector2(position.x / world.x, position.z / world.y) * area.size


## Les lieux nommés déjà vus (pas de nom sur l'inconnu : la carte se découvre).
func _draw_places(area: Rect2) -> void:
	var chunk := float(OdysseeSession.get_map_chunk_meters())
	for marker: Dictionary in Game.world.get_markers():
		var cell := Vector2i(floori(marker.position.x / chunk), floori(marker.position.z / chunk))
		if marker.kind == 1 and _known.has(cell): # lieu nommé
			var at := _to_map(marker.position, area)
			draw_circle(at, 2.0, UiStyle.DIM)
			draw_string(get_theme_default_font(), at + Vector2(4, -4), marker.id.replace("_", " "),
				HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UiStyle.DIM)


func _draw_self(area: Rect2) -> void:
	var camera := get_viewport().get_camera_3d()
	var at := _to_map(Game.motion.get_feet_position(), area)
	var heading := camera.global_rotation.y if camera else 0.0
	var forward := Vector2(-sin(heading), -cos(heading)) # -Z de Godot = haut de la carte
	var side := Vector2(-forward.y, forward.x)
	var arrow := PackedVector2Array([at + forward * 9.0, at - forward * 5.0 + side * 5.0,
		at - forward * 5.0 - side * 5.0])
	draw_colored_polygon(arrow, accent)
