// Couleur unie, à facettes par défaut : la normale de chaque triangle, pas celle des sommets.
// Donne l'aspect low-poly aux formes de base de Godot (décor sans modèle Blender).
// `speckle` > 0 : petites taches claires et sombres de `speckle_size` mètres (gravier du ballast).
shader_type spatial;

#include "res://shaders/soft_noise.gdshaderinc"

uniform bool faceted = true; // faux : éclairage doux, le maillage doit avoir ses normales
uniform vec3 albedo : source_color = vec3(0.5);
uniform float emission = 0.0;
uniform float speckle = 0.0;
uniform float speckle_size = 0.3;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (faceted) {
		NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	}
	vec3 color = albedo;
	if (speckle > 0.0) {
		color *= 1.0 + speckle * (soft_noise(world_position / speckle_size) * 2.0 - 1.0 + soft_patches(world_position));
	}
	ALBEDO = color;
	EMISSION = albedo * emission;
	ROUGHNESS = 1.0;
}
