class_name ImageSettings
## Les réglages de l'image : qualité, netteté, champ de vision, fenêtre, images par seconde. Retenus entre deux
## parties ; la lumière de chaque zone (ZoneMood) y lit la portée des ombres et la brume.

const QUALITIES := ["Bas", "Moyen", "Haut", "Ultra"]
const PRESETS := {
	"Bas": {"msaa": Viewport.MSAA_DISABLED, "fxaa": true, "ssao": false, "mist": false, "shadows": 0.45, "shadow_map": 2048, "fog_grid": 32},
	"Moyen": {"msaa": Viewport.MSAA_2X, "fxaa": false, "ssao": false, "mist": true, "shadows": 0.7, "shadow_map": 3072, "fog_grid": 48},
	"Haut": {"msaa": Viewport.MSAA_4X, "fxaa": false, "ssao": true, "mist": true, "shadows": 1.0, "shadow_map": 4096, "fog_grid": 64},
	"Ultra": {"msaa": Viewport.MSAA_4X, "fxaa": false, "ssao": true, "mist": true, "shadows": 1.5, "shadow_map": 8192, "fog_grid": 96},
}
const FRAME_LIMITS := [["Illimité", 0], ["30", 30], ["60", 60], ["90", 90], ["120", 120], ["144", 144]]
const DEFAULTS := {"qualite": "Haut", "nettete": "1.0", "champ": "80", "plein_ecran": "non", "synchro": "oui", "limite": "0"}


static func value(key: String) -> String:
	var kept := PlayerSettings.get_value("image_" + key)
	return kept if kept != "" else DEFAULTS[key]


static func choose(key: String, chosen: String) -> void:
	PlayerSettings.set_values({"image_" + key: chosen})
	apply(Game.get_window())


static func preset() -> Dictionary:
	return PRESETS.get(value("qualite"), PRESETS["Haut"])


static func field_of_view() -> float:
	return clampf(float(value("champ")), 60.0, 100.0)


static func apply(window: Window) -> void:
	var chosen := preset()
	window.msaa_3d = chosen.msaa
	window.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if chosen.fxaa else Viewport.SCREEN_SPACE_AA_DISABLED
	window.scaling_3d_scale = clampf(float(value("nettete")), 0.5, 1.0)
	RenderingServer.directional_shadow_atlas_set_size(chosen.shadow_map, true)
	RenderingServer.environment_set_volumetric_fog_volume_size(chosen.fog_grid, chosen.fog_grid)
	Engine.max_fps = int(value("limite"))
	if LaunchOptions.all().has("screenshot") or DisplayServer.get_name() == "headless":
		return # une capture garde sa fenêtre
	var full := value("plein_ecran") == "oui"
	if full != (window.mode == Window.MODE_FULLSCREEN):
		window.mode = Window.MODE_FULLSCREEN if full else Window.MODE_WINDOWED
	if not OS.get_cmdline_args().has("--disable-vsync"):
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if value("synchro") == "oui" else DisplayServer.VSYNC_DISABLED)
