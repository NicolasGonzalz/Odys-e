class_name LaunchOptions
## Options de la ligne de commande, après `--` : `godot --path godot -- --connect 1.2.3.4 --walk`.
## « --clé valeur » donne {clé: valeur} ; « --clé » seule donne {clé: ""}.

## Options qui lancent directement la partie, sans le menu principal.
const GAME_OPTIONS := ["connect", "solo", "offline", "spawn", "at", "walk", "screenshot", "bracelet", "boss", "faune"]

static var _parsed := {}
static var _done := false


static func all() -> Dictionary:
	if not _done:
		_parsed = parse(OS.get_cmdline_user_args())
		_done = true
	return _parsed


static func parse(args: PackedStringArray) -> Dictionary:
	var options := {}
	for i in args.size():
		if args[i].begins_with("--"):
			var has_value := i + 1 < args.size() and not args[i + 1].begins_with("--")
			options[args[i].trim_prefix("--")] = args[i + 1] if has_value else ""
	return options


static func skips_menu() -> bool:
	for option: String in GAME_OPTIONS:
		if all().has(option):
			return true
	return false
