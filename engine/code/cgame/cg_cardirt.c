/*
===========================================================================
Copyright (C) 2002-2026 Q3Rally Team (Per Thormann - perle@q3rally.com)

This file is part of q3rally source code.

q3rally source code is free software; you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2 of the License,
or (at your option) any later version.
===========================================================================
*/
//
// cg_cardirt.c -- Q3Rally: cars get dirty, wet and snowed in during a race
//
// Every client works it out for every car it sees, from what the tyres
// run on (CG_SurfaceEffects) and the weather where the car is; nothing
// goes over the network. The renderer draws it over the opaque parts of
// the car body and the wheels (OpenGL2, r_carDirt, see RB_CarDirtPass).
//
// - dirt: thrown up by the tyres on loose ground, in the colour of that
//   ground; wet loose ground makes mud, a wet road a thin grey film. Dry
//   dust blows off on a dry road, water and rain wash it off slowly.
// - wet: the rain where the sky is above the car, the spray of a wet
//   road, water; dries off afterwards, faster when driving.
// - snow: the snowfall settles on the top while the car stands or drives
//   slowly, blows off at speed and melts in the rain.
//
// The state is kept on the entity of the client (cg_entities[clientNum]),
// cleaned when the car respawns after it was destroyed.
//

#include "cg_local.h"

#define DIRT_MIN( a, b )	( ( a ) < ( b ) ? ( a ) : ( b ) )
#define DIRT_MAX( a, b )	( ( a ) > ( b ) ? ( a ) : ( b ) )

#define DIRT_SPEED_REF		1000.0f		// units per second, about 100 km/h
#define DIRT_TYRES			4.0f
#define DIRT_MAX_STEP		0.1f		// seconds; a car out of view does not catch up

typedef struct {
	int		flags;
	float	color[3];
	float	rate;		// dirt per second with all tyres on it at DIRT_SPEED_REF
} dirtSurface_t;

static const dirtSurface_t dirtSurfaces[] = {
	{ SURF_DIRT,	{ 0.36f, 0.27f, 0.18f },	0.016f },
	{ SURF_DUST,	{ 0.56f, 0.46f, 0.32f },	0.019f },
	{ SURF_SAND,	{ 0.66f, 0.56f, 0.40f },	0.011f },
	{ SURF_GRAVEL,	{ 0.47f, 0.42f, 0.35f },	0.011f },
	{ SURF_GRASS,	{ 0.30f, 0.30f, 0.16f },	0.006f },
};

static const float dirtSlushColor[3] = { 0.78f, 0.80f, 0.84f };	// snow thrown up from the road
static const float dirtRoadColor[3] = { 0.33f, 0.31f, 0.28f };		// spray of a wet road

/*
=================
CG_CarDirtContact

One tyre of the car this frame (CG_SurfaceEffects; the counts are reset
there with the other tyre counts). A frame can draw the car more than once
(the rear view), so everything is counted per tyre sample and averaged.
=================
*/
void CG_CarDirtContact( centity_t *cent, int surfaceFlags, qboolean snowSurface, qboolean wetSurface, qboolean inWater )
{
	const float *color = NULL;
	float rate = 0.0f;
	int i;

	cent->tyreSamples++;

	if ( inWater ) {
		cent->tyreWaterContacts++;
		return;
	}
	if ( surfaceFlags & ( SURF_ICE | SURF_SKY ) ) {
		return;
	}

	wetSurface = wetSurface || cgs.mapWetness > 0.3f;

	if ( snowSurface ) {
		color = dirtSlushColor;
		rate = 0.018f;
	} else {
		for ( i = 0; i < (int)( sizeof( dirtSurfaces ) / sizeof( dirtSurfaces[0] ) ); i++ ) {
			if ( surfaceFlags & dirtSurfaces[i].flags ) {
				color = dirtSurfaces[i].color;
				rate = dirtSurfaces[i].rate;
				if ( wetSurface ) {
					rate *= 2.0f;		// mud sticks
					cent->tyreMudContacts++;
				}
				break;
			}
		}
		if ( !color ) {
			if ( !wetSurface ) {
				cent->tyreDryRoadContacts++;	// a road: dry dust blows off
				return;
			}
			color = dirtRoadColor;
			rate = 0.003f;
		}
	}

	cent->tyreDirtRate += rate;
	VectorMA( cent->tyreDirtColor, rate, color, cent->tyreDirtColor );
}

/*
=================
CG_CarDirtAdd

Puts amount of dirt of a colour on the car, mud = how wet it is.
=================
*/
static void CG_CarDirtAdd( centity_t *cent, float amount, const vec3_t color, float mud )
{
	float f;

	if ( amount <= 0.0f || cent->dirt >= 1.0f ) {
		return;
	}
	// the new dirt changes the colour as much as it adds to what is there
	f = amount / ( cent->dirt + amount );
	cent->dirtColor[0] += ( color[0] - cent->dirtColor[0] ) * f;
	cent->dirtColor[1] += ( color[1] - cent->dirtColor[1] ) * f;
	cent->dirtColor[2] += ( color[2] - cent->dirtColor[2] ) * f;
	cent->dirtMud += ( mud - cent->dirtMud ) * f;
	cent->dirt = DIRT_MIN( 1.0f, cent->dirt + amount );
}

static float CG_Approach( float value, float target, float up, float down )
{
	if ( value < target ) {
		return DIRT_MIN( target, value + up );
	}
	return DIRT_MAX( target, value - down );
}

/*
=================
CG_CarDirtUpdate

Once per frame for a car (CG_Player), from the tyre contacts of the last
frame and the weather where the car is. cent is the entity of the client,
which keeps the state and gets the tyre contacts; drawn is the one drawn
(cg.predictedPlayerEntity for the player's own car).
=================
*/
void CG_CarDirtUpdate( centity_t *cent, const centity_t *drawn )
{
	centity_t *self;
	float dt, speed, sf, rain, snowfall, tyres, mud, dryRoad, water, wetRoad;
	vec3_t color, top;

	if ( drawn->currentState.eFlags & EF_DEAD ) {
		cent->dirtDead = qtrue;
		cent->dirtTime = cg.time;
		return;
	}
	// a new car after it was destroyed is clean
	if ( cent->dirtDead ) {
		cent->dirtDead = qfalse;
		cent->dirt = cent->dirtWet = cent->dirtSnow = cent->dirtMud = 0.0f;
		cent->dirtTime = cg.time;
	}

	if ( !cent->dirtTime ) {
		// a car seen for the first time has driven the same race as the
		// player, so it starts as dirty as the player's car
		self = &cg_entities[cg.snap->ps.clientNum];
		if ( self != cent && self->dirtTime ) {
			cent->dirt = self->dirt;
			cent->dirtWet = self->dirtWet;
			cent->dirtSnow = self->dirtSnow;
			cent->dirtMud = self->dirtMud;
			VectorCopy( self->dirtColor, cent->dirtColor );
		}
		cent->dirtTime = cg.time;
		return;
	}

	dt = ( cg.time - cent->dirtTime ) * 0.001f;
	cent->dirtTime = cg.time;
	if ( dt <= 0.0f ) {
		return;		// paused, or a second view of the same frame
	}
	dt = DIRT_MIN( dt, DIRT_MAX_STEP );

	speed = VectorLength( drawn->currentState.pos.trDelta );
	sf = speed / DIRT_SPEED_REF;

	VectorCopy( drawn->lerpOrigin, top );
	top[2] += 32.0f;
	CG_WeatherFallAt( top, &rain, &snowfall );

	// the share of the tyres on each kind of ground
	tyres = cent->tyreSamples > 0 ? 1.0f / cent->tyreSamples : 0.0f;
	mud = cent->tyreMudContacts * tyres;
	dryRoad = cent->tyreDryRoadContacts * tyres;
	water = cent->tyreWaterContacts * tyres;
	wetRoad = ( cent->tyreWetContacts + cent->tyreMudContacts ) * tyres;

	// dirt from the tyres, more with speed
	if ( cent->tyreDirtRate > 0.0f ) {
		VectorScale( cent->tyreDirtColor, 1.0f / cent->tyreDirtRate, color );
		CG_CarDirtAdd( cent, cent->tyreDirtRate * tyres * DIRT_TYRES * DIRT_MIN( sf, 1.5f ) * dt, color, mud > 0.0f ? 1.0f : 0.0f );
	}
	// dry dust blows off on a dry road
	if ( dryRoad > 0.0f && cent->dirtMud < 0.5f && cent->dirtWet < 0.2f ) {
		cent->dirt -= 0.003f * DIRT_MIN( sf, 1.5f ) * dryRoad * dt;
	}
	// water washes, rain slowly
	if ( water > 0.0f && speed > 150.0f ) {
		cent->dirt -= 0.25f * water * dt;
		cent->dirtSnow -= 0.3f * dt;
	}
	cent->dirt -= 0.004f * rain * dt;
	cent->dirt = Com_Clamp( 0.0f, 1.0f, cent->dirt );

	// the rain turns dust into mud, the mud dries when the car does
	if ( rain > 0.0f ) {
		cent->dirtMud = CG_Approach( cent->dirtMud, rain, 0.05f * dt, 0.0f );
	} else if ( cent->dirtWet < 0.1f ) {
		cent->dirtMud = DIRT_MAX( 0.0f, cent->dirtMud - 0.008f * dt );
	}

	// wet paint: the rain, the spray of a wet road, water
	{
		float target = rain;

		if ( wetRoad > 0.0f ) {
			target = DIRT_MAX( target, 0.5f * DIRT_MIN( sf, 1.0f ) );
		}
		if ( water > 0.0f && speed > 150.0f ) {
			target = 1.0f;
		}
		if ( snowfall > 0.0f ) {
			target = DIRT_MIN( target, 0.15f );
		}
		cent->dirtWet = CG_Approach( cent->dirtWet, target, 0.5f * dt, 0.012f * ( 1.0f + 2.0f * DIRT_MIN( sf, 1.5f ) ) * dt );
	}

	// snow on the top: settles while the car stands or crawls, blows off
	// at speed, melts in the rain and slowly without snowfall
	cent->dirtSnow += 0.02f * snowfall * dt;
	cent->dirtSnow -= 0.05f * DIRT_MAX( 0.0f, sf - 0.3f ) * dt;
	cent->dirtSnow -= ( rain > 0.0f ? 0.06f * rain : ( snowfall > 0.0f ? 0.0f : 0.002f ) ) * dt;
	cent->dirtSnow = Com_Clamp( 0.0f, 1.0f, cent->dirtSnow );
}

/*
=================
CG_CarDirtApply

Hands the state to a refEntity of the car (wheel: the wheels, which get
dirtier and no snow). cg_carDirtDebug "dirt wet snow mud" (cheat) sets
it for every car, for screenshots and tests.
=================
*/
void CG_CarDirtApply( const centity_t *cent, refEntity_t *ent, qboolean wheel )
{
	float dirt = cent->dirt, wet = cent->dirtWet, snow = cent->dirtSnow, mud = cent->dirtMud;
	vec3_t color;
	int i;

	VectorCopy( cent->dirtColor, color );

	if ( cg_carDirtDebug.string[0] ) {
		float d[4] = { -1.0f, -1.0f, -1.0f, -1.0f };

		sscanf( cg_carDirtDebug.string, "%f %f %f %f", &d[0], &d[1], &d[2], &d[3] );
		if ( d[0] >= 0.0f ) dirt = d[0];
		if ( d[1] >= 0.0f ) wet = d[1];
		if ( d[2] >= 0.0f ) snow = d[2];
		if ( d[3] >= 0.0f ) mud = d[3];
		if ( dirt > 0.0f && !color[0] && !color[1] && !color[2] ) {
			VectorCopy( dirtSurfaces[0].color, color );
		}
	}

	if ( wheel ) {
		dirt = DIRT_MIN( 1.0f, dirt * 1.4f );
		snow = 0.0f;
	}
	if ( dirt <= 0.002f && wet <= 0.002f && snow <= 0.002f ) {
		return;
	}

	ent->renderfx |= RF_CARDIRT;
	ent->dirt[0] = Com_Clamp( 0.0f, 1.0f, dirt );
	ent->dirt[1] = Com_Clamp( 0.0f, 1.0f, wet );
	ent->dirt[2] = Com_Clamp( 0.0f, 1.0f, snow );
	ent->dirt[3] = wheel ? 1.0f : 0.0f;
	for ( i = 0; i < 3; i++ ) {
		ent->dirtColor[i] = (byte)( Com_Clamp( 0.0f, 1.0f, color[i] ) * 255.0f );
	}
	ent->dirtColor[3] = (byte)( Com_Clamp( 0.0f, 1.0f, mud ) * 255.0f );
}

// carDirt: the dirt of the car of the player (or the followed one)
void CG_CarDirt_f( void )
{
	const centity_t *cent = &cg_entities[cg.snap ? cg.snap->ps.clientNum : 0];

	CG_Printf( "dirt %.2f (colour %.2f %.2f %.2f, mud %.2f), wet %.2f, snow %.2f\n", cent->dirt,
		cent->dirtColor[0], cent->dirtColor[1], cent->dirtColor[2], cent->dirtMud, cent->dirtWet, cent->dirtSnow );
}
