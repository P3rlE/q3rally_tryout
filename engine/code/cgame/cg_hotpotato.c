/*
===========================================================================
Hot Potato (GT_HOTPOTATO), the client side: g_hotpotato.c sends
CS_HOTPOTATO "carrier fuseEnd round fuseLength".

- a toast for every new bomb and every pass;
- the fuse at the top of the screen, big and red for the carrier;
- brackets round the carrier for the others, a bomb with a burning fuse and
  a red pulse over its car for everyone;
- a tick each second, faster in the last five; an alarm when you get it.
===========================================================================
*/

#include "cg_local.h"

#define POTATO_TICK_FAST	5000	/* the last seconds tick twice as often */
#define POTATO_SCALE		1.4f	/* the model is 18 units across */
#define POTATO_HEIGHT		46.0f	/* over the car's origin: clear of roofs and spoilers */
#define POTATO_SET4( v, a, b, c, d )	( (v)[0] = (a), (v)[1] = (b), (v)[2] = (c), (v)[3] = (d) )

static struct {
	int		carrier;		/* -1: no bomb out */
	int		fuseEnd;		/* server time it goes off */
	int		round;
	int		length;			/* msec the bomb had when handed out */
	int		gotTime;		/* cg.time the carrier changed, for the flash */
	int		nextTick;		/* cg.time of the next tick */
} potato = { -1, 0, 0, 0, 0, 0 };

int CG_HotPotato_Carrier( void ) {
	return cgs.gametype == GT_HOTPOTATO ? potato.carrier : -1;
}

/* seconds left on the fuse, 0 with no bomb out */
int CG_HotPotato_FuseMsec( void ) {
	if ( cgs.gametype != GT_HOTPOTATO || potato.carrier < 0 )
		return 0;
	return potato.fuseEnd > cg.time ? potato.fuseEnd - cg.time : 0;
}

static const char *CG_HotPotato_Name( int client ) {
	static char name[2][40];
	static int which;

	which ^= 1;
	if ( client < 0 || client >= MAX_CLIENTS || !cgs.clientinfo[client].infoValid )
		Q_strncpyz( name[which], "Someone", sizeof( name[0] ) );
	else
		Q_strncpyz( name[which], cgs.clientinfo[client].name, sizeof( name[0] ) );
	Q_CleanStr( name[which] );
	return name[which];
}

void CG_ParseHotPotatoStatus( void ) {
	int carrier = -1, fuseEnd = 0, round = 0, length = 0, me, old;
	const char *status = CG_ConfigString( CS_HOTPOTATO );

	/* the QVM's sscanf (bg_lib.c) does not count its fields: test the
	 * string, not the result */
	if ( status && status[0] )
		sscanf( status, "%i %i %i %i", &carrier, &fuseEnd, &round, &length );
	if ( carrier < -1 || carrier >= MAX_CLIENTS )
		carrier = -1;
	old = potato.carrier;
	potato.fuseEnd = fuseEnd;
	potato.round = round;
	potato.length = length;
	if ( carrier == old )
		return;
	potato.carrier = carrier;
	potato.gotTime = cg.time;
	potato.nextTick = cg.time + 1000;
	if ( carrier < 0 || !cg.snap )
		return;

	me = cg.snap->ps.clientNum;
	if ( carrier == me ) {
		CG_QueueMessageToast( old >= 0 ? va( "You have the bomb!\nFrom %s \xb7 ram someone", CG_HotPotato_Name( old ) ) :
			va( "You have the bomb!\nBomb %d \xb7 ram someone", round ) );
		trap_S_StartLocalSound( cgs.media.potatoAlarmSound, CHAN_ANNOUNCER );
	} else if ( old == me ) {
		CG_QueueMessageToast( va( "Bomb passed\nTo %s", CG_HotPotato_Name( carrier ) ) );
	} else if ( old >= 0 ) {
		CG_QueueMessageToast( va( "%s has the bomb\nFrom %s", CG_HotPotato_Name( carrier ), CG_HotPotato_Name( old ) ) );
	} else {
		CG_QueueMessageToast( va( "%s has the bomb\nBomb %d \xb7 %d seconds", CG_HotPotato_Name( carrier ), round,
			( fuseEnd - cg.time + 500 ) / 1000 ) );
	}
}

/* the ticking: once a second, twice in the last five */
void CG_HotPotato_Frame( void ) {
	int left = CG_HotPotato_FuseMsec();

	if ( !left || !cg.snap || cg.snap->ps.pm_type == PM_INTERMISSION )
		return;
	if ( cg.time < potato.nextTick )
		return;
	potato.nextTick = cg.time + ( left <= POTATO_TICK_FAST ? 500 : 1000 );
	/* the carrier hears every tick; the others only the last seconds */
	if ( potato.carrier == cg.snap->ps.clientNum || left <= POTATO_TICK_FAST )
		trap_S_StartLocalSound( cgs.media.potatoTickSound, CHAN_LOCAL_SOUND );
}

/* the bomb over the carrier's car: black, with a burning fuse, and a red
 * glow that pulses faster as the fuse runs down */
void CG_HotPotato_AddSceneEffects( void ) {
	centity_t *cent;
	refEntity_t bomb, glow;
	vec3_t angles, top;
	int left = CG_HotPotato_FuseMsec();
	float pulse, rate;

	if ( !left || potato.carrier < 0 )
		return;
	/* the car you drive or follow is not in the snapshot's entities */
	cent = cg.snap && potato.carrier == cg.snap->ps.clientNum ? &cg.predictedPlayerEntity : &cg_entities[potato.carrier];
	if ( cent != &cg.predictedPlayerEntity && !cent->currentValid )
		return;
	if ( cent->currentState.eFlags & EF_DEAD )
		return;

	VectorCopy( cent->lerpOrigin, top );
	top[2] += POTATO_HEIGHT;
	rate = left <= POTATO_TICK_FAST ? 4.0f : left <= 10000 ? 2.0f : 1.0f;
	pulse = 0.5f + 0.5f * sin( cg.time * 0.001f * rate * 2.0f * M_PI );

	memset( &bomb, 0, sizeof( bomb ) );
	bomb.hModel = cgs.media.potatoBombModel;
	VectorCopy( top, bomb.origin );
	VectorSet( angles, 0.0f, AngleMod( cg.time * 0.09f ), 0.0f );
	AnglesToAxis( angles, bomb.axis );
	VectorScale( bomb.axis[0], POTATO_SCALE, bomb.axis[0] );
	VectorScale( bomb.axis[1], POTATO_SCALE, bomb.axis[1] );
	VectorScale( bomb.axis[2], POTATO_SCALE, bomb.axis[2] );
	bomb.nonNormalizedAxes = qtrue;
	VectorCopy( bomb.origin, bomb.lightingOrigin );
	bomb.renderfx = RF_MINLIGHT;	/* the chase camera shows it on your own car too */
	trap_R_AddRefEntityToScene( &bomb );

	/* the spark on the end of the fuse (the model's tip: up and to +x) */
	memset( &glow, 0, sizeof( glow ) );
	glow.reType = RT_SPRITE;
	glow.customShader = cgs.media.potatoGlowShader;
	VectorMA( bomb.origin, 13.6f, bomb.axis[2], glow.origin );	/* the axes carry the scale */
	VectorMA( glow.origin, 5.0f, bomb.axis[0], glow.origin );
	glow.radius = ( 4.0f + 2.0f * ( ( cg.time / 50 ) & 1 ) ) * POTATO_SCALE;
	glow.shaderRGBA[0] = 255;
	glow.shaderRGBA[1] = 190;
	glow.shaderRGBA[2] = 80;
	glow.shaderRGBA[3] = 255;
	trap_R_AddRefEntityToScene( &glow );

	/* the warning glow round it */
	glow.radius = ( 18.0f + 12.0f * pulse ) * POTATO_SCALE;
	VectorCopy( bomb.origin, glow.origin );
	glow.shaderRGBA[0] = 255;
	glow.shaderRGBA[1] = (byte)( 40 * pulse );
	glow.shaderRGBA[2] = 20;
	trap_R_AddRefEntityToScene( &glow );
	trap_R_AddLightToScene( bomb.origin, 120.0f + 100.0f * pulse, 1.0f, 0.15f, 0.05f );
}

/* corner brackets round the carrier's car, with its distance */
static void CG_HotPotato_DrawBrackets( const vec4_t color ) {
	centity_t *cent = &cg_entities[potato.carrier];
	vec3_t delta;
	float forward, left, up, focalX, focalY, sx, sy, r, len, dist;

	if ( !cent->currentValid )
		return;
	VectorSubtract( cent->lerpOrigin, cg.refdef.vieworg, delta );
	forward = DotProduct( delta, cg.refdef.viewaxis[0] );
	if ( forward < 1.0f )
		return;
	left = DotProduct( delta, cg.refdef.viewaxis[1] );
	up = DotProduct( delta, cg.refdef.viewaxis[2] );
	focalX = 320.0f / tan( cg.refdef.fov_x * M_PI / 360.0f );
	focalY = 240.0f / tan( cg.refdef.fov_y * M_PI / 360.0f );
	sx = 320.0f - left / forward * focalX;
	sy = 240.0f - up / forward * focalY;
	if ( sx < 24.0f || sx > 616.0f || sy < 24.0f || sy > 456.0f )
		return;
	r = 70.0f / forward * focalX;
	if ( r < 10.0f ) r = 10.0f;
	if ( r > 110.0f ) r = 110.0f;
	len = r * 0.35f;
	CG_FillRect( sx - r, sy - r, len, 2, color );
	CG_FillRect( sx - r, sy - r, 2, len, color );
	CG_FillRect( sx + r - len, sy - r, len, 2, color );
	CG_FillRect( sx + r - 2, sy - r, 2, len, color );
	CG_FillRect( sx - r, sy + r - 2, len, 2, color );
	CG_FillRect( sx - r, sy + r - len, 2, len, color );
	CG_FillRect( sx + r - len, sy + r - 2, len, 2, color );
	CG_FillRect( sx + r - 2, sy + r - len, 2, len, color );
	dist = VectorLength( delta ) / CP_M_2_QU;
	if ( dist > 15.0f )
		CG_DrawIngameString( (int)sx, (int)( sy + r + 4 ), va( "BOMB %im", (int)dist ),
			UI_CENTER | UI_SMALLFONT | UI_DROPSHADOW, 0.7f, color );
}

/* the fuse at the top of the screen */
void CG_HotPotato_Draw2D( void ) {
	static const vec4_t back = { 0.05f, 0.05f, 0.06f, 0.78f };
	vec4_t color, bar;
	int left = CG_HotPotato_FuseMsec(), seconds;
	qboolean mine;
	float w = 200.0f, x = 320.0f - 100.0f, y = 58.0f, share, flash;

	if ( !left || !cg.snap || cg.showScores || cg.snap->ps.pm_type == PM_INTERMISSION || CG_IntroCam_IsActive() )
		return;
	mine = potato.carrier == cg.snap->ps.clientNum;
	seconds = ( left + 999 ) / 1000;
	share = potato.length > 0 ? (float)left / (float)potato.length : 1.0f;
	if ( share > 1.0f ) share = 1.0f;

	CG_SetScreenPlacement( PLACE_CENTER, PLACE_TOP );
	POTATO_SET4( color, 1.0f, 0.25f, 0.15f, 1.0f );
	if ( !mine )
		CG_HotPotato_DrawBrackets( color );

	/* the carrier's flash when it arrives, then a slow throb; red under five */
	flash = cg.time - potato.gotTime < 600 ? 1.0f - ( cg.time - potato.gotTime ) / 600.0f : 0.0f;
	CG_FillRect( x, y, w, mine ? 44.0f : 30.0f, back );
	if ( mine )
		POTATO_SET4( bar, 1.0f, 0.2f + 0.3f * flash, 0.1f, 0.9f );
	else if ( left <= POTATO_TICK_FAST )
		POTATO_SET4( bar, 1.0f, 0.3f, 0.15f, 0.9f );
	else
		POTATO_SET4( bar, 1.0f, 0.55f, 0.1f, 0.9f );
	/* the fuse burning down */
	CG_FillRect( x, y + ( mine ? 40.0f : 26.0f ), w * share, 4.0f, bar );
	if ( mine ) {
		CG_DrawIngameString( 320, (int)y + 4, "YOU HAVE THE BOMB", UI_CENTER | UI_SMALLFONT | UI_DROPSHADOW, 1.0f, bar );
		CG_DrawIngameString( 320, (int)y + 20, va( "%d", seconds ), UI_CENTER | UI_SMALLFONT | UI_DROPSHADOW, 1.0f,
			colorWhite );
	} else {
		CG_DrawIngameString( 320, (int)y + 7, va( "%s \xb7 %d", CG_HotPotato_Name( potato.carrier ), seconds ),
			UI_CENTER | UI_SMALLFONT | UI_DROPSHADOW, 0.9f, colorWhite );
	}
	CG_PopScreenPlacement();
}
