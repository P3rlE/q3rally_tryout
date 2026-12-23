/*
===========================================================================
Hot Potato (GT_HOTPOTATO)

One car carries a bomb. It gets rid of it only by ramming another car; the
fuse goes on burning across a pass. When it runs out the carrier blows up and
is out, the others score a point, and after a short pause the next bomb goes
to a random survivor. The last car left wins.

The fuse of a bomb: g_hotPotatoFusePerCar seconds for every car alive when it
is handed out, but never less than g_hotPotatoMinFuse (5 s and 20 s: eight
cars give 40 s, four and fewer 20 s, so the last duels stay fair).

Everything around the bomb is shared with Derby and Last Car Standing
(BG_GametypeIsLastStanding): the race start, the survival ranking, the cars
that are out spectate. Cars take no damage but from the bomb and the map, and
without g_hotPotatoWeapons only turbo pickups stay on the map.

The state goes to the clients in CS_HOTPOTATO: "carrier fuseEnd round
fuseLength", the carrier -1 while no bomb is out (cg_hotpotato.c draws it).
===========================================================================
*/

#include "g_local.h"

#define HOTPOTATO_FIRST_BOMB		3000	/* after the start */
#define HOTPOTATO_ROUND_PAUSE		4000	/* after a blast */
#define HOTPOTATO_PASS_SPEED		25.0f	/* velocity change of a ram that passes the bomb (a touch: under 10) */
#define HOTPOTATO_PASS_BACK			2000	/* the new carrier can't hand it straight back */

static qboolean G_HotPotato_Alive( int clientNum ) {
	gentity_t *ent;
	gclient_t *cl;

	if ( clientNum < 0 || clientNum >= level.maxclients )
		return qfalse;
	ent = &g_entities[clientNum];
	cl = &level.clients[clientNum];
	return ( ent->inuse && cl->pers.connected == CON_CONNECTED &&
		cl->sess.sessionTeam != TEAM_SPECTATOR && !isRaceObserver( clientNum ) &&
		cl->ps.stats[STAT_HEALTH] > 0 && cl->ps.pm_type != PM_DEAD ) ? qtrue : qfalse;
}

static int G_HotPotato_AliveList( int *list ) {
	int i, count = 0;

	for ( i = 0; i < level.maxclients; i++ ) {
		if ( G_HotPotato_Alive( i ) ) {
			if ( list ) list[count] = i;
			count++;
		}
	}
	return count;
}

/* seconds of fuse for a bomb handed out with this many cars alive */
int G_HotPotato_FuseSeconds( int alive ) {
	int perCar = g_hotPotatoFusePerCar.integer > 0 ? g_hotPotatoFusePerCar.integer : 5;
	int minimum = g_hotPotatoMinFuse.integer > 0 ? g_hotPotatoMinFuse.integer : 20;
	int fuse = perCar * alive;
	return fuse < minimum ? minimum : fuse;
}

static void G_HotPotato_SendState( void ) {
	trap_SetConfigstring( CS_HOTPOTATO, va( "%i %i %i %i", level.potatoCarrier,
		level.potatoCarrier >= 0 ? level.potatoFuseEnd : 0, level.potatoRound, level.potatoFuseLength ) );
}

static void G_HotPotato_Give( int clientNum, int from ) {
	level.potatoCarrier = clientNum;
	level.potatoLastGiver = from;
	level.potatoPassTime = level.time;
	G_HotPotato_SendState();
}

/* G_InitGame, and whenever a match starts again */
void G_HotPotato_Init( void ) {
	level.potatoCarrier = -1;
	level.potatoLastGiver = -1;
	level.potatoFuseEnd = 0;
	level.potatoNextBomb = 0;
	level.potatoRound = 0;
	level.potatoStarted = qfalse;
	if ( g_gametype.integer == GT_HOTPOTATO )
		G_HotPotato_SendState();
}

static void G_HotPotato_Explode( void ) {
	gentity_t *carrier = &g_entities[level.potatoCarrier];
	int list[MAX_CLIENTS], count, i;

	/* the bomb is gone before anything else happens: AddScore and G_Damage
	 * run CheckExitRules, which comes back here */
	level.potatoCarrier = -1;
	level.potatoNextBomb = level.time + HOTPOTATO_ROUND_PAUSE;
	G_HotPotato_SendState();

	/* the others survived this bomb */
	count = G_HotPotato_AliveList( list );
	for ( i = 0; i < count; i++ ) {
		if ( list[i] != carrier->s.number )
			AddScore( &g_entities[list[i]], g_entities[list[i]].r.currentOrigin, 1 );
	}

	G_TempEntity( carrier->client->ps.origin, EV_EXPLOSION );
	G_Damage( carrier, carrier, carrier, NULL, carrier->client->ps.origin, 100000,
		DAMAGE_NO_PROTECTION, MOD_HOTPOTATO );
}

/* CheckExitRules while the match runs: hands out bombs and blows them up */
void G_HotPotato_Frame( void ) {
	int list[MAX_CLIENTS], count;

	if ( g_gametype.integer != GT_HOTPOTATO || !level.startRaceTime || level.finishRaceTime )
		return;
	if ( !level.potatoStarted ) {
		level.potatoStarted = qtrue;
		level.potatoCarrier = -1;
		level.potatoRound = 0;
		level.potatoNextBomb = level.startRaceTime + HOTPOTATO_FIRST_BOMB;
		G_HotPotato_SendState();
	}

	/* the carrier left, fell off the map or was put to spectate */
	if ( level.potatoCarrier >= 0 && !G_HotPotato_Alive( level.potatoCarrier ) ) {
		level.potatoCarrier = -1;
		level.potatoNextBomb = level.time + HOTPOTATO_ROUND_PAUSE;
		G_HotPotato_SendState();
	}

	if ( level.potatoCarrier >= 0 ) {
		if ( level.time >= level.potatoFuseEnd )
			G_HotPotato_Explode();
		return;
	}

	count = G_HotPotato_AliveList( list );
	if ( count < 2 || !level.potatoNextBomb || level.time < level.potatoNextBomb )
		return;

	level.potatoRound++;
	level.potatoNextBomb = 0;
	level.potatoFuseLength = G_HotPotato_FuseSeconds( count ) * 1000;
	level.potatoFuseEnd = level.time + level.potatoFuseLength;
	G_HotPotato_Give( list[rand() % count], -1 );
	trap_SendServerCommand( -1, va( "print \"Bomb %i: %s has it, %i seconds.\n\"", level.potatoRound,
		level.clients[level.potatoCarrier].pers.netname, G_HotPotato_FuseSeconds( count ) ) );
}

/* ClientThink, after Pmove: a hard enough hit between the carrier and another
 * car hands the bomb on, whoever rammed whom */
void G_HotPotato_VehicleContact( gentity_t *self, const vehicleCollisionContact_t *contact ) {
	gentity_t *other;
	int carrier, taker;
	float mass;

	if ( g_gametype.integer != GT_HOTPOTATO || level.potatoCarrier < 0 || level.finishRaceTime ||
		!self || !self->client || !contact || !contact->valid ||
		contact->otherEnt < 0 || contact->otherEnt >= MAX_CLIENTS ||
		contact->normalImpulse <= 0.0f || contact->normalImpulse >= 1.0e9f )
		return;
	other = &g_entities[contact->otherEnt];
	carrier = level.potatoCarrier;
	if ( self->s.number == carrier )
		taker = other->s.number;
	else if ( other->s.number == carrier )
		taker = self->s.number;
	else
		return;
	if ( !G_HotPotato_Alive( carrier ) || !G_HotPotato_Alive( taker ) )
		return;
	if ( taker == level.potatoLastGiver && level.time - level.potatoPassTime < HOTPOTATO_PASS_BACK )
		return;

	/* the lighter car's change of speed: a touch is no ram */
	mass = self->client->car.sBody.mass;
	if ( other->client && other->client->car.sBody.mass > 0.0f &&
		( mass <= 0.0f || other->client->car.sBody.mass < mass ) )
		mass = other->client->car.sBody.mass;
	if ( mass <= 0.0f || contact->normalImpulse / mass < HOTPOTATO_PASS_SPEED )
		return;

	level.clients[carrier].potatoPasses++;
	G_Profile_RecordHotPotatoPass( &level.clients[carrier] );
	G_HotPotato_Give( taker, carrier );
}

/* cars take damage only from the bomb and the map */
qboolean G_HotPotato_BlockDamage( gentity_t *targ, int mod ) {
	if ( g_gametype.integer != GT_HOTPOTATO || !targ || !targ->client )
		return qfalse;
	switch ( mod ) {
	case MOD_HOTPOTATO:
	case MOD_TRIGGER_HURT:
	case MOD_LAVA:
	case MOD_SLIME:
	case MOD_WATER:
	case MOD_CRUSH:
	case MOD_SUICIDE:
	case MOD_TELEFRAG:
	case MOD_HIGH_FORCES:	/* the physics' way out of an impossible state */
	case MOD_UPSIDEDOWN:	/* a car on its roof is out, as in the other modes */
		return qfalse;
	default:
		return g_hotPotatoWeapons.integer ? ( mod == MOD_VEHICLE_COLLISION || mod == MOD_WORLD_COLLISION ||
			mod == MOD_FALLING ) : qtrue;
	}
}

/* without g_hotPotatoWeapons only turbo pickups stay on the map */
qboolean G_HotPotato_ItemDisabled( gitem_t *item ) {
	if ( g_gametype.integer != GT_HOTPOTATO || g_hotPotatoWeapons.integer || !item )
		return qfalse;
	if ( item->giType == IT_POWERUP && item->giTag == PW_TURBO )
		return qfalse;
	if ( item->giType == IT_HOLDABLE && item->giTag == HI_TURBO )
		return qfalse;
	return qtrue;
}

void G_HotPotato_ClientSpawn( gentity_t *ent ) {
	if ( g_gametype.integer != GT_HOTPOTATO || !ent || !ent->client || g_hotPotatoWeapons.integer )
		return;
	ent->client->ps.stats[STAT_WEAPONS] = 0;
	ent->client->ps.weapon = WP_NONE;
}
