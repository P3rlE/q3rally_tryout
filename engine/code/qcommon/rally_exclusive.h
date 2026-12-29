/*
===========================================================================
Copyright (C) 2026 Q3Rally Team

This file is part of q3rally source code.

q3rally source code is free software; you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2 of the License,
or (at your option) any later version.
===========================================================================
*/
/*
 * Cars with a rim of their own. Such a car runs only that rim, in its own
 * colour and finish, and no other car runs it. The garage (q3_ui), the server
 * (ClientUserinfoChanged) and the wheel models (Rally_RegisterWheel) all go
 * by this list.
 *
 * String work alone, so the game module uses it too. One file per module
 * defines RALLY_EXCLUSIVE_IMPLEMENTATION before including it (q3asm has no
 * static functions across files): rally_wheels.h does for cgame and q3_ui,
 * g_client.c for the game.
 */
#ifndef RALLY_EXCLUSIVE_H
#define RALLY_EXCLUSIVE_H

/* car folder, rim string ("design:rrggbb") */
#define RALLY_EXCLUSIVE_RIMS( ENTRY ) \
	ENTRY( "project25", "project25:c0c2c6" )

/* what a car that is not on the list gets instead of an exclusive rim */
#define RALLY_EXCLUSIVE_FALLBACK	"star5"

qboolean Rally_CarIs( const char *car, const char *key );
qboolean Rally_SameDesign( const char *rimA, const char *rimB );
const char *Rally_ExclusiveRim( const char *car );
qboolean Rally_IsExclusiveRim( const char *rim );
qboolean Rally_RimAllowed( const char *car, const char *design );
void Rally_EnforceRim( const char *car, char *rim, int size );

#endif /* RALLY_EXCLUSIVE_H */

#if defined( RALLY_EXCLUSIVE_IMPLEMENTATION ) && !defined( RALLY_EXCLUSIVE_IMPLEMENTED )
#define RALLY_EXCLUSIVE_IMPLEMENTED

/* "car" or "car/skin" is the car folder key */
qboolean Rally_CarIs( const char *car, const char *key ) {
	const char *slash;
	int len;
	if ( !car || !key ) {
		return qfalse;
	}
	slash = strchr( car, '/' );
	len = slash ? (int)( slash - car ) : (int)strlen( car );
	return len == (int)strlen( key ) && !Q_stricmpn( car, key, len );
}

/* the design of a rim string is everything before the first ':' */
qboolean Rally_SameDesign( const char *rimA, const char *rimB ) {
	int la, lb;
	const char *c;
	if ( !rimA || !rimB ) {
		return qfalse;
	}
	c = strchr( rimA, ':' );
	la = c ? (int)( c - rimA ) : (int)strlen( rimA );
	c = strchr( rimB, ':' );
	lb = c ? (int)( c - rimB ) : (int)strlen( rimB );
	return la == lb && la > 0 && !Q_stricmpn( rimA, rimB, la );
}

/* the rim string a car must run, or NULL when it may pick */
const char *Rally_ExclusiveRim( const char *car ) {
#define RALLY_EXCLUSIVE_FIND( key, rim ) if ( Rally_CarIs( car, key ) ) return rim;
	RALLY_EXCLUSIVE_RIMS( RALLY_EXCLUSIVE_FIND )
#undef RALLY_EXCLUSIVE_FIND
	return NULL;
}

/* a rim (string or design) that belongs to one car only */
qboolean Rally_IsExclusiveRim( const char *rim ) {
#define RALLY_EXCLUSIVE_DESIGN( key, own ) if ( Rally_SameDesign( rim, own ) ) return qtrue;
	RALLY_EXCLUSIVE_RIMS( RALLY_EXCLUSIVE_DESIGN )
#undef RALLY_EXCLUSIVE_DESIGN
	return qfalse;
}

/* may this car show this rim design in the garage */
qboolean Rally_RimAllowed( const char *car, const char *design ) {
	const char *own = Rally_ExclusiveRim( car );
	if ( own ) {
		return Rally_SameDesign( design, own );
	}
	return !Rally_IsExclusiveRim( design );
}

/* the rim the car actually runs: its own one, or anything but another car's own */
void Rally_EnforceRim( const char *car, char *rim, int size ) {
	const char *own = Rally_ExclusiveRim( car );
	if ( own ) {
		Q_strncpyz( rim, own, size );
	} else if ( Rally_IsExclusiveRim( rim ) ) {
		Q_strncpyz( rim, RALLY_EXCLUSIVE_FALLBACK, size );
	}
}

#endif /* RALLY_EXCLUSIVE_IMPLEMENTATION */
