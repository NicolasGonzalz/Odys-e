extends Node
## L'ambiance du lieu : des boucles (vent, oiseaux, rivière, grotte…) qui se fondent l'une dans
## l'autre quand on se déplace. On écoute le lieu deux fois par seconde, pas à chaque image.

const LISTEN_SECONDS := 0.5
const FADE_SECONDS := 2.5
const COLD_FROM_M := 60.0 # altitude où le vent commence à siffler
const COLD_AT_M := 140.0

## Région -> volume (0 à 1) de chaque boucle, dehors.
const REGIONS := {
	"plaine": {"vent": 0.4, "oiseaux": 0.55, "foret": 0.35},
	"foret": {"vent": 0.35, "oiseaux": 0.5, "foret": 1.0},
	"ville": {"vent": 0.6, "oiseaux": 0.2},
	"marais": {"vent": 0.4, "marais": 0.8},
	"montagne": {"vent": 0.5, "vent_froid": 0.6},
	"coeur": {"vent": 0.2, "foret": 0.7, "marais": 0.25},
}
const UNDERGROUND := {"grotte": {"grotte": 1.0, "vent": 0.1}, "bunker": {"bunker": 1.0}}
const ECHO := {"grotte": 1.0, "bunker": 0.6, "maison": 0.15}
const INDOORS := 0.35 # dans une maison, le dehors s'entend encore, étouffé

var _loops := {} # nom -> AudioStreamPlayer
var _wanted := {} # nom -> volume visé
var _heard := {} # nom -> volume actuel
var _region := "plaine"
var _echo := 0.0
var _wanted_echo := 0.0
var _until_listen := 0.0


func _process(delta: float) -> void:
	_until_listen -= delta
	if _until_listen <= 0.0:
		_until_listen = LISTEN_SECONDS
		_listen(Game.motion.get_feet_position())
	for name: String in _heard:
		_heard[name] = move_toward(_heard[name], _wanted.get(name, 0.0), delta / FADE_SECONDS)
		_show(name, _heard[name])
	_echo = move_toward(_echo, _wanted_echo, delta)
	SoundBuses.set_echo(_echo)


func _exit_tree() -> void:
	SoundBuses.set_echo(0.0)


func _listen(feet: Vector3) -> void:
	if not Game.world.is_loaded():
		return
	var shelter := Places.shelter(feet)
	_wanted_echo = ECHO.get(shelter, 0.0)
	_wanted = UNDERGROUND[shelter].duplicate() if UNDERGROUND.has(shelter) else _outdoors(feet, shelter != "")
	for name: String in _wanted:
		_start(name)


func _outdoors(feet: Vector3, indoors: bool) -> Dictionary:
	var region := Places.region_around(feet)
	_region = region if region != "" else _region
	var mix: Dictionary = REGIONS[_region].duplicate()
	mix["riviere"] = Places.water_nearness(feet)
	var cold := clampf((feet.y - COLD_FROM_M) / (COLD_AT_M - COLD_FROM_M), 0.0, 1.0)
	mix["vent_froid"] = maxf(mix.get("vent_froid", 0.0), cold)
	mix["oiseaux"] = mix.get("oiseaux", 0.0) * (1.0 - cold)
	_add_sky(mix, cold, indoors)
	for name: String in mix:
		mix[name] *= INDOORS if indoors and name != "pluie_toit" else 1.0
	return mix


## La nuit, les grillons remplacent les oiseaux ; la pluie couvre tout, le vent se lève avec l'orage.
func _add_sky(mix: Dictionary, cold: float, indoors: bool) -> void:
	var dark := Game.sky.darkness()
	var freezing: float = Zones.shares(Game.motion.get_feet_position(), 60.0).get(SnowAir.ZONE, 0.0)
	var rain := Game.sky.rain * (1.0 - freezing)
	mix["oiseaux"] *= (1.0 - dark) * (1.0 - 0.8 * Game.sky.rain)
	mix["foret"] = mix.get("foret", 0.0) * (1.0 - 0.6 * dark)
	mix["nuit"] = dark * (1.0 - cold) * (1.0 - rain) * 0.8
	mix["pluie"] = rain * (0.6 if indoors else 1.0)
	mix["pluie_toit"] = rain if indoors else 0.0
	mix["vent"] = minf(1.0, mix.get("vent", 0.0) + 0.5 * Game.sky.storm)
	mix["vent_froid"] = maxf(mix["vent_froid"], freezing * maxf(Game.sky.rain, Game.sky.storm))


## La boucle démarre à un endroit au hasard, en silence, la première fois qu'on en a besoin.
func _start(name: String) -> void:
	if _loops.has(name) or _wanted[name] <= 0.0:
		return
	var stream := SoundBank.pick(name) as AudioStreamOggVorbis
	if stream == null:
		return
	stream.loop = true
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.bus = SoundBuses.AMBIENCE
	player.volume_db = -80.0
	add_child(player)
	player.play(randf() * stream.get_length())
	_loops[name] = player
	_heard[name] = 0.0


func _show(name: String, amount: float) -> void:
	var player: AudioStreamPlayer = _loops[name]
	player.stream_paused = amount <= 0.0
	player.volume_db = linear_to_db(maxf(amount, 0.0001))
