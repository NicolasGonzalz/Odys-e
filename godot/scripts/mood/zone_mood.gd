extends Node
## La lumière et la brume de chaque zone, fondues l'une dans l'autre quand on marche. La référence de la ville
## est art/concepts/ambiances/zone-2-ville-engloutie.jpg : contre-jour chaud, brume verte, rayons de soleil.

const LISTEN_SECONDS := 0.25
const EASE := 1.2 # par seconde
const BLEND_M := 90.0

const FAR_M := 4000.0
const SUN_STEP_SECONDS := 2.0 # le soleil avance par petits pas : le bouger oblige à refaire les reflets du ciel
const FLASH := Color(0.78, 0.86, 1.0)

const CLEAR := {
	"sky_top": Color(0.25, 0.47, 0.78), "sky_horizon": Color(0.70, 0.80, 0.86), "sun": Color(1.0, 0.94, 0.84), "sun_energy": 1.35,
	"ambient": Color(0.62, 0.70, 0.78), "ambient_energy": 0.8, "ambient_sky": 0.75,
	"fog": Color(0.70, 0.80, 0.86), "fog_density": 0.0005, "fog_sky": 0.3,
	"mist": Color(0.80, 0.88, 0.90), "mist_density": 0.0, "shafts": 1.0, "saturation": 1.15, "contrast": 1.0, "glow": 0.0,
	"far": FAR_M, "shadows": 200.0,
}
const MOODS := {
	"ville": {
		"sky_top": Color(0.40, 0.60, 0.62), "sky_horizon": Color(0.80, 0.89, 0.82), "sun": Color(1.0, 0.91, 0.72), "sun_energy": 2.5,
		"ambient": Color(0.42, 0.50, 0.62), "ambient_energy": 1.25, "ambient_sky": 0.25,
		"fog": Color(0.42, 0.59, 0.60), "fog_density": 0.0050, "fog_sky": 0.75,
		"mist": Color(0.62, 0.86, 0.90), "mist_density": 0.011, "shafts": 1.3, "saturation": 1.2, "contrast": 1.06, "glow": 0.25,
		"far": 620.0, "shadows": 110.0, # au-delà, la brume cache tout : inutile de le dessiner
	},
	"centrale": { # brume violette du soir (référence : zones-1-3-5-lieux.jpeg, les villages sur pilotis)
		"sky_top": Color(0.30, 0.28, 0.46), "sky_horizon": Color(0.54, 0.45, 0.66), "sun": Color(0.92, 0.80, 1.0), "sun_energy": 0.95,
		"ambient": Color(0.50, 0.50, 0.66), "ambient_energy": 1.05, "ambient_sky": 0.2,
		"fog": Color(0.43, 0.35, 0.55), "fog_density": 0.0075, "fog_sky": 0.55,
		"mist": Color(0.74, 0.64, 0.86), "mist_density": 0.007, "shafts": 1.0, "saturation": 1.15, "contrast": 1.05, "glow": 0.6,
		"far": 520.0, "shadows": 100.0,
	},
	"portes": { # tempête de neige, brume d'altitude (référence : zone-4-site-des-portes-lieux.jpeg)
		"sky_top": Color(0.47, 0.55, 0.67), "sky_horizon": Color(0.74, 0.80, 0.87), "sun": Color(1.0, 0.97, 0.92), "sun_energy": 1.3,
		"ambient": Color(0.66, 0.71, 0.80), "ambient_energy": 0.95, "ambient_sky": 0.25,
		"fog": Color(0.68, 0.75, 0.84), "fog_density": 0.0044, "fog_sky": 0.7,
		"mist": Color(0.80, 0.87, 1.0), "mist_density": 0.006, "shafts": 0.8, "saturation": 1.1, "contrast": 1.06, "glow": 0.35,
		"far": 700.0, "shadows": 120.0,
	},
	"grand_bunker": { # sous la montagne : ni ciel, ni heure ; un air noir où les lampes font des halos
		"sky_top": Color(0.10, 0.12, 0.17), "sky_horizon": Color(0.10, 0.12, 0.17), "sun": Color(0.0, 0.0, 0.0), "sun_energy": 0.0,
		"ambient": Color(0.42, 0.46, 0.56), "ambient_energy": 0.7, "ambient_sky": 0.0,
		"fog": Color(0.12, 0.15, 0.20), "fog_density": 0.0055, "fog_sky": 1.0,
		"mist": Color(0.62, 0.72, 0.85), "mist_density": 0.010, "shafts": 0.0, "saturation": 1.15, "contrast": 1.08, "glow": 0.6,
		"far": 260.0, "shadows": 60.0,
	},
}

@onready var _environment: Environment = $"../Environment".environment
@onready var _sun: DirectionalLight3D = $"../Sun"
var _now := CLEAR.duplicate()
var _wanted := CLEAR.duplicate()
var _until_listen := 0.0
var _started := false
var _until_step := 0.0
var _under := 0.0 # 1 dans le grand bunker, où l'heure et la météo n'entrent pas


func _ready() -> void:
	_environment.volumetric_fog_length = 110.0
	_environment.volumetric_fog_detail_spread = 1.6
	_environment.volumetric_fog_anisotropy = 0.5
	_environment.volumetric_fog_ambient_inject = 0.05
	_environment.glow_bloom = 0.04
	_environment.glow_hdr_threshold = 0.95
	var sky: ProceduralSkyMaterial = _environment.sky.sky_material
	sky.sky_cover = NightStars.build()
	sky.sun_angle_max = 12.0
	add_child(RainAir.new())


func _process(delta: float) -> void:
	_until_listen -= delta
	if _until_listen <= 0.0:
		_until_listen = LISTEN_SECONDS
		_wanted = _mood_at(Game.motion.get_feet_position())
	var follow := 1.0 - exp(-EASE * delta) if _started else 1.0
	_started = true
	for key: String in _now:
		_now[key] = lerp(_now[key], _wanted[key], follow)
	_under = lerpf(_under, 1.0 if _wanted == MOODS.grand_bunker else 0.0, follow)
	_move_sun(delta)
	_show(_sheltered(DayLight.apply(_now, Game.sky)))


## Sous la montagne, la lumière de l'heure s'efface devant celle du bunker.
func _sheltered(lit: Dictionary) -> Dictionary:
	if _under < 0.01:
		return lit
	for key: String in _now:
		lit[key] = lerp(lit[key], _now[key], _under)
	return lit


## Le soleil, puis la lune.
func _move_sun(delta: float) -> void:
	_until_step -= delta
	if _until_step > 0.0:
		return
	_until_step = SUN_STEP_SECONDS
	_sun.look_at_from_position(Vector3.ZERO, -DayLight.direction(Game.sky))


func _mood_at(feet: Vector3) -> Dictionary:
	if GrandBunkerView.holds(feet):
		return MOODS.grand_bunker
	var shares := Zones.shares(feet, BLEND_M)
	if shares.is_empty():
		return CLEAR
	var mood := {}
	for key: String in CLEAR:
		var sum: Variant = CLEAR[key] * 0.0
		for id: String in shares:
			sum += MOODS.get(id, CLEAR)[key] * shares[id]
		mood[key] = sum
	return mood


func _show(lit: Dictionary) -> void:
	_paint_sky(lit)
	_light(lit)
	_environment.fog_light_color = lit.fog
	_environment.fog_density = lit.fog_density
	_environment.fog_sky_affect = lit.fog_sky
	var image := ImageSettings.preset()
	_environment.ssao_enabled = image.ssao
	_environment.volumetric_fog_enabled = image.mist and lit.mist_density > 0.0005
	_environment.volumetric_fog_density = lit.mist_density
	_environment.volumetric_fog_albedo = lit.mist
	_environment.adjustment_saturation = lit.saturation
	_environment.adjustment_contrast = lit.contrast
	_environment.glow_enabled = lit.glow > 0.01
	_environment.glow_intensity = lit.glow
	_sun.directional_shadow_max_distance = lit.shadows * image.shadows
	_sun.directional_shadow_mode = (DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if lit.shadows < 150.0
		else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS)
	var camera := get_viewport().get_camera_3d()
	if camera:
		camera.far = lit.far
	FloodView.reflect_mist(lit.fog)


## Changer le ciel recalcule ses reflets : seulement quand la couleur a vraiment bougé.
func _paint_sky(lit: Dictionary) -> void:
	var sky: ProceduralSkyMaterial = _environment.sky.sky_material
	var stars := Color(1.0, 1.0, 1.0) * NightStars.seen(Game.sky)
	if (_is_far(sky.sky_top_color, lit.sky_top) or _is_far(sky.sky_horizon_color, lit.sky_horizon)
			or _is_far(sky.sky_cover_modulate, stars)):
		sky.sky_top_color = lit.sky_top
		sky.sky_horizon_color = lit.sky_horizon
		sky.ground_horizon_color = lit.sky_horizon
		sky.sky_cover_modulate = stars


func _is_far(a: Color, b: Color) -> bool:
	return absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) > 0.008


func _light(lit: Dictionary) -> void:
	var flash := RainAir.flash
	_sun.light_color = lit.sun.lerp(FLASH, flash)
	_sun.light_energy = lit.sun_energy * DayLight.strength(Game.sky) + 1.6 * flash
	_sun.light_volumetric_fog_energy = lit.shafts
	_environment.ambient_light_color = lit.ambient.lerp(FLASH, flash * 0.8)
	_environment.ambient_light_energy = lit.ambient_energy + 0.9 * flash
	_environment.ambient_light_sky_contribution = lit.ambient_sky
