class_name SoloWorlds
## Les mondes du joueur : un fichier SQLite par monde (user://solo/<nom>.sqlite), le même format qu'en coop.

const SUFFIX := ".sqlite"
const NAME_MAX := 28


## [{name, path, played}], le dernier joué d'abord. `played` : heure du dernier enregistrement.
static func list() -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	for file in DirAccess.get_files_at(folder()):
		if file.ends_with(SUFFIX):
			var path := folder().path_join(file)
			found.append({"name": file.trim_suffix(SUFFIX), "path": path, "played": FileAccess.get_modified_time(path)})
	found.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.played > b.played)
	return found


## Le chemin d'un monde de ce nom, ou « » si le nom ne va pas ou est déjà pris. Le serveur crée le fichier.
static func path_for_new(wanted: String) -> String:
	var name := clean(wanted)
	var path := folder().path_join(name + SUFFIX)
	return "" if name == "" or FileAccess.file_exists(path) else path


static func clean(wanted: String) -> String:
	var name := ""
	for letter in wanted.strip_edges():
		if letter not in "/\\:*?\"<>|.%" and letter.unicode_at(0) >= 32:
			name += letter
	return name.left(NAME_MAX).strip_edges()


## « Monde 1 », « Monde 2 »… : le premier libre.
static func free_name() -> String:
	var number := 1
	while path_for_new("Monde %d" % number) == "":
		number += 1
	return "Monde %d" % number


static func delete(path: String) -> void:
	for extra: String in ["", "-wal", "-shm", "-journal"]:
		if FileAccess.file_exists(path + extra):
			DirAccess.remove_absolute(path + extra)


static func folder() -> String:
	var path := OS.get_user_data_dir().path_join("solo")
	DirAccess.make_dir_recursive_absolute(path)
	return path


## « aujourd'hui 14:05 », « 3/12/2026 ».
static func when(stamp: int) -> String:
	var shift: int = Time.get_time_zone_from_system().bias * 60
	var at := Time.get_datetime_dict_from_unix_time(stamp + shift)
	var now := Time.get_datetime_dict_from_system()
	if at.year == now.year and at.month == now.month and at.day == now.day:
		return "aujourd'hui %02d:%02d" % [at.hour, at.minute]
	return "%d/%02d/%d" % [at.day, at.month, at.year]
