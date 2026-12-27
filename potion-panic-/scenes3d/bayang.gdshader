shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Bayangan lembut di bawah benda.
uniform vec4 tint : source_color = vec4(0.10, 0.03, 0.18, 0.62);

void fragment() {
	float d = length(UV - vec2(0.5)) * 2.0;
	ALBEDO = tint.rgb;
	ALPHA = tint.a * smoothstep(1.0, 0.25, d);
}
