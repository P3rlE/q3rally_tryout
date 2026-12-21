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
#define RALLY_RIM_FOLDER		"models/rims"
#define RALLY_RIM_ICON			"models/rims/icon_%s"
#define RALLY_DEFAULT_RIM3D		"star5"
#define RALLY_DEFAULT_RIM_COLOR	0xc0c2c6
#define RALLY_WHEEL_CANON		64.0f

void Rally_ParseRim( const char *rim, char *design, int designSize, byte color[4] );
const char *Rally_RimDesign( const char *rim );
int Rally_RimColor( const char *rim );
void Rally_ComposeRim( const char *design, int rgb, char *out, int size );
qboolean Rally_SameRim( const char *a, const char *b );
qboolean Rally_IsRimDesign( const char *name );
void Rally_ScaleWheelEntity( refEntity_t *ent, const vec3_t mins, const vec3_t maxs );

#endif /* RALLY_WHEELS_H */

#if defined( RALLY_WHEELS_IMPLEMENTATION ) && !defined( RALLY_WHEELS_IMPLEMENTED )
#define RALLY_WHEELS_IMPLEMENTED

/* splits "design:rrggbb" into the design name and the colour (RGBA bytes) */
void Rally_ParseRim( const char *rim, char *design, int designSize, byte color[4] ) {
	const char *colon;
	int rgb = RALLY_DEFAULT_RIM_COLOR;
	int len;

	if ( !rim ) {
		rim = "";
	}
	colon = strchr( rim, ':' );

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

/* the paint colour of a rim string as 0xRRGGBB */
int Rally_RimColor( const char *rim ) {
	char design[64];
	byte color[4];
	Rally_ParseRim( rim, design, sizeof( design ), color );
	return ( color[0] << 16 ) | ( color[1] << 8 ) | color[2];
}

/* "<design>:<rrggbb>" */
void Rally_ComposeRim( const char *design, int rgb, char *out, int size ) {
	Com_sprintf( out, size, "%s:%06x", design, rgb & 0xffffff );
}

/* the same design and colour ("star5" is "star5" in the default colour) */
qboolean Rally_SameRim( const char *a, const char *b ) {
	char da[64], db[64];
	byte ca[4], cb[4];
	Rally_ParseRim( a, da, sizeof( da ), ca );
	Rally_ParseRim( b, db, sizeof( db ), cb );
	return !Q_stricmp( da, db ) && ca[0] == cb[0] && ca[1] == cb[1] && ca[2] == cb[2];
}

/* a file name in models/rims (without .md3) that is a rim the player can pick:
 * not the tyre and not a level of detail (name_1, name_2) */
qboolean Rally_IsRimDesign( const char *name ) {
	int len = name ? strlen( name ) : 0;
	if ( !len || !Q_stricmp( name, "tyre" ) ) {
		return qfalse;
	}
	if ( len > 2 && name[len - 2] == '_' && name[len - 1] >= '0' && name[len - 1] <= '9' ) {
		return qfalse;
	}
	return qtrue;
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
