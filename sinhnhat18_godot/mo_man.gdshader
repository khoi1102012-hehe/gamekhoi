// Lam mo man hinh (choang vang, bi bop co): hinh nhoe + bong doi lech + toi di.
// Giong ve_choang / ve_mo_bop ben Python.
shader_type canvas_item;
uniform sampler2D st : hint_screen_texture, filter_linear;
uniform float buoc = 4.0;      // khoang cach mau (pixel) - cang lon cang nhoe
uniform float a = 0.0;         // do dac lop nhoe
uniform vec2 lech = vec2(0.0); // bong doi (pixel)
uniform float bong = 0.0;
uniform float toi = 0.0;

vec3 nhoe(vec2 uv, vec2 px) {
	vec3 c = vec3(0.0);
	for (int i = -2; i <= 2; i++) {
		for (int j = -2; j <= 2; j++) {
			c += texture(st, uv + vec2(float(i), float(j)) * px).rgb;
		}
	}
	return c / 25.0;
}

void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE * buoc;
	vec3 goc = texture(st, SCREEN_UV).rgb;
	vec3 c = mix(goc, nhoe(SCREEN_UV, px), a);
	if (bong > 0.0) {
		c = mix(c, nhoe(SCREEN_UV - lech * SCREEN_PIXEL_SIZE, px), bong);
	}
	c *= 1.0 - toi;
	COLOR = vec4(c, 1.0);
}
