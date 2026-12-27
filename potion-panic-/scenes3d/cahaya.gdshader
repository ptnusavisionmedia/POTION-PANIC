shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// Cahaya bulat lembut (lentera, bulan, api, debu berkilau). ring > 0 menjadikannya cincin.
uniform vec4 tint : source_color = vec4(1.0);
uniform float ring = 0.0;

void fragment() {
	float d = length(UV - vec2(0.5)) * 2.0;
	float a = pow(max(0.0, 1.0 - d), 2.2);
	if (ring > 0.0) {
		a = a * 0.6 + smoothstep(0.62, 0.74, d) * (1.0 - smoothstep(0.78, 0.98, d));
	}
	ALBEDO = tint.rgb * COLOR.rgb;
	ALPHA = a * tint.a * COLOR.a * 0.55;
}
