shader_type spatial;
render_mode unshaded, cull_back;
// Sama dengan toon.gdshader, tetapi warnanya dibawa tiap titik supaya satu model = satu permukaan.

uniform bool view_space = false; // untuk UI: cahaya menurut arah layar, bukan arah dunia

varying vec3 world_normal;
varying vec3 view_normal;
varying vec3 world_pos;
uniform sampler2D palette : filter_nearest; // baris: dasar, bayangan, sorot

varying vec4 base;
varying vec4 shade;
varying vec3 light_col;

void vertex() {
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	view_normal = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	int index = int(COLOR.r * 255.0 + 0.5);
	base = texelFetch(palette, ivec2(index, 0), 0);
	shade = texelFetch(palette, ivec2(index, 1), 0);
	light_col = texelFetch(palette, ivec2(index, 2), 0).rgb;
}

void fragment() {
	vec3 n = normalize(view_space ? view_normal : world_normal);
	float d = dot(n, normalize(vec3(-0.45, 0.65, 0.62)));
	float w = max(fwidth(d), 0.004);
	vec3 col = mix(shade.rgb, base.rgb, smoothstep(-0.05 - w, -0.05 + w, d));
	col = mix(col, light_col, smoothstep(0.80 - w, 0.80 + w, d));
	vec3 to_cam = normalize(CAMERA_POSITION_WORLD - world_pos);
	float edge = view_space ? 0.0 : 1.0 - clamp(dot(n, to_cam), 0.0, 1.0);
	col = mix(col, mix(light_col, vec3(1.0), 0.35), step(0.68, edge) * step(0.15, n.x + n.y) * 0.35);
	ALBEDO = mix(col, base.rgb, base.a);
}
