// Le sol : couleurs de la carte (colormap.png), éclairage doux (normales lissées du relief),
// et roche nue sur les pentes fortes.
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D colormap : source_color, filter_linear_mipmap;
uniform vec3 rock_color : source_color = vec3(0.46, 0.44, 0.41);
uniform float saturation = 1.25;
uniform float tint_variation = 0.07; // écart de teinte entre deux taches du sol
uniform float tint_patch_m = 11.0;   // taille de ces taches, fondues entre elles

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

void fragment() {
	vec3 world_normal = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 color = texture(colormap, UV).rgb;
	float grey = dot(color, vec3(0.299, 0.587, 0.114));
	color = mix(vec3(grey), color, saturation);
	color *= 1.0 + tint_variation * soft_noise(world_position.xz / tint_patch_m);
	float steep = smoothstep(0.82, 0.68, abs(world_normal.y));
	ALBEDO = mix(color, rock_color, steep);
	ROUGHNESS = 1.0;
}
