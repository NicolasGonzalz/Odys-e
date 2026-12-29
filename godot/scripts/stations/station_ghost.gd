class_name StationGhost
extends Node3D
## L'aperçu du poste tenu en main, là où le clic droit le poserait : turquoise s'il y tient, rouge sinon.
## La place vient du même calcul que celui du serveur (OdysseeMotion.preview_station).

const FITS := Color(0.35, 0.90, 0.95)
const BLOCKED := Color(1.0, 0.28, 0.20)
## Un voile léger, plus dense sur les bords : on lit le volume sans cacher ce qu'il y a derrière.
const VEIL := "shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 tint : source_color;
void fragment() {
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = tint * (0.65 + 0.35 * edge);
	ALPHA = 0.10 + 0.45 * edge;
}"

var _key := ""
var _tint := ShaderMaterial.new()


func _init() -> void:
	_tint.shader = Shader.new()
	_tint.shader.code = VEIL


## Montre l'aperçu de ce que le joueur tient ; caché si ce n'est pas un poste. Rend vrai s'il est montré.
func follow(held: String) -> bool:
	var spot := Game.motion.preview_station(held)
	visible = not spot.is_empty()
	if not visible:
		return false
	_dress(held)
	position = position.lerp(spot.position, 0.5) if position.distance_to(spot.position) < 1.5 else spot.position
	rotation.y = spot.heading
	_tint.set_shader_parameter("tint", FITS if spot.fits else BLOCKED)
	return true


func _dress(key: String) -> void:
	if key == _key:
		return
	_key = key
	for child in get_children():
		child.queue_free()
	var model := StationLooks.body(key)
	add_child(model)
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		part.material_override = _tint
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
