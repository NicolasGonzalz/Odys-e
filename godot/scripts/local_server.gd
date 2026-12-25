class_name LocalServer
extends RefCounted
## Le serveur du solo (docs/MODES.md) : le même odyssee_server, lancé en local par le jeu. Son
## entrée standard reste reliée au jeu : quand le jeu se ferme, même en plantant, le serveur
## sauvegarde et s'arrête (--stop-on-stdin-close). Sa sortie est lue en continu (drain), sinon
## il finirait par bloquer en écrivant son journal.

const PORT := 27016

var _process := {}


## `trial` : « x,y » pour une partie d'essai à cet endroit, armé et sans sauvegarde.
func start(trial := "") -> bool:
	var binary := GamePaths.server_binary()
	if not FileAccess.file_exists(binary):
		push_warning("Serveur du solo introuvable : %s" % binary)
		return false
	var save_dir := OS.get_user_data_dir().path_join("solo")
	DirAccess.make_dir_recursive_absolute(save_dir)
	var args := PackedStringArray([
		"--world", GamePaths.world_file(), "--data", GamePaths.data_dir(),
		"--save", save_dir.path_join("monde.sqlite"), "--stop-on-stdin-close", str(PORT)])
	if trial != "":
		args.append_array(PackedStringArray(["--trial", trial]))
	_process = OS.execute_with_pipe(binary, args, false)
	return not _process.is_empty()


func address() -> String:
	return "127.0.0.1:%d" % PORT


func is_running() -> bool:
	return not _process.is_empty() and OS.is_process_running(_process.pid)


## Lit ce que le serveur a écrit (à appeler à chaque image).
func drain() -> void:
	if _process.is_empty():
		return
	for pipe: String in ["stdio", "stderr"]:
		var stream: FileAccess = _process[pipe]
		var text := stream.get_buffer(65536).get_string_from_utf8() # sans attendre : ce qui est là
		if not text.is_empty() and OS.is_stdout_verbose():
			print(text.strip_edges())


## Ferme son entrée standard : il sauvegarde et s'arrête de lui-même.
func stop() -> void:
	if _process.is_empty():
		return
	_process.stdio.close()
	_process.stderr.close()
	_process = {}
