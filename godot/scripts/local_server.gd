class_name LocalServer
extends RefCounted
## Le serveur lancé par le jeu (docs/MODES.md) : le même odyssee_server, pour jouer seul ou héberger ses amis. Son
## entrée standard reste reliée au jeu : il y reçoit ses ordres (pause, resume, save), et quand le jeu se ferme, même
## en plantant, il sauvegarde et s'arrête (--stop-on-stdin-close). Sa sortie est lue en continu (drain), sinon
## il finirait par bloquer en écrivant son journal.

signal saved

const SOLO_PORT := 27016
const HOST_PORT := 27015
const SAVED_LINE := "monde sauvegardé"
const STOP_SECONDS := 4.0
const CODE_LETTERS := "ABCDEFGHJKLMNPQRSTUVWXYZ23456789" # sans I, O, 0, 1 : ils se confondent

static var _last_pid := 0

var hosting := false
## Exigé des joueurs, même seul : personne d'autre n'entre dans le monde.
var code := _new_code()
var _process := {}


## `world` : le fichier du monde. `trial` : « x,y » (ou « x,y,heure ») pour une partie d'essai à cet endroit, armé et sans sauvegarde.
func start(world: String, trial := "") -> bool:
	var binary := GamePaths.server_binary()
	if not FileAccess.file_exists(binary):
		push_warning("Serveur du solo introuvable : %s" % binary)
		return false
	_wait_for_last()
	var args := PackedStringArray([
		"--world", GamePaths.world_file(), "--data", GamePaths.data_dir(), "--save", world,
		"--invite", code, "--stop-on-stdin-close", str(_port())])
	if trial != "":
		args.append_array(PackedStringArray(["--trial", trial.get_slice(";", 0)]))
		if trial.contains(";"): # « x,y;étape,étape » : où en est la trame
			args.append_array(PackedStringArray(["--quest", trial.get_slice(";", 1)]))
	_process = OS.execute_with_pipe(binary, args, false)
	_last_pid = _process.get("pid", 0)
	return not _process.is_empty()


func address() -> String:
	return "127.0.0.1:%d" % _port()


func is_running() -> bool:
	return not _process.is_empty() and OS.is_process_running(_process.pid)


## « pause », « resume » ou « save » (server/src/HostOrders.hpp).
func order(text: String) -> void:
	if is_running():
		_process.stdio.store_line(text)
		_process.stdio.flush()


## Lit ce que le serveur a écrit (à appeler à chaque image).
func drain() -> void:
	if _process.is_empty():
		return
	for pipe: String in ["stdio", "stderr"]:
		var stream: FileAccess = _process[pipe]
		var text := stream.get_buffer(65536).get_string_from_utf8() # sans attendre : ce qui est là
		if SAVED_LINE in text:
			saved.emit()
		if not text.is_empty() and OS.is_stdout_verbose():
			print(text.strip_edges())


## Ferme son entrée standard : il sauvegarde et s'arrête de lui-même.
func stop() -> void:
	if _process.is_empty():
		return
	_process.stdio.close()
	_process.stderr.close()
	_process = {}


func _port() -> int:
	return HOST_PORT if hosting else SOLO_PORT


## Le serveur de la partie qu'on vient de quitter finit d'écrire : on lui laisse rendre le port et le fichier.
func _wait_for_last() -> void:
	var until := Time.get_ticks_msec() + int(STOP_SECONDS * 1000.0)
	while _last_pid > 0 and OS.is_process_running(_last_pid) and Time.get_ticks_msec() < until:
		OS.delay_msec(40)


static func _new_code() -> String:
	var letters := ""
	for i in 6:
		letters += CODE_LETTERS[randi() % CODE_LETTERS.length()]
	return letters
