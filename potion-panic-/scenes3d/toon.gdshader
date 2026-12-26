shader_type spatial;
render_mode unshaded, cull_back;

uniform vec3 base_color : source_color = vec3(0.8);
uniform vec3 shade_color : source_color = vec3(0.4);
uniform vec3 light_color : source_color = vec3(1.0);
uniform vec3 rim_color : source_color = vec3(1.0);
uniform float rim_power = 0.35;
uniform float emit = 0.0;
uniform float dim = 1.0;

varying vec3 world_normal;
varying vec3 world_pos;

void vertex() {
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(world_normal);
	float d = dot(n, normalize(vec3(-0.45, 0.65, 0.62)));
	// tiga nada dengan tepi halus satu piksel supaya tidak bergerigi saat bergerak
	float w = max(fwidth(d), 0.004);
	vec3 col = mix(shade_color, base_color, smoothstep(-0.05 - w, -0.05 + w, d));
	col = mix(col, light_color, smoothstep(0.80 - w, 0.80 + w, d));
	vec3 to_cam = normalize(CAMERA_POSITION_WORLD - world_pos);
	float edge = 1.0 - clamp(dot(n, to_cam), 0.0, 1.0);
	col = mix(col, rim_color, step(0.68, edge) * step(0.15, n.x + n.y) * rim_power);
	ALBEDO = mix(col * dim, base_color, emit);
}
