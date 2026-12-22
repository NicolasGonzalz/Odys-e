class_name PlayerSettings
## Les réglages du joueur, gardés entre deux parties (user://settings.cfg) : son nom, et le
## dernier serveur rejoint.

const FILE := "user://settings.cfg"

static var _config: ConfigFile


static func get_value(key: String, fallback := "") -> String:
	return _load().get_value("player", key, fallback)


static func set_values(values: Dictionary) -> void:
	var config := _load()
	for key: String in values:
		config.set_value("player", key, values[key])
	config.save(FILE)


static func _load() -> ConfigFile:
	if _config == null:
		_config = ConfigFile.new()
		_config.load(FILE) # absent au premier lancement : réglages vides
	return _config
