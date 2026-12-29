class_name GamePaths
## Où trouver les fichiers du jeu hors de Godot : la carte et le dossier data/.
##
## Depuis l'éditeur (ou `godot --path godot`), ceux du dépôt ; dans un jeu exporté, ceux posés à
## côté de l'exécutable (world/ et data/, voir T088).


static func world_file() -> String:
	return _find("tools/worldgen/output/odyssee.world", "world/odyssee.world")


static func colormap_file() -> String:
	return _find("tools/worldgen/output/colormap.png", "world/colormap.png")


static func decor_file() -> String:
	return _find("tools/worldgen/output/decor.bin", "world/decor.bin")


static func data_dir() -> String:
	return _find("data", "data")


## Le serveur du solo : celui compilé dans build/ depuis l'éditeur, à côté du jeu une fois exporté.
static func server_binary() -> String:
	var name := "odyssee_server.exe" if OS.get_name() == "Windows" else "odyssee_server"
	if OS.has_feature("editor"):
		for build: String in ["build/server", "build/server/Debug", "build/server/Release"]:
			var path := _find(build.path_join(name), name)
			if FileAccess.file_exists(path):
				return path
	return _find("build/server".path_join(name), name)


static func _find(in_repository: String, beside_game: String) -> String:
	if OS.has_feature("editor"):
		return ProjectSettings.globalize_path("res://").path_join("..").path_join(in_repository).simplify_path()
	return OS.get_executable_path().get_base_dir().path_join(beside_game)
