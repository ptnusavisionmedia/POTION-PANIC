shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_opaque;

uniform float seed = 0.0;

varying float h;

void vertex() {
	h = clamp(UV.y, 0.0, 1.0);
	h = 1.0 - h;
	float t = TIME * 7.0 + seed;
	VERTEX.x += (sin(t + VERTEX.y * 9.0) * 0.06 + sin(t * 1.7 + VERTEX.y * 17.0) * 0.03) * h;
	VERTEX.z += cos(t * 1.3 + VERTEX.y * 11.0) * 0.04 * h;
	VERTEX.y *= 1.0 + sin(t * 1.9) * 0.10 * h;
}

void fragment() {
	ALBEDO = mix(vec3(1.0, 0.86, 0.25), vec3(1.0, 0.36, 0.14), smoothstep(0.25, 0.75, h));
}
