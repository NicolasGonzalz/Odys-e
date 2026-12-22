// Couleur unie à facettes : la normale de chaque triangle, pas celle lissée des sommets.
// Donne l'aspect low-poly aux formes de base de Godot (décor sans modèle Blender).
shader_type spatial;

uniform vec3 albedo : source_color = vec3(0.5);
uniform float emission = 0.0;

void fragment() {
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	ALBEDO = albedo;
	EMISSION = albedo * emission;
	ROUGHNESS = 1.0;
}
