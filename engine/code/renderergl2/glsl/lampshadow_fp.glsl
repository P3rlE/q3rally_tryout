// Q3Rally: lamp shadows (r_lampShadows). One full screen pass per lamp,
// multiplied into the green channel of the screen shadow mask:
// 1 = lit, lower = a model shadow takes away this lamp's share of the light.
uniform sampler2D u_ScreenDepthMap;

uniform sampler2DShadow u_ShadowMap;   // models seen from the lamp
uniform sampler2DShadow u_ShadowMap2;  // the map seen from the lamp

uniform mat4   u_ShadowMvp;
uniform vec4   u_ShadowParams; // xyz = lamp origin, w = light * LAMP_LIGHT_SCALE
uniform vec4   u_Color;        // x = shadow strength * fade, y = shadow range (0 = none)

uniform vec3   u_ViewOrigin;
uniform vec4   u_ViewInfo; // zfar / znear, zfar

varying vec2   var_DepthTex;
varying vec3   var_ViewDir;

// depth is GL_DEPTH_COMPONENT24
#define DEPTH_MAX_ERROR 0.000000059604644775390625

// 12 taps on a Poisson disc, turned per pixel (interleaved gradient noise):
// every tap is a hardware 2x2 comparison (GL_LINEAR), so the edge is a soft
// ramp instead of the stairs of the shadow map texels. Written out (no
// arrays) for the old GLSL versions.
float PCF(const sampler2DShadow shadowmap, const vec2 st, const float dist)
{
	float scale = 2.5 / r_lampShadowMapSize;
	float a = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
	mat2 rot = mat2(cos(a), sin(a), -sin(a), cos(a)) * scale;
	float mult = 0.0;

	mult += shadow2D(shadowmap, vec3(st + rot * vec2(-0.326, -0.406), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2(-0.840, -0.074), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2(-0.696,  0.457), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2(-0.203,  0.621), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2( 0.962, -0.195), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2( 0.473, -0.480), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2( 0.519,  0.767), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2( 0.185, -0.893), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2( 0.507,  0.064), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2( 0.896,  0.412), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2(-0.322, -0.933), dist));
	mult += shadow2D(shadowmap, vec3(st + rot * vec2(-0.792, -0.598), dist));

	return mult * (1.0 / 12.0);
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

		if (lit > 0.15)
		{
			float d = sqrt(d2);
			// a few units towards the lamp: no self-shadowing, and the
			// coarse map depth does not shadow the surface it belongs to
			vec4 shadowpos = u_ShadowMvp * vec4(pos + toLamp * (min(4.0 + d * 0.02, 16.0) / d), 1.0);

			if (shadowpos.w > 0.0 && all(lessThan(abs(shadowpos.xyz), vec3(shadowpos.w))))
			{
				float model, sun;

				shadowpos.xyz = shadowpos.xyz * (0.5 / shadowpos.w) + vec3(0.5);
				model = PCF(u_ShadowMap, shadowpos.xy, shadowpos.z);

				if (model < 0.999)
				{
					// only where the lamp reaches the map (its own shadows
					// are baked into the lightmap); half the taps lit = lit
					sun = clamp(PCF(u_ShadowMap2, shadowpos.xy, shadowpos.z) * 2.0, 0.0, 1.0);
					result = 1.0 - u_Color.x * lit * (1.0 - model) * sun;
				}
			}
		}
	}

	gl_FragColor = vec4(1.0, result, 1.0, 1.0);
}
