extends ColorRect
## Ce que l'air fait à la vue (docs/GAMEPLAY.md § 8) : givre quand on gèle, voile vert quand on s'empoisonne, et le masque
## à gaz devant les yeux. Sous le HUD : les jauges restent lisibles. Essais : `--air frost`, `poison` ou `mask`.

const SHADER := preload("res://shaders/air_overlay.gdshader")
const COLD_FROM := 0.55 # chaleur en dessous de laquelle le givre vient
const MASK_SECONDS := 0.45
const BREATH_SECONDS := 3.4 # comme AirSounds

var _shown := {"frost": 0.0, "poison": 0.0, "mask": 0.0}
var _breath := 0.0
var _rehearsal: String = LaunchOptions.all().get("air", "")


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	material = ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("crystals", _crystals())


func _process(delta: float) -> void:
	var vitals := Game.connection.get_vitals()
	var masked: bool = vitals.masked or _rehearsal == "mask"
	var frost := clampf((COLD_FROM - vitals.warmth) / COLD_FROM, 0.0, 1.0) if _rehearsal != "frost" else 0.8
	var poison: float = vitals.toxin if _rehearsal != "poison" else 0.8
	_shown.frost = move_toward(_shown.frost, frost, delta * 0.5)
	_shown.poison = move_toward(_shown.poison, poison, delta * 0.5)
	_shown.mask = move_toward(_shown.mask, 1.0 if masked else 0.0, delta / MASK_SECONDS)
	visible = _shown.frost + _shown.poison + _shown.mask > 0.001
	if not visible:
		return
	_breath = fmod(_breath + delta / BREATH_SECONDS, 1.0)
	for key: String in _shown:
		material.set_shader_parameter(key, _shown[key])
	material.set_shader_parameter("fogged", smoothstep(0.35, 0.6, _breath) * (1.0 - smoothstep(0.65, 1.0, _breath)))
	material.set_shader_parameter("light", 1.0 - 0.75 * Game.sky.darkness())
	material.set_shader_parameter("ratio", size.x / maxf(size.y, 1.0))


func _crystals() -> Texture2D:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR
	noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	noise.frequency = 0.035
	noise.fractal_octaves = 2
	var texture := NoiseTexture2D.new()
	texture.width = 512
	texture.height = 512
	texture.seamless = true
	texture.generate_mipmaps = true
	texture.noise = noise
	return texture
