extends Node
## Le jeu côté Godot (autoload « Game ») : la carte, les données, le lien avec le serveur et le
## déplacement du joueur local, partagés par toutes les scènes. La logique vit dans l'extension
## C++ (shared/) ; ici, on l'assemble et on enchaîne menu et partie.

## Message court à montrer en haut de l'écran.
signal notice(text: String, icon: String)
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
## L'heure et le temps qu'il fait.
var sky := WorldSky.new()
## Carte de couleurs du relief (tools/worldgen) : le sol et l'onglet Carte.
var colormap: Texture2D

## Case de la barre d'outils tenue en main (0 à 4).
var held_slot := 0
## Le poste que le joueur regarde (voir OdysseeConnection.get_fixed_entities), ou vide. Tenu à jour par
## StationHands.
var aimed_station := {}
## Les mains du joueur fabriquent quelque chose (CraftHands).
var crafting := false
## Le wagon du grand bunker emmène le joueur : il ne bouge plus (RideView).
var traveling := false
## Un menu ou le bracelet est ouvert : souris libre, pas de geste.
var menu_open := false
## La page que le menu principal ouvre en arrivant (« solo » après « Charger une autre partie »).
var menu_page := ""

var _local_server: LocalServer
var _solo_name := ""
var _solo_tries := 0


func _ready() -> void:
	get_window().size_changed.connect(_fit_interface)
	_fit_interface()
	InputActions.install()
	SoundBuses.install()
	ImageSettings.apply(get_window())
	process_mode = PROCESS_MODE_ALWAYS # en pause, la connexion continue de vivre
	world.load(GamePaths.world_file())
	catalog.load(GamePaths.data_dir())
	colormap = _load_colormap()
	connection.set_world(world)
	motion.setup(world, connection, catalog)
	session.setup(connection, catalog)
	magazines.watch(session, connection, catalog)
	sky.watch(session)


# L'autoload passe avant les scènes : elles voient le réseau de cette image.
func _process(delta: float) -> void:
	connection.poll(delta)
	session.poll()
	if not get_tree().paused:
		sky.advance(delta)
	if _local_server:
		_local_server.drain()
		_retry_solo()


func _exit_tree() -> void:
	leave_game(false)


## `icon` : icône d'objet à côté du texte (art/exports/icones).
func notify(text: String, icon := "") -> void:
	notice.emit(text, icon)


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


## Partie seule : le serveur local, puis la connexion à lui. `world_path`, `trial` : voir LocalServer.start.
func play_solo(player_name: String, world_path: String, trial := "") -> bool:
	return _play_here(LocalServer.new(), player_name, world_path, trial)


## Son monde, ouvert à ses amis.
func host_game(player_name: String, world_path: String) -> bool:
	var server := LocalServer.new()
	server.hosting = true
	return _play_here(server, player_name, world_path, "")


func _play_here(server: LocalServer, player_name: String, world_path: String, trial: String) -> bool:
	if not server.start(world_path, trial):
		return false
	_local_server = server
	_local_server.saved.connect(func() -> void: notify("Partie sauvegardée"))
	_solo_name = player_name
	_solo_tries = SOLO_TRIES
	return join_game(server.address(), player_name, server.code)


## Le monde est sur ce PC : on peut le sauvegarder, en charger un autre.
func owns_world() -> bool:
	return _local_server != null


func is_hosting() -> bool:
	return _local_server != null and _local_server.hosting


func host_code() -> String:
	return _local_server.code if _local_server else ""


## Les adresses de ce PC sur son réseau (box, VPN), à donner à ses amis.
func host_addresses() -> PackedStringArray:
	var found := PackedStringArray()
	for address in IP.get_local_addresses():
		if address.begins_with("192.168.") or address.begins_with("10.") or address.begins_with("100."):
			found.append("%s:%d" % [address, LocalServer.HOST_PORT])
	return found


func save_now() -> void:
	if _local_server:
		_local_server.order("save")


## Seul, le monde s'arrête vraiment, serveur compris ; à plusieurs, rien ne s'arrête.
func set_paused(paused: bool) -> void:
	if not owns_world() or is_hosting():
		return
	_local_server.order("pause" if paused else "resume")
	get_tree().paused = paused


## Au premier lancement, préparer la partie peut figer le jeu plus longtemps que le serveur local n'attend.
func _retry_solo() -> void:
	if connection.get_state() == OdysseeConnection.CONNECTED:
		_solo_tries = 0 # une vraie coupure, plus tard, reste une coupure
	elif connection.get_state() == OdysseeConnection.FAILED and _solo_tries > 0 and _local_server.is_running():
		_solo_tries -= 1
		connection.connect_to_server(_local_server.address(), _solo_name, _local_server.code)


func join_game(address: String, player_name: String, invite: String) -> bool:
	if not connection.connect_to_server(address, player_name, invite):
		return false
	magazines.forget()
	sky.forget()
	get_tree().change_scene_to_file.call_deferred(GAME_SCENE)
	return true


## Quitte la partie (le serveur est prévenu ; celui du solo sauvegarde et s'arrête), puis le menu, sur sa page `page`.
func leave_game(to_menu := true, page := "") -> void:
	menu_page = page
	connection.disconnect_from_server()
	if _local_server:
		_local_server.stop()
		_local_server = null
	menu_open = false
	traveling = false
	if to_menu and is_inside_tree():
		get_tree().paused = false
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
