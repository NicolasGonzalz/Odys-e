shader_type canvas_item;
// Ce que l'air fait à la vue : le givre aux bords, le voile du gaz, et le masque sur le visage.

uniform float frost : hint_range(0.0, 1.0) = 0.0;
uniform float poison : hint_range(0.0, 1.0) = 0.0;
uniform float mask : hint_range(0.0, 1.0) = 0.0; // 0 : retiré, 1 : en place
uniform float fogged : hint_range(0.0, 1.0) = 0.0; // buée d'une expiration
uniform float light : hint_range(0.0, 1.0) = 1.0; // le caoutchouc s'assombrit la nuit
uniform float ratio = 1.78;
uniform sampler2D crystals : filter_linear_mipmap, repeat_enable;

vec4 over(vec4 under, vec4 top) {
	float a = top.a + under.a * (1.0 - top.a);
	return vec4(mix(under.rgb * under.a, top.rgb, top.a) / max(a, 0.0001), a);
}

// Distance signée au bord des deux verres ronds, fondus au milieu (négative : dedans).
float lenses(vec2 p) {
	float left = length((p - vec2(-0.47, 0.0)) * vec2(0.86, 1.0)) - 0.74;
	float right = length((p - vec2(0.47, 0.0)) * vec2(0.86, 1.0)) - 0.74;
	float k = 0.16;
	float h = clamp(0.5 + 0.5 * (right - left) / k, 0.0, 1.0);
	return mix(right, left, h) - k * h * (1.0 - h);
}

vec4 ice(vec2 uv, vec2 p) {
	float edge = length(p * vec2(0.72, 1.18)) * 1.05;
	float needles = texture(crystals, uv * vec2(ratio, 1.0) * 1.6).r * 0.65 + texture(crystals, uv * vec2(ratio, 1.0) * 5.0).r * 0.35;
	float reach = mix(1.25, 0.52, frost);
	float grown = smoothstep(reach, reach + 0.42, edge + (needles - 0.5) * 0.55);
	return vec4(mix(vec3(0.72, 0.85, 0.96), vec3(1.0), needles) * mix(0.35, 1.0, light), grown * 0.68 * smoothstep(0.0, 0.15, frost));
}

vec4 veil(vec2 p) {
	float edge = length(p * vec2(0.70, 1.0));
	float pulse = 0.86 + 0.14 * sin(TIME * 2.3);
	return vec4(vec3(0.44, 0.62, 0.12), smoothstep(0.35, 1.25, edge) * 0.75 * poison * pulse + 0.10 * poison);
}

vec4 rubber(vec2 uv, vec2 p) {
	float away = lenses(p / vec2(mix(1.7, 1.0, mask))); // il descend sur les yeux
	float rim = smoothstep(0.0, 0.012, away);
	float ring = smoothstep(0.0, 0.012, away) * (1.0 - smoothstep(0.050, 0.062, away));
	vec3 body = mix(vec3(0.075, 0.085, 0.060), vec3(0.030, 0.034, 0.026), smoothstep(0.05, 0.5, away));
	vec3 metal = mix(vec3(0.10, 0.10, 0.095), vec3(0.34, 0.33, 0.29), smoothstep(0.4, -0.8, p.y) * smoothstep(0.05, 0.02, away));
	vec4 shown = vec4(mix(body, metal, ring) * mix(0.35, 1.0, light), rim);
	float breath = smoothstep(-0.55, 0.0, away) * smoothstep(-0.25, 0.65, p.y);
	vec4 mist = vec4(vec3(0.80, 0.86, 0.86) * mix(0.25, 1.0, light), (0.05 + 0.24 * fogged) * breath);
	float glint = smoothstep(0.022, 0.0, abs(length((p - vec2(-0.62, 0.02)) * vec2(0.86, 1.0)) - 0.47)) * smoothstep(-0.05, -0.38, p.y) * smoothstep(0.0, -0.3, p.x + 0.45);
	return over(over(mist, vec4(1.0, 1.0, 1.0, glint * 0.13 * light)), shown) * vec4(1.0, 1.0, 1.0, smoothstep(0.0, 0.35, mask));
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0; // -1 à 1
	p.x *= ratio / 1.78;
	vec4 shown = vec4(0.0);
	if (poison > 0.001) {
		shown = over(shown, veil(p));
	}
	if (frost > 0.001) {
		shown = over(shown, ice(UV, p));
	}
	if (mask > 0.001) {
		shown = over(shown, rubber(UV, p));
	}
	COLOR = shown;
}
