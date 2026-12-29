// Bruit doux partagé : des taches aux bords fondus, jamais de carrés.

float corner_noise(vec3 cell) {
	cell = fract(cell * vec3(0.1031, 0.1030, 0.0973));
	cell += dot(cell, cell.yxz + 33.33);
	return fract((cell.x + cell.y) * cell.z);
}

/// Une valeur de 0 à 1 qui varie en douceur (période : 1 unité).
float soft_noise(vec3 p) {
	vec3 cell = floor(p);
	vec3 t = p - cell;
	t = t * t * (3.0 - 2.0 * t);
	vec2 o = vec2(0.0, 1.0);
	float low = mix(mix(corner_noise(cell), corner_noise(cell + o.yxx), t.x),
		mix(corner_noise(cell + o.xyx), corner_noise(cell + o.yyx), t.x), t.y);
	float high = mix(mix(corner_noise(cell + o.xxy), corner_noise(cell + o.yxy), t.x),
		mix(corner_noise(cell + o.xyy), corner_noise(cell + o.yyy), t.x), t.y);
	return mix(low, high, t.z);
}

/// De -1 à 1 : grands dégradés, taches moyennes et grain.
float soft_patches(vec3 p) {
	return (soft_noise(p * 0.35) * 0.55 + soft_noise(p * 1.1 + 7.0) * 0.30 + soft_noise(p * 4.3 + 19.0) * 0.15) * 2.0 - 1.0;
}

/// De 0 à 1 : coulures verticales, sur les murs seulement (`up` : normale.y dans le monde).
float drips(vec3 p, float up) {
	float streak = soft_noise(vec3(p.x * 2.6, p.y * 0.22, p.z * 2.6)) * 0.7 + soft_noise(vec3(p.x * 7.0, p.y * 0.35, p.z * 7.0)) * 0.3;
	return smoothstep(0.55, 0.85, streak) * (1.0 - smoothstep(0.3, 0.7, abs(up)));
}
