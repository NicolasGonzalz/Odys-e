extends Node
## Le jeu côté Godot (autoload « Game ») : la carte, les données, le lien avec le serveur et le
## déplacement du joueur local, partagés par toutes les scènes. La logique vit dans l'extension C++ (shared/).

var world := OdysseeWorld.new()
var catalog := OdysseeCatalog.new()
var connection := OdysseeConnection.new()
var motion := OdysseeMotion.new()
var session := OdysseeSession.new()

## Case de la barre d'outils tenue en main (0 à 4).
var held_slot := 0
## Un menu ou le bracelet est ouvert : souris libre, pas de geste.
var menu_open := false

## Message court à montrer en haut de l'écran.
signal notice(text: String)


func _ready() -> void:
	InputActions.install()
	world.load(GamePaths.world_file())
	catalog.load(GamePaths.data_dir())
	connection.set_world(world)
	motion.setup(world, connection)
	session.setup(connection, catalog)


# L'autoload passe avant les scènes : elles voient le réseau de cette image.
func _process(delta: float) -> void:
	connection.poll(delta)
	session.poll()


func notify(text: String) -> void:
	notice.emit(text)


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
