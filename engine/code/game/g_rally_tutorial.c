/*
===========================================================================
Copyright (C) 2026 Q3Rally Team (Per Thormann - q3rally@gmail.com)

This file is part of q3rally source code.

q3rally source code is free software; you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2 of the License,
or (at your option) any later version.
===========================================================================

The tutorial: a sprint map with worldspawn "tutorial" "1" (q3r_tutorial).
Its stations are the sprint's checkpoints, so a car that crashes comes back
at the last station. Each station shows a card in the HUD (cgame:
cg_hud_modern.c, the "tut" command): target_tutorial sends it, trigger_tutorial
tests what the player did (a speed, stopping in a box, the lights). The
finish does not end the match: it shows the end card with the time, and the
player goes back to the menu or drives on. No bots, no ladder, no time limit.
*/

#include "g_local.h"

void InitTrigger( gentity_t *self );

#define TUT_ACTIVE		0
#define TUT_DONE		1
#define TUT_RETRY		2
#define TUT_COMPLETE	3
#define TUT_HIDE		4

/* target_tutorial spawnflags */
#define TUT_SF_DONE		1	/* the station is done: green, the text says what is next */
#define TUT_SF_RETRY	2	/* it failed: the text says why ({speed}, {need}) */
#define TUT_SF_HIDE		4	/* take the card away */

/* trigger_tutorial spawnflags */
#define TUT_SF_STOP		1	/* stand still in it ("maxspeed", "wait") */
#define TUT_SF_LIGHTS	2	/* drive through with the headlights on */

static float G_Tutorial_Kmh( gentity_t *player ) {
	vec3_t v;
	VectorCopy( player->client->ps.velocity, v );
	v[2] = 0.0f;
	return VectorLength( v ) / CP_M_2_QU * 3.6f;
}

/* the text between quotes: no quotes in it */
static const char *G_Tutorial_Quote( const char *text ) {
	static char buffers[4][MAX_STRING_CHARS / 2];
	static int which;
	char *out = buffers[which++ & 3];
	int n = 0;
	if ( !text ) text = "";
	for ( ; *text && n < (int)sizeof( buffers[0] ) - 1; text++ ) {
		out[n++] = *text == '"' ? '\'' : *text;
	}
	out[n] = 0;
	return out;
}

static void G_Tutorial_Send( gentity_t *player, int state, int station, int got, int need,
                             const char *title, const char *text, const char *what, const char *status ) {
	trap_SendServerCommand( player - g_entities, va( "tut %i %i %i %i %i %i %i \"%s\" \"%s\" \"%s\" \"%s\"",
		state, station, level.tutorialStations, got, need,
		player->client->tutorialSpeed, player->client->tutorialNeed,
		G_Tutorial_Quote( title ), G_Tutorial_Quote( text ), G_Tutorial_Quote( what ), G_Tutorial_Quote( status ) ) );
}

/*
================
G_Tutorial_ReadMap

From SP_worldspawn: "tutorial" "1" makes this the tutorial, "tutorialStations"
says how many stations its cards count (default 8).
================
*/
void G_Tutorial_ReadMap( void ) {
	char *s;
	G_SpawnString( "tutorial", "0", &s );
	level.tutorial = atoi( s ) ? qtrue : qfalse;
	G_SpawnInt( "tutorialStations", "8", &level.tutorialStations );
	if ( level.tutorialStations < 1 ) level.tutorialStations = 1;
	trap_Cvar_Set( "g_tutorial", level.tutorial ? "1" : "0" );
	if ( level.tutorial ) {
		/* alone and without a clock */
		trap_Cvar_Set( "bot_minplayers", "0" );
		trap_Cvar_Set( "timelimit", "0" );
	}
}

/* a player comes in: the client learns it is the tutorial (no card yet) */
void G_Tutorial_ClientBegin( gentity_t *player ) {
	if ( !level.tutorial || ( player->r.svFlags & SVF_BOT ) ) return;
	G_Tutorial_Send( player, TUT_HIDE, 1, 0, 0, "", "", "", "" );
}

/*
================
G_Tutorial_Finish

From the finish line (Touch_Finish), once every station was passed: the end
card with the time. The match goes on, the car stays on the map.
================
*/
qboolean G_Tutorial_Finish( gentity_t *finish, gentity_t *player ) {
	int ms;
	if ( !level.tutorial ) return qfalse;
	if ( player->client->tutorialComplete ) return qtrue;
	player->client->tutorialComplete = qtrue;
	ms = player->client->lapStartTime > 0 ? level.time - player->client->lapStartTime : 0;	/* from the start line */
	G_Tutorial_Send( player, TUT_COMPLETE, level.tutorialStations, ms, 0, "Tutorial complete",
		finish->tutorialText ? finish->tutorialText :
		"You know the basics: driving, nitro, weapons, checkpoints. Pick a mode and a track in the main menu, "
		"or drive the tutorial again any time.", "", "" );
	G_UseTargets( finish, player );
	return qtrue;
}

/*QUAKED target_tutorial (0 .7 .7) (-8 -8 -8) (8 8 8) DONE RETRY HIDE
Shows a station's card in the tutorial's HUD to the player who fired it.
"station"	which station of the map's tutorialStations (1 ..)
"title"		the card's title ("Handbrake")
"text"		what to do; keys by their binding in braces: "Hold {+button14} ..."; a failed speed
			trap's {speed} and the {need}ed one show in the player's unit
"what"		with "count": what is counted ("Barrels"); each func_breakable that fires
			this counts one, the last one fires the targets
"count"		how many
"status"	a small line under the text ("Back to the start of the straight")
DONE: the station is done (the card turns green); the text says what comes next
RETRY: it failed (the label says "Try again")
HIDE: the card goes away
*/
static void Use_TargetTutorial( gentity_t *self, gentity_t *other, gentity_t *activator ) {
	int state;
	if ( !activator || !activator->client || !level.tutorial ) return;

	/* a barrel broke: one more */
	if ( self->count > 0 && other && other->classname && !Q_stricmp( other->classname, "func_breakable" ) ) {
		if ( self->tutorialGot >= self->count ) return;
		self->tutorialGot++;
		G_Tutorial_Send( activator, TUT_ACTIVE, self->tutorialStation, self->tutorialGot, self->count,
			self->tutorialTitle, self->tutorialText, self->tutorialWhat, self->tutorialStatus );
		if ( self->tutorialGot >= self->count ) G_UseTargets( self, activator );
		return;
	}

	state = ( self->spawnflags & TUT_SF_HIDE ) ? TUT_HIDE : ( self->spawnflags & TUT_SF_DONE ) ? TUT_DONE :
	        ( self->spawnflags & TUT_SF_RETRY ) ? TUT_RETRY : TUT_ACTIVE;
	G_Tutorial_Send( activator, state, self->tutorialStation, self->tutorialGot, self->count,
		self->tutorialTitle, self->tutorialText, self->tutorialWhat, self->tutorialStatus );
	if ( state != TUT_ACTIVE ) G_UseTargets( self, activator );
}

/* a key's text, kept (G_SpawnString's points into the spawn buffer) */
static char *G_Tutorial_Key( const char *key ) {
	char *s;
	G_SpawnString( key, "", &s );
	return G_NewString( s );
}

void SP_target_tutorial( gentity_t *ent ) {
	G_SpawnInt( "station", "1", &ent->tutorialStation );
	ent->tutorialTitle = G_Tutorial_Key( "title" );
	ent->tutorialText = G_Tutorial_Key( "text" );
	ent->tutorialWhat = G_Tutorial_Key( "what" );
	ent->tutorialStatus = G_Tutorial_Key( "status" );
	G_SpawnInt( "count", "0", &ent->count );
	ent->tutorialGot = 0;
	ent->use = Use_TargetTutorial;
}

/*QUAKED trigger_tutorial (.5 .5 .5) ? STOP LIGHTS
Tests what the player did, in the tutorial, and fires "target" when it worked
(once), "target2" when it did not (at most every two seconds).
"minspeed"	km/h the car needs when it drives in (a speed trap)
STOP: the car has to stop in it: at most "maxspeed" km/h (default 10) for "wait" seconds (default 0.5)
LIGHTS: the headlights have to be on
*/
static void G_Tutorial_Fail( gentity_t *self, gentity_t *player ) {
	if ( self->tutorialLast && level.time - self->tutorialLast < 2000 ) return;
	self->tutorialLast = level.time;
	G_UseTargets2( self, player );
}

static void Touch_TriggerTutorial( gentity_t *self, gentity_t *other, trace_t *trace ) {
	float kmh;
	if ( !other->client || !level.tutorial || other->client->ps.stats[STAT_HEALTH] <= 0 ) return;
	kmh = G_Tutorial_Kmh( other );

	if ( self->spawnflags & TUT_SF_STOP ) {
		/* the car came in: watch it from now on (Think_TriggerTutorialStop) */
		if ( !self->nextthink ) {
			self->activator = other;
			self->tutorialSince = level.time;
			self->nextthink = level.time + FRAMETIME;
		}
		return;
	} else if ( self->spawnflags & TUT_SF_LIGHTS ) {
		if ( !( other->client->ps.extra_eFlags & CF_HEADLIGHTS ) ) {
			G_Tutorial_Fail( self, other );
			return;
		}
	} else if ( self->tutorialMin > 0.0f ) {
		/* the speed when it drives in: one verdict a pass */
		if ( self->tutorialSince && level.time - self->tutorialSince < 1000 ) {
			self->tutorialSince = level.time;
			return;
		}
		self->tutorialSince = level.time;
		if ( kmh < self->tutorialMin ) {
			other->client->tutorialSpeed = (int)( kmh + 0.5f );
			other->client->tutorialNeed = (int)( self->tutorialMin + 0.5f );
			self->tutorialLast = 0;
			G_Tutorial_Fail( self, other );
			return;
		}
	}
	/* done: once */
	self->touch = NULL;
	G_UseTargets( self, other );
}

/* STOP: still in the box for a moment; the clock starts again when the car
 * moves, and stops when it leaves */
static void Think_TriggerTutorialStop( gentity_t *self ) {
	gentity_t *car = self->activator;
	vec3_t o;
	int i;
	self->nextthink = 0;
	if ( !car || !car->inuse || !car->client || car->client->ps.stats[STAT_HEALTH] <= 0 ) return;
	VectorCopy( car->client->ps.origin, o );
	for ( i = 0; i < 3; i++ ) {
		if ( o[i] < self->r.absmin[i] || o[i] > self->r.absmax[i] ) return;
	}
	if ( G_Tutorial_Kmh( car ) > self->tutorialMax ) self->tutorialSince = level.time;
	if ( level.time - self->tutorialSince >= self->wait * 1000.0f ) {
		self->touch = NULL;
		G_UseTargets( self, car );
		return;
	}
	self->nextthink = level.time + FRAMETIME;
}

void SP_trigger_tutorial( gentity_t *ent ) {
	G_SpawnFloat( "minspeed", "0", &ent->tutorialMin );
	G_SpawnFloat( "maxspeed", "10", &ent->tutorialMax );
	G_SpawnFloat( "wait", "0.5", &ent->wait );
	InitTrigger( ent );
	ent->touch = Touch_TriggerTutorial;
	ent->think = Think_TriggerTutorialStop;
	trap_LinkEntity( ent );
}
