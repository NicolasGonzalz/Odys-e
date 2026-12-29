class_name SoundBuses
## Les voies de mixage et leurs volumes, gardés entre deux parties. « Effets » passe par une
## réverbération, allumée sous terre.

const EFFECTS := "Effets"
const AMBIENCE := "Ambiance"
const INTERFACE := "Interface"
## Réglages du menu pause : [voie, texte, volume de départ (0 à 1)].
const SETTINGS := [["Master", "Volume général", 0.8], [EFFECTS, "Effets", 1.0], [AMBIENCE, "Ambiance", 0.8]]


static func install() -> void:
	for bus: String in [EFFECTS, AMBIENCE, INTERFACE]:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	_add_reverb()
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new()) # un arbre qui tombe ne sature pas
	for setting: Array in SETTINGS:
		_apply(setting[0], volume(setting[0]))


static func volume(bus: String) -> float:
	for setting: Array in SETTINGS:
		if setting[0] == bus:
			return clampf(float(PlayerSettings.get_value("volume_" + bus.to_lower(), str(setting[2]))), 0.0, 1.0)
	return 1.0


static func set_volume(bus: String, value: float) -> void:
	_apply(bus, value)
	PlayerSettings.set_values({"volume_" + bus.to_lower(): str(value)})


## `room` : 0 dehors, 1 dans une grande salle de pierre.
static func set_echo(room: float) -> void:
	var bus := AudioServer.get_bus_index(EFFECTS)
	AudioServer.set_bus_effect_enabled(bus, 0, room > 0.01)
	(AudioServer.get_bus_effect(bus, 0) as AudioEffectReverb).wet = 0.28 * room


static func _add_reverb() -> void:
	var reverb := AudioEffectReverb.new()
	reverb.room_size = 0.72
	reverb.damping = 0.55
	reverb.dry = 1.0
	reverb.wet = 0.0
	var bus := AudioServer.get_bus_index(EFFECTS)
	AudioServer.add_bus_effect(bus, reverb)
	AudioServer.set_bus_effect_enabled(bus, 0, false)


static func _apply(bus: String, value: float) -> void:
	var index := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_db(index, linear_to_db(maxf(value * value, 0.0001))) # l'oreille n'est pas linéaire
	AudioServer.set_bus_mute(index, value <= 0.0)
