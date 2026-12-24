// Grandes ruines (immeubles, maisons, métro) : les couleurs du modèle (palette), usées par des
// dégradés de salissure et des coulures. Voir Models.
shader_type spatial;

#include "res://shaders/soft_noise.gdshaderinc"

uniform sampler2D palette : source_color, filter_nearest;
uniform float wear = 0.20;
uniform vec3 grime : source_color = vec3(0.36, 0.35, 0.27);

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	vec3 color = texture(palette, UV).rgb;
	color *= 1.0 + wear * soft_patches(world_position);
	ALBEDO = mix(color, color * grime * 1.6, 0.45 * drips(world_position, up));
	ROUGHNESS = 1.0;
	SPECULAR = 0.2;
}
