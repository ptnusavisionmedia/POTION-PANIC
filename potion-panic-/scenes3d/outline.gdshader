shader_type spatial;
render_mode unshaded, cull_front;

uniform vec3 ink : source_color = vec3(0.141, 0.086, 0.169);
uniform float width = 0.018;
uniform bool per_vertex = false; // COLOR.a = 0 untuk bagian tanpa garis

void vertex() {
	VERTEX += NORMAL * width * (per_vertex ? COLOR.a : 1.0);
}

void fragment() {
	ALBEDO = ink;
}
