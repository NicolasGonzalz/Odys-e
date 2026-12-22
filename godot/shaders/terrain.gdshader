// Le sol : couleurs de la carte (colormap.png), éclairage par facette (low-poly), et roche nue
// sur les pentes fortes.
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D colormap : source_color, filter_nearest;
uniform vec3 rock_color : source_color = vec3(0.46, 0.44, 0.41);
uniform float saturation = 1.25;

void fragment() {
	NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	vec3 world_normal = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vec3 color = texture(colormap, UV).rgb;
	float grey = dot(color, vec3(0.299, 0.587, 0.114));
	color = mix(vec3(grey), color, saturation);
	float steep = smoothstep(0.82, 0.68, abs(world_normal.y));
	ALBEDO = mix(color, rock_color, steep);
	ROUGHNESS = 1.0;
}
