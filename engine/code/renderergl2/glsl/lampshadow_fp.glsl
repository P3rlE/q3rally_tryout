// Q3Rally: lamp shadows (r_lampShadows). One full screen pass per lamp,
// multiplied into the green channel of the screen shadow mask:
// 1 = lit, lower = a model shadow takes away this lamp's share of the light.
uniform sampler2D u_ScreenDepthMap;

uniform sampler2D       u_ShadowMap;   // models seen from the lamp (plain depth, no compare)
uniform sampler2DShadow u_ShadowMap2;  // the map seen from the lamp

uniform mat4   u_ShadowMvp;
uniform vec4   u_ShadowParams; // xyz = lamp origin, w = light * LAMP_LIGHT_SCALE
uniform vec4   u_Color;        // x = shadow strength * fade, y = shadow range (0 = none),
                               // z = zfar of the lamp view, w = lamp size / (2 tan(fov / 2))

uniform vec3   u_ViewOrigin;
uniform vec4   u_ViewInfo; // zfar / znear, zfar

varying vec2   var_DepthTex;
varying vec3   var_ViewDir;

// depth is GL_DEPTH_COMPONENT24
#define DEPTH_MAX_ERROR 0.000000059604644775390625

// the depth along the lamp's view from a depth map value
float lampZ(float d)
{
	return r_lampZNear * u_Color.z / (u_Color.z - d * (u_Color.z - r_lampZNear));
}

// Soft shadows of a lamp with a size (PCSS): find the cars between the lamp
// and this point, then filter as wide as the penumbra a light that wide
// casts there. Near the car (contact) the edge is sharp, further away it
// gets softer. Taps on a Vogel disc (golden angle spiral), turned per pixel
// (interleaved gradient noise).
#define BLOCKER_TAPS 12
#define FILTER_TAPS 24

vec2 vogel(int i, int count, float phi)
{
	float r = sqrt((float(i) + 0.5) / float(count));
	float t = float(i) * 2.3999632 + phi;
	return vec2(cos(t), sin(t)) * r;
}

float ModelShadow(const vec2 st, const float dist)
{
	float phi = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
	float search = 24.0 / r_lampShadowMapSize;
	float sum = 0.0, n = 0.0, lit = 0.0;
	float zr, zb, radius;
	int i;

	for (i = 0; i < BLOCKER_TAPS; i++)
	{
		float b = texture2D(u_ShadowMap, st + vogel(i, BLOCKER_TAPS, phi) * search).r;
		if (b < dist)
		{
			sum += lampZ(b);
			n += 1.0;
		}
	}

	if (n < 0.5)
		return 1.0;

	zr = lampZ(dist);
	zb = sum / n;
	radius = clamp(u_Color.w * (zr - zb) / (zb * zr), 1.5 / r_lampShadowMapSize, 24.0 / r_lampShadowMapSize);

	for (i = 0; i < FILTER_TAPS; i++)
		lit += step(dist, texture2D(u_ShadowMap, st + vogel(i, FILTER_TAPS, phi) * radius).r);

	return lit * (1.0 / float(FILTER_TAPS));
}

// the map seen from the lamp: a hardware compare, 4 taps
float MapPCF(const vec2 st, const float dist)
{
	float scale = 1.5 / r_lampShadowMapSize;
	float mult;

	mult  = shadow2D(u_ShadowMap2, vec3(st + vec2(-scale, -scale), dist));
	mult += shadow2D(u_ShadowMap2, vec3(st + vec2( scale, -scale), dist));
	mult += shadow2D(u_ShadowMap2, vec3(st + vec2(-scale,  scale), dist));
	mult += shadow2D(u_ShadowMap2, vec3(st + vec2( scale,  scale), dist));

	return mult * 0.25;
}

float getLinearDepth(sampler2D depthMap, vec2 tex, float zFarDivZNear)
{
	float sampleZDivW = texture2D(depthMap, tex).r - DEPTH_MAX_ERROR;
	return 1.0 / mix(zFarDivZNear, 1.0, sampleZDivW);
}

void main()
{
	float result = 1.0;
	float depth = getLinearDepth(u_ScreenDepthMap, var_DepthTex, u_ViewInfo.x);

	if (depth < 0.999)
	{
		vec3 pos = u_ViewOrigin + var_ViewDir * (depth - 0.5 / u_ViewInfo.x);
		vec3 toLamp = u_ShadowParams.xyz - pos;
		float d2 = dot(toLamp, toLamp);
		float lit = sqrt(min(u_ShadowParams.w / max(d2, 1.0), 1.0));

		// a lamp with a shadow range: fade out over its last quarter
		if (u_Color.y > 0.0)
			lit *= clamp((u_Color.y - sqrt(d2)) * 4.0 / u_Color.y, 0.0, 1.0);

		// the faintest lamps are skipped: fade their share out, no step
		lit *= smoothstep(0.08, 0.2, lit);

		if (lit > 0.001)
		{
			float d = sqrt(d2);
			// a few units towards the lamp: no self-shadowing, and the
			// coarse map depth does not shadow the surface it belongs to
			vec4 shadowpos = u_ShadowMvp * vec4(pos + toLamp * (min(4.0 + d * 0.02, 16.0) / d), 1.0);

			if (shadowpos.w > 0.0 && all(lessThan(abs(shadowpos.xyz), vec3(shadowpos.w))))
			{
				float model, sun;

				// fade out towards the border of the lamp's view: a car half
				// outside it would otherwise lose its shadow along a straight line
				vec2 border = abs(shadowpos.xy) / shadowpos.w;
				float edge = clamp((1.0 - max(border.x, border.y)) * 6.0, 0.0, 1.0);

				shadowpos.xyz = shadowpos.xyz * (0.5 / shadowpos.w) + vec3(0.5);
				model = ModelShadow(shadowpos.xy, shadowpos.z);

				if (model < 0.999)
				{
					// only where the lamp reaches the map (its own shadows
					// are baked into the lightmap); half the taps lit = lit
					sun = clamp(MapPCF(shadowpos.xy, shadowpos.z) * 2.0, 0.0, 1.0);
					result = 1.0 - u_Color.x * lit * (1.0 - model) * sun * edge;
				}
			}
		}
	}

	gl_FragColor = vec4(1.0, result, 1.0, 1.0);
}
