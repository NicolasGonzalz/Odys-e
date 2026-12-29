class_name DayLight
## Ce que l'heure et la météo font à la lumière d'une zone (voir ZoneMood) : aube et crépuscule dorés, nuit bleue sous la
## lune, ciel couvert, brouillard. Prend l'ambiance de la zone en plein jour, rend celle de maintenant.

const NIGHT_SKY := Color(0.016, 0.028, 0.070)
const NIGHT_HORIZON := Color(0.050, 0.080, 0.150)
const MOON := Color(0.62, 0.74, 1.0)
const MOON_ENERGY := 0.34
const NIGHT_AMBIENT := Color(0.20, 0.29, 0.50)
const NIGHT_AMBIENT_ENERGY := 0.66
const NIGHT_FOG := Color(0.040, 0.066, 0.120)
const LOW_SUN := Color(1.0, 0.60, 0.32)
const GOLDEN_HORIZON := Color(0.98, 0.62, 0.40)
const OVERCAST := Color(0.52, 0.56, 0.60)
const HIGHEST_DEG := 56.0
const LOWEST_DEG := 7.0 # plus bas, les ombres couvrent tout


static func apply(mood: Dictionary, sky: WorldSky) -> Dictionary:
	var lit := mood.duplicate()
	_gild(lit, sky.glow() * (1.0 - sky.clouds * 0.8))
	_cover(lit, sky)
	_darken(lit, sky.darkness())
	return lit


## La direction d'où vient la lumière : le soleil d'est en ouest, puis la lune à sa place.
static func direction(sky: WorldSky) -> Vector3:
	var night := sky.is_night()
	var length := 9.0 if night else WorldSky.DUSK - WorldSky.DAWN
	var since := fposmod(sky.hour - (WorldSky.DUSK if night else WorldSky.DAWN), 24.0)
	var turn := clampf(since / length, 0.0, 1.0) * PI
	var height := deg_to_rad(lerpf(LOWEST_DEG, HIGHEST_DEG, sin(turn)))
	return Vector3(cos(turn) * cos(height), sin(height), cos(height) * lerpf(0.35, 0.85, sin(turn))).normalized()


## La lumière s'éteint le temps que la lune prenne la place du soleil.
static func strength(sky: WorldSky) -> float:
	var swap := minf(absf(sky.hour - WorldSky.DAWN), absf(sky.hour - WorldSky.DUSK))
	return smoothstep(0.0, 0.35, swap)


static func _gild(lit: Dictionary, amount: float) -> void:
	lit.sun = lit.sun.lerp(LOW_SUN, amount * 0.8)
	lit.sky_horizon = lit.sky_horizon.lerp(GOLDEN_HORIZON, amount * 0.55)
	lit.fog = lit.fog.lerp(GOLDEN_HORIZON, amount * 0.25)
	lit.sun_energy *= 1.0 - 0.25 * amount


static func _cover(lit: Dictionary, sky: WorldSky) -> void:
	var grey := OVERCAST * lerpf(1.0, 0.62, sky.storm)
	lit.sky_top = lit.sky_top.lerp(grey * 0.8, sky.clouds * 0.85)
	lit.sky_horizon = lit.sky_horizon.lerp(grey * 1.15, sky.clouds * 0.75)
	lit.fog = lit.fog.lerp(lit.sky_horizon, sky.clouds * 0.9) # les lointains se perdent dans le ciel
	lit.ambient = lit.ambient.lerp(grey * 1.1, sky.clouds * 0.4)
	lit.sun_energy *= lerpf(1.0, 0.22, sky.clouds)
	lit.shafts *= 1.0 - 0.7 * sky.clouds
	lit.ambient_energy *= lerpf(1.0, 0.72, sky.storm)
	lit.saturation *= 1.0 - 0.12 * sky.clouds
	lit.fog_density += 0.0022 * sky.rain + 0.013 * sky.fog
	lit.fog_sky = lerpf(lit.fog_sky, 0.95, maxf(sky.fog, sky.clouds * 0.4))


static func _darken(lit: Dictionary, dark: float) -> void:
	lit.sky_top = lit.sky_top.lerp(NIGHT_SKY, dark)
	lit.sky_horizon = lit.sky_horizon.lerp(NIGHT_HORIZON, dark)
	lit.sun = lit.sun.lerp(MOON, dark)
	lit.sun_energy = lerpf(lit.sun_energy, MOON_ENERGY * clampf(lit.sun_energy, 0.4, 1.2), dark)
	lit.ambient = lit.ambient.lerp(NIGHT_AMBIENT, dark)
	lit.ambient_energy = lerpf(lit.ambient_energy, NIGHT_AMBIENT_ENERGY, dark)
	lit.ambient_sky = lerpf(lit.ambient_sky, 0.1, dark)
	lit.fog = lit.fog.lerp(NIGHT_FOG, dark * 0.92)
	lit.mist = lit.mist.lerp(lit.mist * 0.45, dark)
	lit.saturation = lerpf(lit.saturation, 0.95, dark)
	lit.glow = maxf(lit.glow, 0.45 * dark)
