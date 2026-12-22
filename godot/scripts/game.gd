extends Node
## Le jeu côté Godot (autoload « Game ») : la carte, les données, le lien avec le serveur et le
## déplacement du joueur local, partagés par toutes les scènes. La logique vit dans l'extension C++ (shared/).

var world := OdysseeWorld.new()
var catalog := OdysseeCatalog.new()
var connection := OdysseeConnection.new()
var motion := OdysseeMotion.new()


func _ready() -> void:
	InputActions.install()
	world.load(GamePaths.world_file())
	catalog.load(GamePaths.data_dir())
	connection.set_world(world)
	motion.setup(world, connection)


# L'autoload passe avant les scènes : elles voient le réseau de cette image.
func _process(delta: float) -> void:
	connection.poll(delta)


func _exit_tree() -> void:
	connection.disconnect_from_server()


## Le marqueur `id` s'il existe, sinon le premier point d'apparition de la carte (sinon le centre).
func spawn_point(id := "") -> Dictionary:
	var markers := world.get_markers()
	for marker: Dictionary in markers:
		if marker.id == id and marker.kind != 0:
			return marker
	for marker: Dictionary in markers:
		if marker.kind == 0:
			return marker
	var size := world.get_size()
	return {"position": Vector3(size.x / 2.0, 50.0, size.y / 2.0), "heading": 0.0}
