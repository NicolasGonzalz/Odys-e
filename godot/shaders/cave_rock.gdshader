// Roche, béton et sol des grottes : facettes (normale de chaque triangle), teinte en dégradés doux
// et coulures sur les murs, pas de reflet. Plus on s'enfonce (x local < 0, voir CaveView), moins la
// lumière du ciel arrive : l'ambiance s'éteint, seules les lampes et les champignons éclairent.
// Les deux faces sont dessinées. `moss` > 0 : mousse par plaques sur ce qui regarde le ciel.
shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/soft_noise.gdshaderinc"

uniform bool faceted = true; // faux : éclairage doux, le maillage doit avoir ses normales
uniform vec3 albedo : source_color = vec3(0.36, 0.33, 0.30);
uniform vec3 moss_color : source_color = vec3(0.30, 0.42, 0.18);
uniform float moss = 0.0;
uniform float moss_patch_m = 2.6; // taille des plaques de mousse
uniform float variation = 0.16;
uniform float stains = 0.35; // coulures sombres
uniform float dark_from = 1.0;  // x local où l'ombre commence
uniform float dark_to = -9.0;   // x local où elle est complète
uniform float darkest = 0.12;   // part de la lumière du ciel qui reste au fond

varying vec3 world_position;
varying float depth;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	depth = smoothstep(dark_from, dark_to, VERTEX.x);
}

void fragment() {
	if (faceted) {
		NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	}
	vec3 world_normal = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 color = albedo * (1.0 + variation * 2.0 * soft_patches(world_position));
	color *= 1.0 - stains * drips(world_position, world_normal.y);
	float patch = soft_noise(world_position / moss_patch_m * 1.6 + 17.0);
	float mossy = moss * smoothstep(0.55, 0.8, world_normal.y) * smoothstep(0.35, 0.55, patch);
	ALBEDO = mix(color, moss_color, mossy);
	AO = mix(1.0, darkest, depth);
	AO_LIGHT_AFFECT = 0.0;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
