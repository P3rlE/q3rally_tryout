// Q3Rally: one shadow filter for the sun, the lamps and the headlights.
// GLSL_InitGPUShader puts this file in front of shadowmask, lampshadow and
// spotlight (after the header with their defines).
//
// Soft shadows of a light with a size (PCSS, percentage-closer soft shadows):
// first the blockers between the light and this point are found and their
// mean depth taken, then the shadow map is filtered as wide as the penumbra a
// light that big casts there. Near the blocker (the contact under a car) the
// edge is sharp, further away it gets softer. The taps lie on a Vogel disc
// (golden angle spiral), turned per pixel with interleaved gradient noise,
// the same for every light. The shadow maps hold plain depth (no hardware
// compare).

#if defined(USE_SHADOW_FILTER2)
#define SF_BLOCKER_TAPS 16
#define SF_FILTER_TAPS 32
#elif defined(USE_SHADOW_FILTER)
#define SF_BLOCKER_TAPS 12
#define SF_FILTER_TAPS 24
#else
#define SF_BLOCKER_TAPS 6
#define SF_FILTER_TAPS 10
#endif

// the turn of the disc for this pixel (interleaved gradient noise)
float SF_Angle(void)
{
	return 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
}

// tap i of count on a disc of radius 1
vec2 SF_Vogel(int i, int count, float phi)
{
	float r = sqrt((float(i) + 0.5) / float(count));
	float t = float(i) * 2.3999632 + phi;
	return vec2(cos(t), sin(t)) * r;
}

// a depth map value as the distance along the light's view
// proj.x = near plane (0: orthographic, then the value times proj.y)
float SF_Linear(float d, vec4 proj)
{
	if (proj.x <= 0.0)
		return d * proj.y;
	return proj.x * proj.y / (proj.y - d * (proj.y - proj.x));
}

// How lit this point is (0 = in full shadow, 1 = lit).
//   map     plain depth seen from the light
//   st      this point in the map, dist its depth there
//   proj    x = near plane (0 = orthographic), y = far plane (orthographic:
//           the depth range in world units), z = the size of the light:
//             perspective:  light size / (2 tan(fov / 2)),
//                           penumbra = z (zr - zb) / (zb zr)
//             orthographic: tan(angular radius) * map units per world unit,
//                           penumbra = z (zr - zb)
//   search  radius of the blocker search, minR / maxR: the smallest and the
//           widest filter (all in map units, 1 = the whole map)
float SF_Shadow(sampler2D map, vec2 st, float dist, vec4 proj, float search, float minR, float maxR)
{
	float phi = SF_Angle();
	float sum = 0.0, n = 0.0, lit = 0.0;
	float zr, zb, radius;
	int i;

	for (i = 0; i < SF_BLOCKER_TAPS; i++)
	{
		float b = texture2D(map, st + SF_Vogel(i, SF_BLOCKER_TAPS, phi) * search).r;
		if (b < dist)
		{
			sum += SF_Linear(b, proj);
			n += 1.0;
		}
	}

	if (n < 0.5)
		return 1.0;

	zr = SF_Linear(dist, proj);
	zb = sum / n;
	radius = proj.z * max(zr - zb, 0.0);
	if (proj.x > 0.0)
		radius /= max(zb * zr, 1e-6);
	radius = clamp(radius, minR, maxR);

	for (i = 0; i < SF_FILTER_TAPS; i++)
		lit += step(dist, texture2D(map, st + SF_Vogel(i, SF_FILTER_TAPS, phi) * radius).r);

	return lit * (1.0 / float(SF_FILTER_TAPS));
}

// Does the light reach the map here? The map's own shadows are baked into
// the lightmap, so a model shadow only counts where the map itself is lit.
// map: the map seen from the light, with hardware compare (each tap is a
// bilinear 2x2 test); radius in map units. Half the taps lit already counts
// as fully lit, with a soft ramp instead of a step, so the coarse map view
// neither punches holes into car shadows nor leaves hard bright streaks
// along columns and walls.
float SF_MapLit(sampler2DShadow map, vec2 st, float dist, float radius)
{
	float phi = SF_Angle();
	float lit = 0.0;
	int i;

	for (i = 0; i < SF_BLOCKER_TAPS; i++)
		lit += shadow2D(map, vec3(st + SF_Vogel(i, SF_BLOCKER_TAPS, phi) * radius, dist));

	return smoothstep(0.15, 0.6, lit * (1.0 / float(SF_BLOCKER_TAPS)));
}

// The proj of an orthographic shadow view (the sun cascades) from its matrix:
// the depth range and the map units per world unit come from the lengths of
// its rows. tanRadius: tan of the light's angular radius.
vec4 SF_OrthoProj(mat4 mvp, float tanRadius)
{
	float sx = length(vec3(mvp[0][0], mvp[1][0], mvp[2][0]));
	float sz = length(vec3(mvp[0][2], mvp[1][2], mvp[2][2]));

	return vec4(0.0, 2.0 / max(sz, 1e-8), tanRadius * 0.5 * sx, 0.5 * sx);
}
