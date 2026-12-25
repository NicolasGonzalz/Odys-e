extends Node
## Le jeu côté Godot (autoload « Game ») : la carte, les données, le lien avec le serveur et le
## déplacement du joueur local, partagés par toutes les scènes. La logique vit dans l'extension
## C++ (shared/) ; ici, on l'assemble et on enchaîne menu et partie.

## Message court à montrer en haut de l'écran.
signal notice(text: String)
## Un choc quelque part (arbre qui tombe) : les caméras proches tremblent. `strength` : 1 = fort.
signal shake(at: Vector3, strength: float)

const MENU_SCENE := "res://scenes/menu.tscn"
const GAME_SCENE := "res://scenes/main.tscn"
## On fabrique à un poste à moins de cette distance (StationField::kReach).
const STATION_REACH_M := 3.0
const SOLO_TRIES := 3 # connexions retentées au serveur du solo
## Couleurs du relief, réduites si besoin pour tenir en mémoire. La carte fait 4 × 3 km : à 4096 px,
## elle garde son mètre par pixel (~50 Mo avec les mipmaps), et les bords des chemins restent nets.
const COLORMAP_WIDTH := 4096

var world := OdysseeWorld.new()
var catalog := OdysseeCatalog.new()
var connection := OdysseeConnection.new()
var motion := OdysseeMotion.new()
var session := OdysseeSession.new()
## Les chargeurs des armes du joueur.
var magazines := Magazines.new()
## Carte de couleurs du relief (tools/worldgen) : le sol et l'onglet Carte.
var colormap: Texture2D

## Case de la barre d'outils tenue en main (0 à 4).
var held_slot := 0
## Le poste que le joueur regarde (voir OdysseeConnection.get_fixed_entities), ou vide. Tenu à jour par
## StationHands.
var aimed_station := {}
## Les mains du joueur fabriquent quelque chose (CraftHands).
var crafting := false
## Un menu ou le bracelet est ouvert : souris libre, pas de geste.
var menu_open := false

var _local_server: LocalServer
var _solo_name := ""
var _solo_tries := 0


func _ready() -> void:
	get_window().size_changed.connect(_fit_interface)
	_fit_interface()
	InputActions.install()
	SoundBuses.install()
	world.load(GamePaths.world_file())
	catalog.load(GamePaths.data_dir())
	colormap = _load_colormap()
	connection.set_world(world)
	motion.setup(world, connection, catalog)
	session.setup(connection, catalog)
	magazines.watch(session, connection, catalog)


# L'autoload passe avant les scènes : elles voient le réseau de cette image.
func _process(delta: float) -> void:
	connection.poll(delta)
	session.poll()
	if _local_server:
		_local_server.drain()
		_retry_solo()


func _exit_tree() -> void:
	leave_game(false)


func notify(text: String) -> void:
	notice.emit(text)


## La clé de l'objet tenu en main, ou « ».
func held_key() -> String:
	var inventory := session.get_inventory()
	if held_slot >= inventory.size():
		return ""
	var slot: Dictionary = inventory[held_slot]
	return slot.get("key", "") if slot.get("count", 0) > 0 else ""


## Les sortes de postes (clés d'objet) à portée du joueur, comme StationField::isNear.
func nearby_stations() -> Array[String]:
	var found: Array[String] = []
	var feet := motion.get_feet_position()
	for entity: Dictionary in connection.get_fixed_entities():
		var away: Vector3 = entity.position - feet
		if entity.has("station") and Vector2(away.x, away.z).length() <= STATION_REACH_M and absf(away.y) <= 2.0:
			found.append(entity.station)
	return found


## Partie seule : le serveur local, puis la connexion à lui. `trial` : voir LocalServer.start.
func play_solo(player_name: String, trial := "") -> bool:
	_local_server = LocalServer.new()
	if not _local_server.start(trial):
		_local_server = null
		return false
	_solo_name = player_name
	_solo_tries = SOLO_TRIES
	return join_game(_local_server.address(), player_name, "")


## Au premier lancement, préparer la partie peut figer le jeu plus longtemps que le serveur local n'attend.
func _retry_solo() -> void:
	if connection.get_state() == OdysseeConnection.CONNECTED:
		_solo_tries = 0 # une vraie coupure, plus tard, reste une coupure
	elif connection.get_state() == OdysseeConnection.FAILED and _solo_tries > 0 and _local_server.is_running():
		_solo_tries -= 1
		connection.connect_to_server(_local_server.address(), _solo_name, "")


func join_game(address: String, player_name: String, invite: String) -> bool:
	if not connection.connect_to_server(address, player_name, invite):
		return false
	magazines.forget()
	get_tree().change_scene_to_file.call_deferred(GAME_SCENE)
	return true


## Quitte la partie (le serveur est prévenu ; celui du solo s'arrête), puis le menu.
func leave_game(to_menu := true) -> void:
	connection.disconnect_from_server()
	if _local_server:
		_local_server.stop()
		_local_server = null
	menu_open = false
	if to_menu and is_inside_tree():
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		get_tree().change_scene_to_file.call_deferred(MENU_SCENE)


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


func _load_colormap() -> Texture2D:
	var image := Image.load_from_file(GamePaths.colormap_file())
	if image == null:
		return null
	if image.get_width() > COLORMAP_WIDTH:
		image.resize(COLORMAP_WIDTH, COLORMAP_WIDTH * image.get_height() / image.get_width())
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## L'interface est dessinée pour 720 pixels de haut au moins : dans une fenêtre plus petite, elle rétrécit.
func _fit_interface() -> void:
	get_window().content_scale_factor = clampf(get_window().size.y / 720.0, 0.5, 1.0)
