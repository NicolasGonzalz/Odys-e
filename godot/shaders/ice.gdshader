// La glace du lac : un bleu profond, de longues fissures claires et des congères aux bords fondus.
shader_type spatial;

#include "res://shaders/soft_noise.gdshaderinc"

uniform vec3 deep : source_color = vec3(0.36, 0.55, 0.68);
uniform vec3 pale : source_color = vec3(0.62, 0.77, 0.86);
uniform vec3 snow : source_color = vec3(0.90, 0.93, 0.97);
uniform float slab_m = 9.0;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec2 slab_point(vec2 cell) {
	return cell + 0.15 + 0.70 * vec2(corner_noise(vec3(cell, 3.0)), corner_noise(vec3(cell, 41.0)));
}

// Distance (en plaques) à la fissure la plus proche.
float crack_distance(vec2 at) {
	vec2 home = floor(at);
	vec2 mine = vec2(0.0);
	float best = 9.0;
	for (int i = 0; i < 9; i++) {
		vec2 point = slab_point(home + vec2(float(i % 3), float(i / 3)) - 1.0);
		float away = distance(at, point);
		if (away < best) {
			best = away;
			mine = point;
		}
	}
	float edge = 9.0;
	for (int i = 0; i < 9; i++) {
		vec2 point = slab_point(home + vec2(float(i % 3), float(i / 3)) - 1.0);
		if (distance(point, mine) > 0.001) {
			edge = min(edge, dot(0.5 * (mine + point) - at, normalize(point - mine)));
		}
	}
	return edge;
}

void fragment() {
	vec3 p = world_position;
	float away = length(VERTEX);
	vec2 bent = p.xz + 1.4 * vec2(soft_noise(p / 2.5), soft_noise(p / 2.5 + 23.0));
	vec3 color = mix(deep, pale, soft_noise(p / 14.0) * 0.7 + soft_noise(p / 3.0 + 5.0) * 0.3);

	float soft = 0.004 + away * 0.0005;
	float wide = 1.0 - smoothstep(0.008, 0.012 + soft, crack_distance(bent / slab_m));
	float thin = 1.0 - smoothstep(0.004, 0.012 + soft * 3.0, crack_distance(bent / (slab_m * 0.32) + 7.0));
	float seen = 1.0 - smoothstep(60.0, 140.0, away);
	color = mix(color, snow, clamp(wide * 0.75 + thin * 0.28 * seen, 0.0, 1.0));

	float drift = smoothstep(0.50, 0.68, soft_noise(p / 11.0 + 60.0) * 0.65 + soft_noise(p / 3.5 + 90.0) * 0.35);
	ALBEDO = mix(color, snow, drift);
	ROUGHNESS = mix(0.32, 0.95, drift);
	SPECULAR = 0.45;
}
