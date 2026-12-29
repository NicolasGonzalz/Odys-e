// L'eau des rues inondées : presque immobile, sombre et verte, elle reflète les façades et le ciel.
// Le reflet est cherché dans l'image déjà dessinée ; ce qui n'y est pas prend la couleur de la brume.
shader_type spatial;
render_mode unshaded, depth_draw_always, cull_disabled, shadows_disabled;

#include "soft_noise.gdshaderinc"

uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 deep : source_color = vec3(0.045, 0.125, 0.125);
uniform vec3 mist : source_color = vec3(0.62, 0.76, 0.66);
uniform vec3 weed_light : source_color = vec3(0.36, 0.52, 0.17);
uniform vec3 weed_dark : source_color = vec3(0.13, 0.27, 0.11);
uniform float shade = 0.75; // lentilles : la nappe n'est pas éclairée, elle vit surtout à l'ombre
uniform float pads = 0.0; // 1 : des nénuphars flottent
uniform vec3 pad_color : source_color = vec3(0.13, 0.26, 0.15);
uniform vec3 bloom_color : source_color = vec3(0.62, 0.36, 0.86);
uniform float murk = 2.6; // plus c'est grand, moins on voit le fond
uniform float ripple = 0.030;
const int STEPS = 22;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 view_at(vec2 uv, mat4 inverse_projection) {
	vec4 at = inverse_projection * vec4(uv * 2.0 - 1.0, textureLod(depth_texture, uv, 0.0).r, 1.0);
	return at.xyz / at.w;
}

float swell(vec2 p) {
	return soft_noise(vec3(p * 0.55, TIME * 0.16)) + 0.45 * soft_noise(vec3(p * 1.9 + 11.0, TIME * 0.30));
}

vec3 reflection(vec3 from, vec3 ray, mat4 projection, mat4 inverse_projection) {
	float stride = 0.35;
	vec3 at = from;
	for (int i = 0; i < STEPS; i++) {
		at += ray * stride;
		stride *= 1.27;
		vec4 clip = projection * vec4(at, 1.0);
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		if (clip.w <= 0.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
			break;
		}
		float behind = view_at(uv, inverse_projection).z - at.z;
		if (behind > 0.0 && behind < stride * 1.6) {
			vec2 edge = smoothstep(vec2(0.0), vec2(0.12), uv) * smoothstep(vec2(0.0), vec2(0.12), 1.0 - uv);
			return mix(mist, textureLod(screen_texture, uv, 1.0).rgb, edge.x * edge.y);
		}
	}
	return mist;
}

// Un nénuphar par case de 1,5 m, là où il y en a : (part de feuille, part de fleur).
vec2 lily(vec2 p) {
	vec2 cell = floor(p / 1.5);
	vec3 luck = fract(sin(vec3(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)), dot(cell, vec2(419.2, 371.9)))) * 43758.5);
	if (soft_noise(vec3(cell * 0.21, 7.0)) < 0.48 + luck.z * 0.12) {
		return vec2(0.0);
	}
	vec2 away = p / 1.5 - cell - 0.35 - 0.3 * luck.xy;
	float angle = atan(away.y, away.x);
	float notch = smoothstep(0.10, 0.22, abs(mod(angle + luck.x * 6.28, 6.28) - 3.14)); // l'entaille de la feuille
	float reach = 0.18 + 0.14 * luck.z;
	float flower = luck.y > 0.80 ? smoothstep(0.085, 0.075, length(away) * (1.0 + 0.35 * cos(angle * 7.0))) : 0.0;
	return vec2(smoothstep(reach, reach - 0.015, length(away)) * notch, flower);
}

void fragment() {
	float e = 0.12;
	float here = swell(world.xz);
	vec3 normal = normalize(vec3((here - swell(world.xz + vec2(e, 0.0))) * ripple / e, 1.0, (here - swell(world.xz + vec2(0.0, e))) * ripple / e));
	vec3 facing = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);

	float thickness = max(0.0, VERTEX.z - view_at(SCREEN_UV, INV_PROJECTION_MATRIX).z);
	vec2 bent = SCREEN_UV + normal.xz * 0.35 * clamp(thickness, 0.0, 1.0);
	vec3 below = textureLod(screen_texture, bent, 0.0).rgb * vec3(0.62, 0.78, 0.72);
	vec3 water = mix(below, deep, 1.0 - exp(-thickness * murk));

	float grazing = 1.0 - clamp(dot(facing, VIEW), 0.0, 1.0);
	float shine = 0.08 + 0.52 * pow(grazing, 3.0);
	vec3 color = mix(water, reflection(VERTEX, reflect(-VIEW, facing), PROJECTION_MATRIX, INV_PROJECTION_MATRIX), shine);

	// Lentilles d'eau : des nappes au bord flou, en petites feuilles.
	float patches = soft_noise(vec3(world.xz * 0.16, 3.0)) * 0.7 + soft_noise(vec3(world.xz * 0.6, 9.0)) * 0.3;
	float leaves = soft_noise(vec3(world.xz * 17.0, 1.0));
	float sharp = clamp(length(VERTEX) * 0.012, 0.02, 0.2); // net de près, fondu au loin
	float weed = smoothstep(-sharp, sharp, patches - 0.74 + (leaves - 0.5) * 0.45);
	color = mix(color, mix(weed_dark, weed_light, soft_noise(vec3(world.xz * 23.0, 5.0)) * 0.8) * shade, weed * 0.92);

	if (pads > 0.0) {
		vec2 leaf = lily(world.xz) * pads;
		color = mix(color, pad_color, leaf.x);
		color = mix(color, bloom_color, leaf.y);
	}
	ALBEDO = color;
	ALPHA = smoothstep(0.0, 0.05, thickness);
}
