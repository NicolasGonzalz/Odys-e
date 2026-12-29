// Le sol : couleurs de la carte (colormap.png), éclairage doux (normales lissées du relief),
// et roche nue sur les pentes fortes.
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D colormap : source_color, filter_linear_mipmap;
uniform vec3 rock_color : source_color = vec3(0.46, 0.44, 0.41);
uniform float saturation = 1.25;
uniform float tint_variation = 0.07; // écart de teinte entre deux taches du sol
uniform float tint_patch_m = 11.0;   // taille de ces taches, fondues entre elles

// Le bitume (colormap.py, ASPHALT) : des plaques fendues, de l'herbe dans les fissures.
uniform vec3 asphalt : source_color = vec3(0.345, 0.341, 0.329);
uniform vec3 crack_color : source_color = vec3(0.17, 0.19, 0.12);
uniform float crack_cell_m = 2.6;
const float CRACKS_SEEN_M = 55.0;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float cell_noise(vec2 cell) {
	return fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453) * 2.0 - 1.0;
}

float soft_noise(vec2 at) {
	vec2 cell = floor(at);
	vec2 blend = smoothstep(0.0, 1.0, fract(at));
	float near = mix(cell_noise(cell), cell_noise(cell + vec2(1.0, 0.0)), blend.x);
	float far = mix(cell_noise(cell + vec2(0.0, 1.0)), cell_noise(cell + vec2(1.0, 1.0)), blend.x);
	return mix(near, far, blend.y);
}

vec2 slab_point(vec2 cell) {
	return cell + 0.5 + 0.42 * vec2(cell_noise(cell), cell_noise(cell + 37.0));
}

// Voronoï : (distance à la fissure la plus proche, hasard propre à la plaque).
vec2 slabs(vec2 at) {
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
	return vec2(edge, cell_noise(floor(mine) + 5.0));
}

vec3 crack_open(vec3 color, vec2 at, float away) {
	float paved = 1.0 - smoothstep(0.012, 0.035, distance(color, asphalt));
	float seen = paved * (1.0 - smoothstep(CRACKS_SEEN_M * 0.5, CRACKS_SEEN_M, away));
	if (seen <= 0.0) {
		return color;
	}
	vec2 bent = at / crack_cell_m + 0.07 * vec2(soft_noise(at * 1.7), soft_noise(at * 1.7 + 19.0)) + 0.025 * vec2(soft_noise(at * 6.0), soft_noise(at * 6.0 + 41.0));
	vec2 slab = slabs(bent);
	float width = 0.003 + 0.011 * max(0.0, soft_noise(at / 9.0) + 0.3);
	float soft = 0.006 + away * 0.0007;
	color *= 1.0 + 0.07 * slab.y * seen;
	return mix(color, crack_color, seen * 0.65 * (1.0 - smoothstep(width, width + soft, slab.x)));
}

void fragment() {
	vec3 world_normal = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 color = texture(colormap, UV).rgb;
	color = crack_open(color, world_position.xz, length(VERTEX));
	float grey = dot(color, vec3(0.299, 0.587, 0.114));
	color = mix(vec3(grey), color, saturation);
	color *= 1.0 + tint_variation * soft_noise(world_position.xz / tint_patch_m);
	float steep = smoothstep(0.82, 0.68, abs(world_normal.y));
	ALBEDO = mix(color, rock_color, steep);
	ROUGHNESS = 1.0;
}
