shader_type spatial;
// Un modèle vu de loin : une image plate qui se tourne vers le joueur, prise parmi VIEWS photos faites autour du
// modèle (impostor_studio.gd). La photo des normales garde la lumière et la brume du jeu.
render_mode skip_vertex_transform, cull_disabled, specular_disabled;

uniform sampler2D colors : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D normals : source_color, filter_linear_mipmap, repeat_disable;
uniform float views = 8.0;

varying flat vec3 side;
varying flat vec3 front;

void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz;
	vec3 away = CAMERA_POSITION_WORLD - origin;
	front = normalize(vec3(away.x, 0.0, away.z) + vec3(0.0, 0.0, 0.0001));
	side = cross(vec3(0.0, 1.0, 0.0), front);

	vec3 seen = transpose(mat3(MODEL_MATRIX)) * front;
	float view = mod(round(atan(seen.x, seen.z) / TAU * views), views);
	UV.x = (UV.x + view) / views;

	vec3 at = origin + side * VERTEX.x * length(MODEL_MATRIX[0].xyz) + vec3(0.0, VERTEX.y * length(MODEL_MATRIX[1].xyz), 0.0);
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	NORMAL = mat3(VIEW_MATRIX) * front;
}

void fragment() {
	vec4 photo = texture(colors, UV);
	if (photo.a < 0.45) {
		discard;
	}
	vec3 bump = texture(normals, UV).rgb * 2.0 - 1.0;
	ALBEDO = photo.rgb;
	ROUGHNESS = 1.0;
	NORMAL = normalize(mat3(VIEW_MATRIX) * (side * bump.x + vec3(0.0, bump.y, 0.0) + front * bump.z));
}
