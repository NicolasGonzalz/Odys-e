// L'eau : longue houle douce, plus claire en surface, transparente
// sur les bords peu profonds.
shader_type spatial;
render_mode cull_disabled, depth_draw_always;

uniform vec3 shallow : source_color = vec3(0.30, 0.55, 0.58);
uniform vec3 deep : source_color = vec3(0.10, 0.28, 0.36);
uniform float wave_height = 0.12;
uniform float wave_speed = 0.6;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float along_x = world.x * 0.09 + TIME * wave_speed;
	float along_z = world.z * 0.07 + TIME * wave_speed * 0.8;
	VERTEX.y += wave_height * sin(along_x) * cos(along_z);
	NORMAL = normalize(vec3(-wave_height * 0.09 * cos(along_x) * cos(along_z), 1.0,
		wave_height * 0.07 * sin(along_x) * sin(along_z)));
}

void fragment() {
	float scene_depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, scene_depth, 1.0);
	float thickness = clamp((VERTEX.z - behind.z / behind.w) / 3.0, 0.0, 1.0);
	ALBEDO = mix(shallow, deep, thickness);
	ALPHA = mix(0.55, 0.92, thickness);
	ROUGHNESS = 0.15;
	SPECULAR = 0.6;
}
