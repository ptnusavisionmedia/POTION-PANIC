shader_type spatial;
// Batang indikator dan kapsul bergaya fantasi, digambar tajam di ukuran berapa pun.
// isi < 0 = kapsul (papan nama, papan angka); isi 0..1 = batang dengan cairan mengilap.
render_mode unshaded, depth_draw_always, cull_disabled, blend_mix;

uniform vec4 warna : source_color = vec4(0.21, 0.13, 0.48, 1.0);
uniform vec2 ukuran = vec2(200.0, 24.0);
uniform float isi = -1.0;
uniform float takik = 0.0;

float kotak(vec2 p, vec2 h) {
	float r = min(h.x, h.y);
	vec2 q = abs(p) - h + r;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

void fragment() {
	vec2 p = (UV - 0.5) * ukuran;
	p.y = -p.y;
	vec2 h = ukuran * 0.5;
	float aa = max(fwidth(p.x), 0.5);
	float d = kotak(p, h);
	float tepi = clamp(ukuran.y * 0.065, 1.6, 3.0);      // garis luar gelap
	float emas = clamp(ukuran.y * 0.12, 2.6, 5.5);       // bingkai emas
	float ny = p.y / h.y;

	vec3 tinta = vec3(0.020, 0.006, 0.060);
	vec3 col = tinta;

	// bingkai emas timbul: terang di atas, teduh di bawah
	float g = 1.0 - smoothstep(-tepi - aa, -tepi, d);
	vec3 logam = mix(vec3(0.34, 0.12, 0.004), vec3(1.0, 0.62, 0.07), smoothstep(-1.0, 0.35, ny));
	logam = mix(logam, vec3(1.0, 0.92, 0.50), smoothstep(0.45, 0.95, ny));
	float tengah = 1.0 - clamp(abs(d + tepi + emas * 0.45) / (emas * 0.45), 0.0, 1.0);
	logam += vec3(0.35, 0.25, 0.08) * tengah * step(0.0, ny);
	col = mix(col, logam, g);

	// bagian dalam
	float batas = -tepi - emas;
	float dalam = 1.0 - smoothstep(batas - aa, batas, d);
	col = mix(col, tinta, 1.0 - smoothstep(batas - aa + 1.4, batas + 1.4, d));
	vec2 hd = h - vec2(tepi + emas + 1.2);
	float di = kotak(p, hd);
	float y01 = clamp(p.y / hd.y * 0.5 + 0.5, 0.0, 1.0);
	vec3 isian;
	if (isi < 0.0) {
		isian = mix(warna.rgb * 0.55, warna.rgb * 1.35, y01);
		float kilap = smoothstep(0.52, 0.60, y01) * (1.0 - smoothstep(0.86, 0.96, y01));
		float samping = smoothstep(0.0, hd.y * 1.4, hd.x - abs(p.x));
		isian += vec3(0.09) * kilap * samping;
		float lewat = fract((p.x - p.y * 0.8) / (ukuran.x * 1.8) - TIME * 0.16);
		isian += vec3(0.07) * smoothstep(0.90, 0.95, lewat) * (1.0 - smoothstep(0.95, 1.0, lewat));
		isian *= 1.0 - 0.45 * smoothstep(-5.0, 0.0, di);
	} else {
		isian = mix(vec3(0.030, 0.012, 0.085), vec3(0.085, 0.045, 0.200), 1.0 - y01);
		isian *= 1.0 - 0.5 * smoothstep(0.2, 1.0, y01);
		float lebar = 2.0 * hd.x;
		float u = clamp(isi, 0.0, 1.0);
		if (u > 0.001) {
			float w = max(lebar * u, hd.y * 2.0);
			vec2 pf = p - vec2(-hd.x + w * 0.5, 0.0);
			float df = kotak(pf, vec2(w * 0.5, hd.y));
			float f = 1.0 - smoothstep(-aa, 0.0, df);
			vec3 cair = mix(warna.rgb * 0.45, warna.rgb, smoothstep(0.0, 0.55, y01));
			cair = mix(cair, mix(warna.rgb, vec3(1.0), 0.45), smoothstep(0.58, 0.72, y01) * (1.0 - smoothstep(0.82, 0.92, y01)));
			float garis = fract((p.x + p.y * 1.1) / 17.0 - TIME * 0.85);
			cair = mix(cair, mix(warna.rgb, vec3(1.0), 0.25), 0.45 * smoothstep(0.0, 0.08, garis) * (1.0 - smoothstep(0.36, 0.44, garis)));
			for (int i = 0; i < 4; i++) {  // gelembung
				float k = float(i);
				float bx = -hd.x + lebar * fract(k * 0.29 + TIME * (0.07 + k * 0.018));
				float by = hd.y * 0.45 * sin(TIME * 1.7 + k * 2.1);
				cair += vec3(0.30) * (1.0 - smoothstep(0.8, 1.9, length(p - vec2(bx, by))));
			}
			float ujung = -hd.x + w;
			cair += vec3(0.55, 0.55, 0.45) * exp(-pow((p.x - ujung + 2.0) / 3.2, 2.0));
			cair *= 1.0 - 0.30 * smoothstep(-2.5, 0.0, df);
			isian = mix(isian, cair, f);
		}
		if (takik > 0.5) {
			for (int i = 0; i < 2; i++) {
				float tx = -hd.x + lebar * (i == 0 ? 0.3 : 0.6);
				float garis = 1.0 - smoothstep(0.6, 1.4, abs(p.x - tx));
				isian = mix(isian, tinta, 0.55 * garis * step(0.35, abs(p.y / hd.y)));
			}
		}
	}
	col = mix(col, isian, dalam);

	// kancing permata di kedua ujung papan yang tinggi
	if (isi < 0.0 && ukuran.y >= 53.0) {
		vec2 pk = vec2(abs(p.x) - (h.x - tepi - emas * 0.5), p.y);
		float r = emas * 1.15;
		float dk = abs(pk.x) + abs(pk.y) - r * 1.35;
		col = mix(col, tinta, 1.0 - smoothstep(1.4, 1.4 + aa, dk));
		col = mix(col, vec3(1.0, 0.72, 0.12), 1.0 - smoothstep(-aa, 0.0, dk));
		vec3 batu = mix(vec3(0.02, 0.35, 0.42), vec3(0.25, 1.0, 0.85), clamp(pk.y / r + 0.5, 0.0, 1.0));
		col = mix(col, batu, 1.0 - smoothstep(-r * 0.62, -r * 0.62 + aa, dk));
		col += vec3(0.6) * (1.0 - smoothstep(0.6, 1.8, length(pk - vec2(-1.0, 1.6))));
	}

	float a = (1.0 - smoothstep(-aa, 0.0, d)) * warna.a;
	if (a < 0.02) {
		discard;
	}
	ALBEDO = col;
	ALPHA = a;
}
