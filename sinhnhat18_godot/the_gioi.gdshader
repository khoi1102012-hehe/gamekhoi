// To mau y nhu ban Python: anh sang mat phang (flat), den diem + den pin hinh non,
// suong theo khoang cach, vien toi quanh man hinh. Khong dung den cua Godot.
shader_type spatial;
render_mode unshaded, cull_disabled;

uniform vec3 amb = vec3(0.043, 0.043, 0.059);
uniform int nl = 0;
uniform vec4 lp[8];      // xyz: vi tri, w: ban kinh
uniform vec4 lc[8];      // rgb: mau 0..1, a: do sang
uniform vec4 ld[8];      // xyz: huong (den pin), w: cos goc ngoai (-2 = den diem)
uniform float lin[8];    // cos goc trong
uniform vec3 mat;        // vi tri mat nguoi choi
uniform float fogd = 0.095;
uniform vec3 fogc = vec3(15.0, 17.0, 25.0);
uniform float grain = 2.2;
uniform float hat = 0.0;
uniform float em_dat = -1.0;
uniform bool em_chi_sang = false;
uniform float cat_y = 1e9;       // cao hon muc nay thi giau di (con quai tan tu dau xuong chan)
uniform vec3 nhan_mau = vec3(1.0); // nhan mau ca vat (xac thoi dan, do mau...)  // true: chi doi cho von da tu sang (lamp.E = where(E>0, ...))  // >= 0: ca vat tu sang bang muc nay (thay cho do tu sang rieng)

varying vec3 wp;
varying vec3 wn;        // phap tuyen theo dinh (chi mesh nguoi co, UV.y = 1: to bong muot)
varying float muot;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	muot = UV.y;
}

vec3 ra_tuyen_tinh(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

void fragment() {
	if (wp.y > cat_y) {
		discard;
	}
	vec3 n = normalize(cross(dFdx(wp), dFdy(wp)));
	if (muot > 0.5) {
		n = normalize(wn);
	}
	vec3 shade = amb;
	for (int i = 0; i < nl; i++) {
		vec3 d = lp[i].xyz - wp;
		float dist = length(d);
		vec3 dh = d / max(dist, 1e-5);
		float ndl = abs(dot(n, dh));
		float q = dist / lp[i].w;
		float att = lc[i].a / (1.0 + q * q);
		if (ld[i].w > -1.5) {
			float ca = dot(-dh, ld[i].xyz);
			float sp = clamp((ca - ld[i].w) / max(lin[i] - ld[i].w, 1e-4), 0.0, 1.0);
			att *= pow(sp, 1.6);
		}
		shade += lc[i].rgb * (ndl * att);
	}
	vec3 C = COLOR.rgb * 255.0 * nhan_mau;
	float em = em_dat >= 0.0 ? ((em_chi_sang && UV.x <= 0.0) ? 0.0 : em_dat) : UV.x;
	vec3 col = max(C * shade, C * em);
	float dc = distance(wp, mat);
	float ff = exp(-pow(dc * fogd, 1.6));
	col = col * ff + fogc * (1.0 - ff);
	vec2 v2 = (SCREEN_UV - 0.5) * 2.0;
	float vg = clamp(1.15 - 0.42 * pow(length(v2), 2.1), 0.0, 1.0);
	col *= vg;
	if (grain > 0.0) {
		float h = fract(sin(dot(FRAGCOORD.xy + hat, vec2(12.9898, 78.233))) * 43758.5453);
		col += (h - 0.5) * grain * 3.4;
	}
	col = clamp(col / 255.0, 0.0, 1.0);
	ALBEDO = col;
}
