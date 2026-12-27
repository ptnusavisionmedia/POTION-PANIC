shader_type spatial;
// Partikel sihir: inti lembut, atau bintang empat sinar bila "bintang" = 1. Selalu menghadap kamera.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;

uniform float bintang = 0.0;

void vertex() {
	mat4 m = mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	m[0] *= length(MODEL_MATRIX[0].xyz);
	m[1] *= length(MODEL_MATRIX[1].xyz);
	m[2] *= length(MODEL_MATRIX[2].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * m;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float core = smoothstep(0.55, 0.0, d);
	if (bintang > 0.5) {
		float rays = max(0.0, 1.0 - (abs(p.x * p.y) * 22.0 + d * 0.9));
		core = max(smoothstep(0.32, 0.0, d), rays);
	}
	ALBEDO = COLOR.rgb + vec3(0.35) * smoothstep(0.25, 0.0, d);
	ALPHA = clamp(core * 1.25, 0.0, 1.0) * COLOR.a;
}
