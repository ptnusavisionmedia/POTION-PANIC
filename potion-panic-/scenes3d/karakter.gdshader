shader_type spatial;
render_mode unshaded, cull_disabled;
// Bahan stylized berwarna untuk semua model. COLOR.rgb = warna, COLOR.a = kilap, UV.x = jenis bahan, UV.y = menyala.
// Jenis: 0 cat/halus, 1 kulit, 2 kayu, 3 logam, 4 kaca, 5 batu, 6 kain, 7 rambut, 8 lantai.

uniform float dim = 1.0;
varying vec3 view_normal;
varying vec3 obj_pos;
varying vec3 lit_color;


float hash(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.11, 0.37, 0.73));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// pencahayaan toon: per piksel di PC, per titik model di HP (HEMAT)
vec3 toon(vec3 base, vec3 n, vec3 v, float gloss, float shine, int kind) {
	if (dot(n, v) < -0.2) {  // sisi belakang lembaran tipis
		n = -n;
	}
	vec3 key = normalize(vec3(-0.48, 0.62, 0.62));
	float ndl = dot(n, key);
	float lit = smoothstep(-0.22, 0.34, ndl);          // dua nada dengan tepi lembut
	float top = smoothstep(0.55, 0.95, ndl);
	// bayangan digeser ke ungu kebiruan supaya tetap berwarna
	vec3 shadow = base * mix(vec3(0.56, 0.42, 0.76), vec3(0.78, 0.46, 0.56), kind == 1 ? 1.0 : 0.0);
	vec3 col = mix(shadow, base * vec3(1.0, 0.98, 0.95), lit);
	if (kind == 1) {  // kulit: peralihan terang-gelap bertahap supaya bentuk wajah terbaca
		col = mix(base * vec3(0.66, 0.46, 0.50), base * vec3(1.0, 0.97, 0.94), smoothstep(-0.55, 0.90, ndl));
	}
	col += base * top * vec3(0.07, 0.05, 0.02);
	col *= 0.93 + 0.11 * clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
	if (kind == 1) {
		col += vec3(0.11, 0.02, 0.0) * max(0.0, 1.0 - abs(ndl - 0.05) * 3.0);
	}

	vec3 h = normalize(key + v);
	float spec = pow(max(dot(n, h), 0.0), mix(10.0, 90.0, gloss));
	col += mix(vec3(1.0), base, kind == 3 ? 0.55 : 0.0) * smoothstep(0.30, 0.62, spec) * gloss * (kind == 7 ? 0.14 : 0.40);
	col += base * shine * (0.16 + 0.30 * lit);
	if (kind == 4) {
		col += base * pow(max(dot(n, normalize(vec3(0.4, -0.7, 0.5))), 0.0), 3.0) * 0.55;
	}
	// cahaya tepi berwarna: biru kehijauan di kanan, merah jambu di kiri
	float rim = smoothstep(0.55, 0.92, 1.0 - clamp(dot(n, v), 0.0, 1.0));
	col += mix(vec3(1.0, 0.42, 0.72), vec3(0.25, 0.85, 1.0), smoothstep(-0.3, 0.3, n.x)) * rim * (kind == 1 ? 0.09 : 0.18);
	// sorotan dilandaikan: bagian paling terang tidak pernah putih menyilaukan
	float peak = max(col.r, max(col.g, col.b));
	col *= peak > 0.68 ? (0.68 + (peak - 0.68) * 0.74) / peak : 1.0;

	return clamp(col, 0.0, 1.0);
}

void vertex() {
	view_normal = MODELVIEW_NORMAL_MATRIX * NORMAL;
	obj_pos = VERTEX;
#ifdef HEMAT
	float luma = dot(COLOR.rgb, vec3(0.30, 0.59, 0.11));
	vec3 base = clamp(mix(vec3(luma), COLOR.rgb, 0.90), 0.0, 1.0);
	vec3 v = normalize(-(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	lit_color = mix(toon(base, normalize(view_normal), v, COLOR.a, 0.0, int(UV.x + 0.5)), base, clamp(UV.y, 0.0, 1.0)) * dim;
#endif
}

void fragment() {
#ifdef HEMAT
	ALBEDO = lit_color;
#else
	int kind = int(UV.x + 0.5);
	vec3 p = obj_pos;
	vec3 base = COLOR.rgb;
	float luma = dot(base, vec3(0.30, 0.59, 0.11));
	base = clamp(mix(vec3(luma), base, 0.90), 0.0, 1.0);  // sedikit diredam supaya nyaman di mata
	float gloss = COLOR.a;
	float shine = 0.0;

	// detail lukisan tangan per bahan
	if (kind == 2) {            // kayu: garis serat tegas
		float warp = noise(p * vec3(1.2, 3.5, 3.5));
		float grain = fract((p.y * 6.0 + p.z * 5.0) + warp * 2.6);
		float w = min(fwidth(p.y * 6.0 + p.z * 5.0 + warp * 2.6), 0.5);  // tepi serat dihaluskan sesuai jarak
		float tone = smoothstep(0.42 - w, 0.58 + w, abs(grain - 0.5) * 2.0);
		float line = 1.0 - smoothstep(0.02, 0.05 + w, abs(grain - 0.90));
		base *= 0.95 + 0.07 * tone - 0.14 * line * (1.0 - w);
	} else if (kind == 5) {     // batu: bidang warna besar
		base *= 0.95 + 0.08 * noise(p * 2.2);
	} else if (kind == 8) {     // lantai: serat samar supaya benda di atasnya menonjol
		float warp = noise(p * vec3(0.8, 3.0, 3.0));
		float grain = fract((p.y * 3.0 + p.z * 2.6) + warp * 1.8);
		float w = min(fwidth(p.y * 3.0 + p.z * 2.6 + warp * 1.8), 0.5);
		base *= 1.0 - 0.08 * (1.0 - smoothstep(0.02, 0.07 + w, abs(grain - 0.88))) * (1.0 - w);
	} else if (kind == 6) {     // kain: sapuan lembut
		base *= 0.95 + 0.10 * noise(p * vec3(9.0, 4.0, 9.0));
	} else if (kind == 3) {     // logam: pita pantulan
		shine = 0.5 * smoothstep(0.45, 0.85, noise(p * vec3(1.6, 4.0, 1.6) + p.y));
	}


	ALBEDO = mix(toon(base, normalize(view_normal), normalize(-VERTEX), gloss, shine, kind), base, clamp(UV.y, 0.0, 1.0)) * dim;
#endif
}
