// Herbe low-poly : lames triangulaires, plus sombres au pied, qui ondulent au vent et rétrécissent
// au bord du champ (pas d'apparition brutale). La couleur vient du sol (INSTANCE_CUSTOM).
shader_type spatial;
render_mode cull_disabled, specular_disabled;

uniform float wind_strength = 0.18;
uniform float wind_speed = 1.4;
uniform float fade_start = 38.0;
uniform float fade_end = 56.0;

varying float tip;
varying vec3 tint;

void vertex() {
	tip = UV.y;
	tint = pow(INSTANCE_CUSTOM.rgb, vec3(2.2)); // couleur de la colormap (sRGB) vers linéaire
	vec3 world = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float gust = sin(world.x * 0.15 + TIME * wind_speed) + 0.5 * sin(world.z * 0.23 + TIME * wind_speed * 1.7);
	VERTEX.x += gust * wind_strength * tip * tip;
	VERTEX.z += gust * wind_strength * 0.5 * tip * tip;
	vec3 camera = (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float shrink = 1.0 - smoothstep(fade_start, fade_end, distance(world.xz, camera.xz));
	VERTEX *= shrink;
}

void fragment() {
	NORMAL = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; // éclairée comme le sol : elle s'y fond
	ALBEDO = tint * mix(0.62, 1.18, tip);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
