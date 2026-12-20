/*
 * Q3Rally 3D wheels: shared by cgame and q3_ui. Distributed under GPL-2.0-or-later.
 *
 * Every car draws the same tyre (models/rims/tyre.md3) and the rim the player
 * picked (models/rims/<design>.md3). Both are built for a wheel of radius 64
 * and width 64 (x -32..32) around the axle, in the wheel model space of the
 * cars (+x out of the car). They are scaled to the bounds of the car's own
 * wheel.md3, which only gives the size now. Generator:
 * tools/carbuild/rims/make_wheels.py.
 *
 * The rim string (cvar "rim", userinfo, favourites) is "<design>" or
 * "<design>:<rrggbb>" with the colour of the rim paint.
 *
 * One file per module (cg_players.c, ui_players.c) defines
 * RALLY_WHEELS_IMPLEMENTATION before including this header (q3asm does not
 * allow the same static function in several files of one QVM).
 */
#ifndef RALLY_WHEELS_H
#define RALLY_WHEELS_H

#define RALLY_TYRE_MODEL		"models/rims/tyre.md3"
#define RALLY_RIM_MODEL			"models/rims/%s.md3"
#define RALLY_DEFAULT_RIM3D		"star5"
#define RALLY_DEFAULT_RIM_COLOR	0xc0c2c6
#define RALLY_WHEEL_CANON		64.0f

void Rally_ParseRim( const char *rim, char *design, int designSize, byte color[4] );
const char *Rally_RimDesign( const char *rim );
void Rally_ScaleWheelEntity( refEntity_t *ent, const vec3_t mins, const vec3_t maxs );

#endif /* RALLY_WHEELS_H */

#if defined( RALLY_WHEELS_IMPLEMENTATION ) && !defined( RALLY_WHEELS_IMPLEMENTED )
#define RALLY_WHEELS_IMPLEMENTED

/* splits "design:rrggbb" into the design name and the colour (RGBA bytes) */
void Rally_ParseRim( const char *rim, char *design, int designSize, byte color[4] ) {
	const char *colon = strchr( rim, ':' );
	int rgb = RALLY_DEFAULT_RIM_COLOR;
	int len;

	if ( colon ) {
		char *end;
		long v = strtol( colon + 1, &end, 16 );
		if ( end != colon + 1 && v >= 0 && v <= 0xffffff ) {
			rgb = (int)v;
		}
		len = colon - rim;
	} else {
		len = strlen( rim );
	}
	if ( len >= designSize ) {
		len = designSize - 1;
	}
	memcpy( design, rim, len );
	design[len] = 0;
	color[0] = ( rgb >> 16 ) & 255;
	color[1] = ( rgb >> 8 ) & 255;
	color[2] = rgb & 255;
	color[3] = 255;
}

/* the design name of a rim string, for menus */
const char *Rally_RimDesign( const char *rim ) {
	static char design[64];
	byte color[4];
	Rally_ParseRim( rim, design, sizeof( design ), color );
	return design;
}

/*
 * Turns a positioned wheel entity (axis of the car's wheel.md3, unit length)
 * into the tyre or rim of the 3D wheel: moves it onto the middle of the
 * wheel and scales the canonical model to the wheel's bounds.
 */
void Rally_ScaleWheelEntity( refEntity_t *ent, const vec3_t mins, const vec3_t maxs ) {
	float radius, width, centre;

	radius = maxs[1];
	if ( -mins[1] > radius ) radius = -mins[1];
	if ( maxs[2] > radius ) radius = maxs[2];
	if ( -mins[2] > radius ) radius = -mins[2];
	width = maxs[0] - mins[0];
	centre = 0.5f * ( maxs[0] + mins[0] );
	if ( radius <= 0.0f || width <= 0.0f ) {
		return;
	}
	VectorMA( ent->origin, centre, ent->axis[0], ent->origin );
	VectorScale( ent->axis[0], width / RALLY_WHEEL_CANON, ent->axis[0] );
	VectorScale( ent->axis[1], radius / RALLY_WHEEL_CANON, ent->axis[1] );
	VectorScale( ent->axis[2], radius / RALLY_WHEEL_CANON, ent->axis[2] );
	ent->nonNormalizedAxes = qtrue;
}

#endif /* RALLY_WHEELS_IMPLEMENTATION */
