class_name WorldSky
extends RefCounted
## L'heure du monde et la météo, d'après les annonces du serveur (server/src/sky/Sky.hpp) ; entre deux annonces, l'heure
## avance seule. La pluie, les nuages… glissent d'un temps à l'autre. Essais : `--hour 22`, `--weather storm`.

signal slept(day: int) # la nuit vient de passer

const DAWN := 6.0
const DUSK := 21.0
const TURN_SECONDS := 25.0 # le temps change en douceur
const NAMES := ["Ciel clair", "Nuageux", "Pluie", "Orage", "Brouillard"]
const OPTIONS := ["clear", "cloudy", "rain", "storm", "fog"]
## [nuages, pluie, orage, brouillard] de chaque météo.
const AMOUNTS := [[0.0, 0.0, 0.0, 0.0], [0.65, 0.0, 0.0, 0.0], [0.85, 0.6, 0.0, 0.15], [1.0, 1.0, 1.0, 0.2], [0.5, 0.0, 0.0, 1.0]]

var hour := 9.0
var day := 1
var weather := OdysseeSession.WEATHER_CLEAR
var clouds := 0.0
var rain := 0.0
var storm := 0.0
var fog := 0.0

var _session: OdysseeSession
var _known := false
var _pinned := false # heure fixée par la ligne de commande


func watch(session: OdysseeSession) -> void:
	_session = session
	session.sky_changed.connect(_on_sky)
	var options := LaunchOptions.all()
	if options.has("hour"):
		hour = float(options.hour)
		_pinned = true
	if options.has("weather"):
		weather = OPTIONS.find(options.weather)
		_settle(1.0)
		_pinned = true


func advance(delta: float) -> void:
	if not _pinned and _known:
		hour = fposmod(hour + delta * OdysseeSession.get_hours_per_second(), 24.0)
	_settle(delta / TURN_SECONDS)


## Nouvelle partie : la météo ne glisse pas depuis l'ancienne.
func forget() -> void:
	_known = false


func is_night() -> bool:
	return hour < DAWN or hour >= DUSK


## 0 en plein jour, 1 en pleine nuit ; l'aube et le crépuscule durent une heure et demie.
func darkness() -> float:
	return maxf(1.0 - smoothstep(DAWN - 0.9, DAWN + 0.6, hour), smoothstep(DUSK - 0.6, DUSK + 0.9, hour))


## 1 quand le soleil touche l'horizon.
func glow() -> float:
	return clampf(1.0 - minf(absf(hour - DAWN - 0.4), absf(hour - DUSK + 0.4)) / 1.6, 0.0, 1.0)


func weather_name(freezing := false) -> String:
	if freezing and weather == OdysseeSession.WEATHER_RAIN:
		return "Neige"
	if freezing and weather == OdysseeSession.WEATHER_STORM:
		return "Blizzard"
	return NAMES[weather]


## « 14 h 20 »
func clock_text() -> String:
	var minutes := int(hour * 60.0)
	return "%d h %02d" % [minutes / 60, (minutes % 60) / 10 * 10]


func _on_sky(leap: bool) -> void:
	if _pinned:
		return
	var sky := _session.get_sky()
	hour = sky.hour
	day = sky.day
	weather = sky.weather
	if not _known:
		_settle(1.0)
	_known = true
	if leap:
		slept.emit(day)


func _settle(share: float) -> void:
	var wanted: Array = AMOUNTS[weather]
	clouds = move_toward(clouds, wanted[0], share)
	rain = move_toward(rain, wanted[1], share)
	storm = move_toward(storm, wanted[2], share)
	fog = move_toward(fog, wanted[3], share)
