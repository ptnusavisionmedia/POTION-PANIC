shader_type spatial;
render_mode unshaded;

uniform vec3 base_color : source_color = vec3(0.35, 0.82, 0.78);
uniform vec3 shade_color : source_color = vec3(0.18, 0.56, 0.58);
uniform vec3 light_color : source_color = vec3(0.71, 0.96, 0.90);

varying vec2 p;

void vertex() {
	p = VERTEX.xz;
	float r = length(p);
	VERTEX.y += (sin(r * 14.0 - TIME * 5.0) * 0.018 + sin(p.x * 9.0 + TIME * 3.0) * 0.012) * step(abs(NORMAL.y - 1.0), 0.5);
}

void fragment() {
	float a = atan(p.y, p.x);
	float swirl = sin(a * 2.0 + length(p) * 11.0 - TIME * 2.6);
	vec3 col = mix(base_color, light_color, step(0.82, swirl));
	ALBEDO = mix(col, shade_color, step(0.56, length(p)));
}
