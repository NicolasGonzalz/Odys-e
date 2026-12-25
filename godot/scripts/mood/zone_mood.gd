extends Node
## La lumière et la brume de chaque zone, fondues l'une dans l'autre quand on marche. La référence de la ville
## est art/concepts/ambiances/zone-2-ville-engloutie.jpg : contre-jour chaud, brume verte, rayons de soleil.

const LISTEN_SECONDS := 0.25
const EASE := 1.2 # par seconde
const BLEND_M := 90.0

const FAR_M := 4000.0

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
		"sky_top": Color(0.36, 0.44, 0.58), "sky_horizon": Color(0.66, 0.73, 0.83), "sun": Color(0.90, 0.94, 1.0), "sun_energy": 0.95,
		"ambient": Color(0.56, 0.64, 0.80), "ambient_energy": 0.85, "ambient_sky": 0.25,
		"fog": Color(0.60, 0.68, 0.80), "fog_density": 0.0052, "fog_sky": 0.7,
		"mist": Color(0.80, 0.87, 1.0), "mist_density": 0.006, "shafts": 0.8, "saturation": 1.1, "contrast": 1.06, "glow": 0.35,
		"far": 700.0, "shadows": 120.0,
	},
}

@onready var _environment: Environment = $"../Environment".environment
@onready var _sun: DirectionalLight3D = $"../Sun"
var _now := CLEAR.duplicate()
var _wanted := CLEAR.duplicate()
var _until_listen := 0.0
var _started := false


func _ready() -> void:
	_environment.volumetric_fog_length = 110.0
	_environment.volumetric_fog_detail_spread = 1.6
	_environment.volumetric_fog_anisotropy = 0.5
	_environment.volumetric_fog_ambient_inject = 0.05
	_environment.glow_bloom = 0.04
	_environment.glow_hdr_threshold = 0.95


func _process(delta: float) -> void:
	_until_listen -= delta
	if _until_listen <= 0.0:
		_until_listen = LISTEN_SECONDS
		_wanted = _mood_at(Game.motion.get_feet_position())
	var follow := 1.0 - exp(-EASE * delta) if _started else 1.0
	_started = true
	for key: String in _now:
		_now[key] = lerp(_now[key], _wanted[key], follow)
	_show()


func _mood_at(feet: Vector3) -> Dictionary:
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


func _show() -> void:
	var sky: ProceduralSkyMaterial = _environment.sky.sky_material
	if not sky.sky_top_color.is_equal_approx(_now.sky_top): # changer le ciel recalcule ses reflets
		sky.sky_top_color = _now.sky_top
		sky.sky_horizon_color = _now.sky_horizon
		sky.ground_horizon_color = _now.sky_horizon
	_sun.light_color = _now.sun
	_sun.light_energy = _now.sun_energy
	_sun.light_volumetric_fog_energy = _now.shafts
	_environment.ambient_light_color = _now.ambient
	_environment.ambient_light_energy = _now.ambient_energy
	_environment.ambient_light_sky_contribution = _now.ambient_sky
	_environment.fog_light_color = _now.fog
	_environment.fog_density = _now.fog_density
	_environment.fog_sky_affect = _now.fog_sky
	_environment.volumetric_fog_enabled = _now.mist_density > 0.0005
	_environment.volumetric_fog_density = _now.mist_density
	_environment.volumetric_fog_albedo = _now.mist
	_environment.adjustment_saturation = _now.saturation
	_environment.adjustment_contrast = _now.contrast
	_environment.glow_enabled = _now.glow > 0.01
	_environment.glow_intensity = _now.glow
	_sun.directional_shadow_max_distance = _now.shadows
	_sun.directional_shadow_mode = (DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if _now.shadows < 150.0
		else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS)
	var camera := get_viewport().get_camera_3d()
	if camera:
		camera.far = _now.far
	FloodView.reflect_mist(_now.fog)
