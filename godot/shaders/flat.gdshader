// Couleur unie à facettes : la normale de chaque triangle, pas celle lissée des sommets.
// Donne l'aspect low-poly aux formes de base de Godot (décor sans modèle Blender).
// `speckle` > 0 : petites taches claires et sombres de `speckle_size` mètres (gravier du ballast).
shader_type spatial;

uniform vec3 albedo : source_color = vec3(0.5);
uniform float emission = 0.0;
uniform float speckle = 0.0;
uniform float speckle_size = 0.3;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float cell_noise(vec3 cell) {
	return fract(sin(dot(cell, vec3(12.9898, 78.233, 37.719))) * 43758.5453) * 2.0 - 1.0;
}

void fragment() {
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	vec3 color = albedo;
	if (speckle > 0.0) {
		color *= 1.0 + speckle * cell_noise(floor(world_position / speckle_size));
	}
	ALBEDO = color;
	EMISSION = albedo * emission;
	ROUGHNESS = 1.0;
}
