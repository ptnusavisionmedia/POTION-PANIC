shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Lapisan gelap tutorial dengan lubang terang bersudut bulat dan garis hijau berdenyut.
uniform vec2 ukuran = vec2(100.0);   // piksel kanvas
uniform vec4 lubang[4];              // x, y, lebar, tinggi
uniform int jumlah = 0;
uniform float gelap = 0.6;

void fragment() {
	vec2 p = UV * ukuran;
	float d = 9999.0;
	for (int i = 0; i < jumlah; i++) {
		vec2 half_size = lubang[i].zw * 0.5;
		float r = min(28.0, min(half_size.x, half_size.y));
		vec2 q = abs(p - lubang[i].xy - half_size) - half_size + r;
		d = min(d, length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - r);
	}
	float beat = 0.5 + 0.5 * sin(TIME * 5.0);
	float shade = gelap * smoothstep(0.0, 6.0, d);
	float line = 1.0 - smoothstep(3.0, 4.5, abs(d - 4.0));
	float edge = 1.0 - smoothstep(5.5, 7.0, abs(d - 4.0));       // tepi gelap supaya jelas di latar terang
	float glow = d > 4.0 ? exp(-(d - 4.0) / 16.0) * (0.25 + 0.45 * beat) : 0.0;
	vec3 green = mix(vec3(0.24, 0.90, 0.36), vec3(0.62, 1.0, 0.62), beat);
	vec3 col = mix(vec3(0.04, 0.02, 0.09), vec3(0.30, 0.95, 0.42), glow);
	col = mix(col, vec3(0.05, 0.16, 0.10), edge);
	ALBEDO = mix(col, green, line);
	ALPHA = max(max(shade, glow), max(edge * 0.8, line));
}
