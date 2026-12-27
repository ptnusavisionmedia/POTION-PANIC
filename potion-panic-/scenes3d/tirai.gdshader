shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Tirai layar penuh: menggelapkan latar menu dan pinggir layar.
uniform float dim = 0.0;

void fragment() {
	float d = length((SCREEN_UV - vec2(0.5)) * vec2(1.15, 1.0)) * 1.42;
	ALBEDO = mix(vec3(0.13, 0.04, 0.27), vec3(0.05, 0.02, 0.14), clamp(d, 0.0, 1.0));
	ALPHA = clamp(dim + smoothstep(0.55, 1.15, d) * 0.55, 0.0, 0.92);
}
