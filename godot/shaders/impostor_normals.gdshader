shader_type spatial;
// Photographie des normales d'un modèle (impostor_studio.gd), dans le repère de l'appareil.
render_mode unshaded, cull_disabled;

void fragment() {
	ALBEDO = NORMAL * 0.5 + 0.5;
}
