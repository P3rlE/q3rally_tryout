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
tests what the player did (a speed, stopping in a box, the lights). When a
station is done the car stands still and a card sums it up; fire goes on, to
the start of the next station ("tutnext"). The finish does not end the
match: it shows the end card with the time (without the time on the cards),
and the player goes back to the menu or drives on. No bots, no ladder, no
time limit.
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
#define TUT_SF_TURBO	4	/* drive through with NOS active */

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

/* the clock starts at the start line, once */
void G_Tutorial_StartLine( gentity_t *player ) {
	if ( level.tutorial && player->client && !player->client->pers.tutorialStart ) {
		player->client->pers.tutorialStart = level.time;
	}
}

/* ClientSpawn: after a station's card, at the next station's start */
qboolean G_Tutorial_SpawnSpot( gentity_t *player, vec3_t origin, vec3_t angles ) {
	gentity_t *spot;
	if ( !level.tutorial || !player->client || player->client->pers.tutorialSpot <= 0 ) return qfalse;
	spot = &g_entities[player->client->pers.tutorialSpot];
	if ( !spot->inuse ) return qfalse;
	VectorCopy( spot->s.origin, origin );
	VectorCopy( spot->s.angles, angles );
	return qtrue;
}

/*
================
G_Tutorial_Next

"tutnext": the player read a station's card. The clock goes on without the
time the card was up; the car starts at the next station (the card's "spot")
or where it stands; the card's targets fire (the next station's card).
================
*/
/* the HUD's clock: from the start line, as if the cards had not been up */
static void G_Tutorial_Clock( gentity_t *player ) {
	clientPersistant_t *pers = &player->client->pers;
	if ( !pers->tutorialStart ) return;
	player->client->lapStartTime = pers->tutorialStart + pers->tutorialPausedMs;
	trap_SendServerCommand( -1, va( "raceLapStart %i %i", player->s.clientNum, player->client->lapStartTime ) );
}

/* the car starts at a card's "spot" (a target_position), keeping what the
 * player picked up: the guns, their ammo, the nitro */
static void G_Tutorial_Place( gentity_t *player, gentity_t *card ) {
	clientPersistant_t *pers = &player->client->pers;
	gclient_t *cl = player->client;
	gentity_t *spot;
	int weapons, weapon, ammo[MAX_WEAPONS], turbo, i;
	if ( !card || !card->inuse || !card->tutorialSpotName || !card->tutorialSpotName[0] ) return;
	spot = G_Find( NULL, FOFS( targetname ), card->tutorialSpotName );
	if ( !spot ) return;
	weapons = cl->ps.stats[STAT_WEAPONS];
	weapon = cl->ps.weapon;
	turbo = cl->ps.powerups[PW_TURBO];
	if ( turbo > level.time ) turbo -= level.time;
	else if ( turbo < 0 ) turbo = -turbo;
	else turbo = 0;
	for ( i = 0; i < MAX_WEAPONS; i++ ) ammo[i] = cl->ps.ammo[i];
	pers->tutorialSpot = spot - g_entities;
	ClientSpawn( player );
	pers->tutorialSpot = 0;
	cl->ps.stats[STAT_WEAPONS] |= weapons;
	for ( i = 0; i < MAX_WEAPONS; i++ ) if ( ammo[i] > cl->ps.ammo[i] ) cl->ps.ammo[i] = ammo[i];
	if ( weapon != WP_NONE && ( cl->ps.stats[STAT_WEAPONS] & ( 1 << weapon ) ) ) cl->ps.weapon = weapon;
	if ( turbo ) cl->ps.powerups[PW_TURBO] = -turbo;	/* kept, not burning */
	if ( card->tutorialNextCheckpoint > 0 ) {
		/* from here the next gate is this one */
		player->number = card->tutorialNextCheckpoint;
		cl->ps.stats[STAT_NEXT_CHECKPOINT] = player->number;
	}
	cl->lastCheckpointTime = level.time;
	G_Tutorial_Clock( player );
}

void G_Tutorial_Next( gentity_t *player ) {
	clientPersistant_t *pers;
	gentity_t *done;
	if ( !level.tutorial || !player->client ) return;
	pers = &player->client->pers;
	if ( !pers->tutorialPauseStart ) return;
	pers->tutorialPausedMs += level.time - pers->tutorialPauseStart;
	pers->tutorialPauseStart = 0;
	done = pers->tutorialDone > 0 ? &g_entities[pers->tutorialDone] : NULL;
	pers->tutorialDone = 0;
	G_Tutorial_Place( player, done );
	G_Tutorial_Clock( player );
	if ( done && done->inuse ) G_UseTargets( done, player );
}

/* "tutgoto <card>" (cheats): as if that station's done card was read: the car
 * starts at its spot and its targets fire; to try a station on its own */
void G_Tutorial_Goto( gentity_t *player, const char *name ) {
	gentity_t *card = G_Find( NULL, FOFS( targetname ), name );
	if ( !level.tutorial || !player->client || !card || Q_stricmp( card->classname, "target_tutorial" ) ) {
		trap_SendServerCommand( player - g_entities, "print \"tutgoto: no such tutorial card\n\"" );
		return;
	}
	player->client->pers.tutorialPauseStart = 0;
	G_Tutorial_Place( player, card );
	G_UseTargets( card, player );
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
	/* from the start line, without the time the station's cards were up */
	ms = player->client->pers.tutorialStart ? level.time - player->client->pers.tutorialStart - player->client->pers.tutorialPausedMs : 0;
	G_Tutorial_Send( player, TUT_COMPLETE, level.tutorialStations, ms, 0, "Tutorial complete",
		finish->tutorialText ? finish->tutorialText :
		"You know the basics: driving, nitro, weapons, checkpoints. Pick a mode and a track in the main menu, "
		"or drive the tutorial again any time.", "", "" );
	G_UseTargets( finish, player );
	return qtrue;
}

/*QUAKED target_tutorial (0 .7 .7) (-8 -8 -8) (8 8 8) DONE RETRY HIDE
Shows a station's card in the tutorial's HUD to the player who fired it.
DONE: the station is done: the car stands still, a card in the middle sums it up ("text": what was
learned, lines split by |; "status": what is next); fire goes on: the car starts at "spot" (a
target_position; "checkpoint": the gate that comes next from there) and the targets fire.
"station"	which station of the map's tutorialStations (1 ..)
"title"		the card's title ("Handbrake")
"text"		what to do; keys by their binding in braces: "Hold {+button14} ..."; a failed speed
			trap's {speed} and the {need}ed one show in the player's unit
"what"		with "count": what is counted ("Barrels", "Gates"); each func_breakable or trigger_tutorial that fires
			this counts one, the last one fires the targets
"count"		how many
"status"	a small line under the text ("Back to the start of the straight"); DONE: what is next
"spot"		DONE: where the car starts after the card (a target_position's targetname);
		RETRY: where it starts again at once (the station's start)
"checkpoint"	DONE, RETRY: the number of the gate that comes next from the spot
RETRY: it failed (the label says "Try again")
HIDE: the card goes away
*/
static void Use_TargetTutorial( gentity_t *self, gentity_t *other, gentity_t *activator ) {
	int state;
	if ( !activator || !activator->client || !level.tutorial ) return;

	/* a barrel broke or the car passed a trigger_tutorial (a gate of cones): one more */
	if ( self->count > 0 && other && other->classname &&
	     ( !Q_stricmp( other->classname, "func_breakable" ) || !Q_stricmp( other->classname, "trigger_tutorial" ) ) ) {
		if ( self->tutorialGot >= self->count ) return;
		self->tutorialGot++;
		G_Tutorial_Send( activator, TUT_ACTIVE, self->tutorialStation, self->tutorialGot, self->count,
			self->tutorialTitle, self->tutorialText, self->tutorialWhat, self->tutorialStatus );
		if ( self->tutorialGot >= self->count ) G_UseTargets( self, activator );
		return;
	}

	state = ( self->spawnflags & TUT_SF_HIDE ) ? TUT_HIDE : ( self->spawnflags & TUT_SF_DONE ) ? TUT_DONE :
	        ( self->spawnflags & TUT_SF_RETRY ) ? TUT_RETRY : TUT_ACTIVE;
	if ( state == TUT_DONE ) {
		/* the car stands still until the player read it (G_Tutorial_Next) */
		if ( activator->client->pers.tutorialPauseStart ) return;
		activator->client->pers.tutorialPauseStart = level.time;
		activator->client->pers.tutorialDone = self - g_entities;
	}
	G_Tutorial_Send( activator, state, self->tutorialStation, self->tutorialGot, self->count,
		self->tutorialTitle, self->tutorialText, self->tutorialWhat, self->tutorialStatus );
	/* try again: with a spot, back to the station's start */
	if ( state == TUT_RETRY ) G_Tutorial_Place( activator, self );
	if ( state != TUT_ACTIVE && state != TUT_DONE ) G_UseTargets( self, activator );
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
	ent->tutorialSpotName = G_Tutorial_Key( "spot" );
	G_SpawnInt( "checkpoint", "0", &ent->tutorialNextCheckpoint );
	ent->tutorialGot = 0;
	ent->use = Use_TargetTutorial;
}

/*QUAKED trigger_tutorial (.5 .5 .5) ? STOP LIGHTS TURBO
Tests what the player did, in the tutorial, and fires "target" when it worked
(once), "target2" when it did not (at most every two seconds).
"minspeed"	km/h the car needs when it drives in (a speed trap)
STOP: the car has to stop in it: at most "maxspeed" km/h (default 10) for "wait" seconds (default 0.5)
LIGHTS: the headlights have to be on
TURBO: NOS has to be active at the gate (in addition to "minspeed")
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
	} else if ( self->tutorialMin > 0.0f || ( self->spawnflags & TUT_SF_TURBO ) ) {
		/* the speed when it drives in: one verdict a pass */
		if ( self->tutorialSince && level.time - self->tutorialSince < 1000 ) {
			self->tutorialSince = level.time;
			return;
		}
		self->tutorialSince = level.time;
		if ( kmh < self->tutorialMin ||
		     ( ( self->spawnflags & TUT_SF_TURBO ) && other->client->ps.powerups[PW_TURBO] <= level.time ) ) {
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
