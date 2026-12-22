// Le sol : couleurs de la carte (colormap.png), éclairage par facette (low-poly), et roche nue
// sur les pentes fortes.
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D colormap : source_color, filter_linear_mipmap;
uniform vec3 rock_color : source_color = vec3(0.46, 0.44, 0.41);
uniform float saturation = 1.25;
uniform float facet_variation = 0.07; // écart de teinte d'une facette de 8 m à l'autre

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float facet_noise(vec2 cell) {
	return fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453) * 2.0 - 1.0;
}

void fragment() {
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	vec3 world_normal = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 color = texture(colormap, UV).rgb;
	float grey = dot(color, vec3(0.299, 0.587, 0.114));
	color = mix(vec3(grey), color, saturation);
	vec2 cell = floor(world_position.xz / 8.0);
	float diagonal = step(fract(world_position.x / 8.0), fract(world_position.z / 8.0));
	color *= 1.0 + facet_variation * facet_noise(cell + diagonal * 0.5);
	float steep = smoothstep(0.82, 0.68, abs(world_normal.y));
	ALBEDO = mix(color, rock_color, steep);
	ROUGHNESS = 1.0;
}
