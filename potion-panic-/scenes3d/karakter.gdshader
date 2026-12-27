shader_type spatial;
render_mode unshaded, cull_disabled;
// Bahan stylized berwarna untuk semua model. COLOR.rgb = warna, COLOR.a = kilap, UV.x = jenis bahan, UV.y = menyala.
// Jenis: 0 cat/halus, 1 kulit, 2 kayu, 3 logam, 4 kaca, 5 batu, 6 kain, 7 rambut, 8 lantai.

uniform float dim = 1.0;
varying vec3 view_normal;
varying vec3 obj_pos;

void vertex() {
	view_normal = MODELVIEW_NORMAL_MATRIX * NORMAL;
	obj_pos = VERTEX;
}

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

void fragment() {
	int kind = int(UV.x + 0.5);
	vec3 p = obj_pos;
	vec3 base = COLOR.rgb;
	float luma = dot(base, vec3(0.30, 0.59, 0.11));
	base = clamp(mix(vec3(luma), base, 1.22), 0.0, 1.0);  // warna lebih hidup
	float gloss = COLOR.a;
	float shine = 0.0;

	// detail lukisan tangan per bahan
	if (kind == 2) {            // kayu: garis serat tegas
		float warp = noise(p * vec3(1.2, 3.5, 3.5));
		float grain = fract((p.y * 6.0 + p.z * 5.0) + warp * 2.6);
		base *= 0.92 + 0.16 * step(0.45, grain) - 0.20 * smoothstep(0.90, 0.96, grain);
	} else if (kind == 5) {     // batu: bidang warna besar
		float blob = noise(p * 3.2) * 0.7 + noise(p * 8.0) * 0.3;
		base *= 0.90 + 0.16 * smoothstep(0.25, 0.75, blob);
	} else if (kind == 8) {     // lantai: serat samar supaya benda di atasnya menonjol
		float warp = noise(p * vec3(0.8, 3.0, 3.0));
		float grain = fract((p.y * 3.0 + p.z * 2.6) + warp * 1.8);
		base *= 1.0 - 0.09 * smoothstep(0.80, 0.95, grain) + 0.05 * warp;
	} else if (kind == 6) {     // kain: sapuan lembut
		base *= 0.95 + 0.10 * noise(p * vec3(9.0, 4.0, 9.0));
	} else if (kind == 3) {     // logam: pita pantulan
		shine = smoothstep(0.55, 0.75, noise(p * vec3(2.0, 7.0, 2.0) + p.y * 2.0));
	} else if (kind == 0) {
		base *= 0.96 + 0.08 * noise(p * 5.0);
	}

	vec3 v = normalize(-VERTEX);
	vec3 n = normalize(view_normal);
	if (dot(n, v) < -0.2) {  // sisi belakang lembaran tipis
		n = -n;
	}
	vec3 key = normalize(vec3(-0.48, 0.62, 0.62));
	float ndl = dot(n, key);
	float lit = smoothstep(-0.22, 0.34, ndl);          // dua nada dengan tepi lembut
	float top = smoothstep(0.55, 0.95, ndl);
	// bayangan digeser ke ungu kebiruan supaya tetap berwarna
	vec3 shadow = base * mix(vec3(0.56, 0.42, 0.76), vec3(0.78, 0.46, 0.56), kind == 1 ? 1.0 : 0.0);
	vec3 col = mix(shadow, base * vec3(1.05, 1.01, 0.96), lit);
	col += base * top * vec3(0.14, 0.11, 0.05);
	col *= 0.93 + 0.11 * clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
	if (kind == 1) {
		col += vec3(0.11, 0.02, 0.0) * max(0.0, 1.0 - abs(ndl - 0.05) * 3.0);
	}

	vec3 h = normalize(key + v);
	float spec = pow(max(dot(n, h), 0.0), mix(10.0, 90.0, gloss));
	col += mix(vec3(1.0), base, kind == 3 ? 0.55 : 0.0) * smoothstep(0.30, 0.62, spec) * gloss * (kind == 7 ? 0.22 : 0.62);
	col += base * shine * (0.16 + 0.30 * lit);
	if (kind == 4) {
		col += base * pow(max(dot(n, normalize(vec3(0.4, -0.7, 0.5))), 0.0), 3.0) * 0.55;
	}
	// cahaya tepi berwarna: biru kehijauan di kanan, merah jambu di kiri
	float rim = smoothstep(0.55, 0.92, 1.0 - clamp(dot(n, v), 0.0, 1.0));
	col += mix(vec3(1.0, 0.42, 0.72), vec3(0.25, 0.85, 1.0), smoothstep(-0.3, 0.3, n.x)) * rim * 0.34;

	ALBEDO = mix(clamp(col, 0.0, 1.0), min(base * 1.12, vec3(1.0)), clamp(UV.y, 0.0, 1.0)) * dim;
}
