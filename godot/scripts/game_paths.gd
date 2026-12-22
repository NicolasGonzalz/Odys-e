class_name GamePaths
## Où trouver les fichiers du jeu hors de Godot : la carte et le dossier data/.
##
## Depuis l'éditeur (ou `godot --path godot`), ceux du dépôt ; dans un jeu exporté, ceux posés à
## côté de l'exécutable (world/ et data/, voir T088).


static func world_file() -> String:
	return _find("tools/worldgen/output/odyssee.world", "world/odyssee.world")


static func colormap_file() -> String:
	return _find("tools/worldgen/output/colormap.png", "world/colormap.png")


static func data_dir() -> String:
	return _find("data", "data")


static func _find(in_repository: String, beside_game: String) -> String:
	if OS.has_feature("editor"):
		return ProjectSettings.globalize_path("res://").path_join("..").path_join(in_repository).simplify_path()
	return OS.get_executable_path().get_base_dir().path_join(beside_game)
