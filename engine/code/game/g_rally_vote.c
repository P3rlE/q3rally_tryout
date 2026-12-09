/*
===========================================================================
Copyright (C) 2026 Q3Rally Team

This file is part of q3rally source code.

q3rally source code is free software; you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2 of the License,
or (at your option) any later version.

q3rally source code is distributed in the hope that it will be
useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with q3rally; if not, write to the Free Software
Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA  02110-1301  USA
===========================================================================
*/

/*
 * callvote
 *
 * Players vote on what the server admin allows (g_voteAllow): restarting
 * the map, the next map, a map (optionally in another mode), the mode on
 * the current map, kicking a player and the limits that apply to the
 * running mode. Maps and modes are checked against the "type" line of the
 * map's .arena file, so a vote can never load a map in a mode it has no
 * layout for; maps marked testmap are never offered. g_voteMaps narrows
 * the votable maps to a list.
 */

#include "g_local.h"

typedef enum {
	VOTE_RESTART,
	VOTE_NEXTMAP,
	VOTE_MAP,
	VOTE_MODE,
	VOTE_KICK,
	VOTE_TIMELIMIT,
	VOTE_FRAGLIMIT,
	VOTE_LAPLIMIT,
	VOTE_CAPTURELIMIT,
	VOTE_NUM_KINDS
} voteKind_t;

typedef struct {
	const char	*name;		/* the word in g_voteAllow */
	const char	*alias;		/* the old Quake III spelling, still accepted */
	const char	*usage;
} voteOption_t;

static const voteOption_t voteOptions[VOTE_NUM_KINDS] = {
	{ "restart",		"map_restart",	"restart" },
	{ "nextmap",		NULL,			"nextmap" },
	{ "map",			NULL,			"map <map> [mode]" },
	{ "mode",			"g_gametype",	"mode <mode>" },
	{ "kick",			"clientkick",	"kick <player>" },
	{ "timelimit",		NULL,			"timelimit <minutes>" },
	{ "fraglimit",		NULL,			"fraglimit <frags>" },
	{ "laplimit",		NULL,			"laplimit <laps>" },
	{ "capturelimit",	NULL,			"capturelimit <score>" },
};

/* short names players type for a mode; the arena "type" line uses
   "q3r_" + the same name */
typedef struct {
	int			gametype;
	const char	*name;
} voteMode_t;

static const voteMode_t voteModes[] = {
	{ GT_RACING,			"racing" },
	{ GT_RACING_DM,			"racing_dm" },
	{ GT_SPRINT,			"sprint" },
	{ GT_GHOST,				"ghost" },
	{ GT_DRAG,				"drag" },
	{ GT_DERBY,				"derby" },
	{ GT_LCS,				"lcs" },
	{ GT_ELIMINATION,		"elimination" },
	{ GT_DEATHMATCH,		"dm" },
	{ GT_TEAM,				"team_dm" },
	{ GT_TEAM_RACING,		"team_racing" },
	{ GT_TEAM_RACING_DM,	"team_racing_dm" },
	{ GT_CTF,				"ctf" },
	{ GT_CTF4,				"ctf4" },
	{ GT_DOMINATION,		"dom" },
	{ GT_KOTH,				"koth" },
	{ GT_AUTOBALL,			"autoball" },
};
#define NUM_VOTE_MODES ( sizeof( voteModes ) / sizeof( voteModes[0] ) )

static void Vote_Print( gentity_t *ent, const char *text ) {
	trap_SendServerCommand( ent - g_entities, va( "print \"%s\n\"", text ) );
}

static const char *Vote_ModeName( int gametype ) {
	int i;

	for ( i = 0; i < NUM_VOTE_MODES; i++ ) {
		if ( voteModes[i].gametype == gametype ) {
			return voteModes[i].name;
		}
	}
	return NULL;
}

/* a mode by short name, display name or number; -1 if none */
static int Vote_ParseMode( const char *s ) {
	int i;

	if ( !s[0] ) {
		return -1;
	}
	for ( i = 0; i < NUM_VOTE_MODES; i++ ) {
		if ( !Q_stricmp( s, voteModes[i].name ) ||
			!Q_stricmp( s, BG_GametypeDisplayName( voteModes[i].gametype ) ) ) {
			return voteModes[i].gametype;
		}
	}
	if ( s[0] >= '0' && s[0] <= '9' ) {
		int n = atoi( s );
		for ( i = 0; i < NUM_VOTE_MODES; i++ ) {
			if ( voteModes[i].gametype == n ) {
				return n;
			}
		}
	}
	return -1;
}

static qboolean Vote_ListHas( const char *list, const char *word ) {
	char	*p = (char *)list;
	char	*tok;

	for ( tok = COM_Parse( &p ); tok[0]; tok = COM_Parse( &p ) ) {
		if ( !Q_stricmp( tok, word ) ) {
			return qtrue;
		}
	}
	return qfalse;
}

static qboolean Vote_Allowed( voteKind_t kind ) {
	return Vote_ListHas( g_voteAllow.string, voteOptions[kind].name );
}

/* whether the arena lists the mode; Ghost Race runs on lap and sprint tracks */
qboolean G_ArenaHasGametype( const char *info, int gametype ) {
	const char	*type;
	const char	*name;

	if ( !info ) {
		return qfalse;
	}
	type = Info_ValueForKey( info, "type" );
	if ( gametype == GT_GHOST ) {
		return ( Vote_ListHas( type, "q3r_racing" ) || Vote_ListHas( type, "q3r_sprint" ) ) ? qtrue : qfalse;
	}
	name = Vote_ModeName( gametype );
	return ( name && Vote_ListHas( type, va( "q3r_%s", name ) ) ) ? qtrue : qfalse;
}

/* a map players may vote for: it exists, has an arena that is not a test
   map, and is in g_voteMaps when the admin set one */
static const char *Vote_MapInfo( const char *map ) {
	const char		*info;
	fileHandle_t	f;
	int				len;

	if ( g_voteMaps.string[0] && !Vote_ListHas( g_voteMaps.string, map ) ) {
		return NULL;
	}
	info = G_GetArenaInfoForMap( map );
	if ( !info || atoi( Info_ValueForKey( info, "testmap" ) ) ) {
		return NULL;
	}
	len = trap_FS_FOpenFile( va( "maps/%s.bsp", map ), &f, FS_READ );
	if ( len <= 0 ) {
		return NULL;
	}
	trap_FS_FCloseFile( f );
	return info;
}

/* copied: Info_ValueForKey reuses two buffers that the arena lookups overwrite */
static const char *Vote_MapTitle( const char *info, const char *map ) {
	static char	title[MAX_QPATH];

	Q_strncpyz( title, info ? Info_ValueForKey( info, "longname" ) : "", sizeof( title ) );
	if ( !title[0] ) {
		Q_strncpyz( title, map, sizeof( title ) );
	}
	return title;
}

/* the modes a map has, as short names */
static const char *Vote_MapModes( const char *info ) {
	static char	list[256];
	int			i;

	list[0] = 0;
	for ( i = 0; i < NUM_VOTE_MODES; i++ ) {
		if ( G_ArenaHasGametype( info, voteModes[i].gametype ) ) {
			Q_strcat( list, sizeof( list ), va( "%s%s", list[0] ? ", " : "", voteModes[i].name ) );
		}
	}
	return list;
}

/* the maps a player may vote for in a mode, for the help text */
static void Vote_PrintMaps( gentity_t *ent, int gametype ) {
	char		line[1000];
	char		map[MAX_QPATH];
	const char	*info;
	int			i, n = 0;

	line[0] = 0;
	for ( i = 0; i < G_NumArenas(); i++ ) {
		info = G_GetArenaInfoByNumber( i );
		Q_strncpyz( map, Info_ValueForKey( info, "map" ), sizeof( map ) );
		if ( !Vote_MapInfo( map ) || !G_ArenaHasGametype( info, gametype ) ) {
			continue;
		}
		if ( strlen( line ) + strlen( map ) + 3 >= sizeof( line ) ) {
			break;
		}
		Q_strcat( line, sizeof( line ), va( "%s%s", n++ ? ", " : "", map ) );
	}
	Vote_Print( ent, va( "Maps for %s: %s", BG_GametypeDisplayName( gametype ), n ? line : "none" ) );
}

static void Vote_PrintUsage( gentity_t *ent ) {
	char	line[512];
	int		i;

	line[0] = 0;
	for ( i = 0; i < VOTE_NUM_KINDS; i++ ) {
		if ( Vote_Allowed( i ) ) {
			Q_strcat( line, sizeof( line ), va( "\n  callvote %s", voteOptions[i].usage ) );
		}
	}
	Vote_Print( ent, line[0] ? va( "Votes on this server:%s\nThen everyone answers with: vote yes / vote no", line )
		: "This server allows no votes." );
}

/* the limit a mode uses and the range players may vote for; qfalse if the
   mode does not use it */
static qboolean Vote_LimitRange( voteKind_t kind, int gametype, int *min, int *max ) {
	switch ( kind ) {
	case VOTE_TIMELIMIT:
		*min = 5; *max = 60;
		return qtrue;
	case VOTE_FRAGLIMIT:
		*min = 5; *max = 100;
		return ( gametype == GT_DEATHMATCH || gametype == GT_TEAM ) ? qtrue : qfalse;
	case VOTE_LAPLIMIT:
		*min = 1; *max = 20;
		return ( gametype == GT_RACING || gametype == GT_RACING_DM || gametype == GT_TEAM_RACING ||
			gametype == GT_TEAM_RACING_DM || gametype == GT_GHOST ) ? qtrue : qfalse;
	case VOTE_CAPTURELIMIT:
		if ( gametype == GT_DOMINATION ) {
			*min = 50; *max = 500;	/* points, not captures */
			return qtrue;
		}
		*min = 1; *max = 20;
		return ( gametype == GT_CTF || gametype == GT_CTF4 || gametype == GT_AUTOBALL ) ? qtrue : qfalse;
	default:
		return qfalse;
	}
}

static const char *Vote_LimitTitle( voteKind_t kind ) {
	switch ( kind ) {
	case VOTE_TIMELIMIT:	return "Time limit";
	case VOTE_FRAGLIMIT:	return "Frag limit";
	case VOTE_LAPLIMIT:		return "Laps";
	default:				return "Score limit";
	}
}

/* map change that keeps the server's rotation going afterwards */
static void Vote_SetMapChange( const char *map, int gametype ) {
	char	next[MAX_STRING_CHARS];
	char	mode[32];

	mode[0] = 0;
	if ( gametype != g_gametype.integer ) {
		Com_sprintf( mode, sizeof( mode ), "g_gametype %d ; ", gametype );
	}
	trap_Cvar_VariableStringBuffer( "nextmap", next, sizeof( next ) );
	if ( next[0] ) {
		Com_sprintf( level.voteString, sizeof( level.voteString ), "%smap %s ; set nextmap \"%s\"", mode, map, next );
	} else {
		Com_sprintf( level.voteString, sizeof( level.voteString ), "%smap %s", mode, map );
	}
}

/*
==================
Cmd_CallVote_f
==================
*/
void Cmd_CallVote_f( gentity_t *ent ) {
	char		arg1[MAX_STRING_TOKENS];
	char		arg2[MAX_STRING_TOKENS];
	char		arg3[MAX_STRING_TOKENS];
	char		*c;
	int			i, kind;

	if ( !g_allowVote.integer ) {
		Vote_Print( ent, "Voting not allowed here." );
		return;
	}
	if ( level.voteTime ) {
		Vote_Print( ent, "A vote is already in progress." );
		return;
	}
	if ( ent->client->pers.voteCount >= MAX_VOTE_COUNT ) {
		Vote_Print( ent, "You have called the maximum number of votes." );
		return;
	}
	if ( ent->client->pers.lastVoteTime && g_voteDelay.integer > 0 &&
		level.time - ent->client->pers.lastVoteTime < g_voteDelay.integer * 1000 ) {
		Vote_Print( ent, va( "Wait %i seconds before your next vote.",
			g_voteDelay.integer - ( level.time - ent->client->pers.lastVoteTime ) / 1000 ) );
		return;
	}
	if ( ent->client->sess.sessionTeam == TEAM_SPECTATOR ) {
		Vote_Print( ent, "Not allowed to call a vote as spectator." );
		return;
	}

	trap_Argv( 1, arg1, sizeof( arg1 ) );
	trap_Argv( 2, arg2, sizeof( arg2 ) );
	trap_Argv( 3, arg3, sizeof( arg3 ) );

	if ( !arg1[0] ) {
		Vote_PrintUsage( ent );
		return;
	}

	// no command separators smuggled into the vote
	for ( c = arg2; *c; ++c ) {
		if ( *c == '\n' || *c == '\r' || *c == ';' || *c == '"' ) {
			Vote_Print( ent, "Invalid vote string." );
			return;
		}
	}
	for ( c = arg3; *c; ++c ) {
		if ( *c == '\n' || *c == '\r' || *c == ';' || *c == '"' ) {
			Vote_Print( ent, "Invalid vote string." );
			return;
		}
	}

	for ( kind = 0; kind < VOTE_NUM_KINDS; kind++ ) {
		if ( !Q_stricmp( arg1, voteOptions[kind].name ) ||
			( voteOptions[kind].alias && !Q_stricmp( arg1, voteOptions[kind].alias ) ) ) {
			break;
		}
	}
	if ( kind == VOTE_NUM_KINDS ) {
		Vote_Print( ent, va( "Unknown vote: %s", arg1 ) );
		Vote_PrintUsage( ent );
		return;
	}
	if ( !Vote_Allowed( kind ) ) {
		Vote_Print( ent, va( "This server does not allow votes on %s.", voteOptions[kind].name ) );
		Vote_PrintUsage( ent );
		return;
	}

	// a passed map change or restart is still about to run
	if ( level.voteExecuteTime ) {
		if ( !Q_stricmpn( level.voteString, "map", 3 ) || !Q_stricmpn( level.voteString, "g_gametype", 10 ) ||
			!Q_stricmpn( level.voteString, "vstr", 4 ) ) {
			Vote_Print( ent, "Vote after map change." );
			return;
		}
		level.voteExecuteTime = 0;
		trap_SendConsoleCommand( EXEC_APPEND, va( "%s\n", level.voteString ) );
	}

	switch ( kind ) {
	case VOTE_RESTART:
		Com_sprintf( level.voteString, sizeof( level.voteString ), "map_restart" );
		Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "Restart the map" );
		break;

	case VOTE_NEXTMAP: {
		char next[MAX_STRING_CHARS];

		trap_Cvar_VariableStringBuffer( "nextmap", next, sizeof( next ) );
		if ( !next[0] ) {
			Vote_Print( ent, "This server has no next map." );
			return;
		}
		Com_sprintf( level.voteString, sizeof( level.voteString ), "vstr nextmap" );
		Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "Go to the next map" );
		break;
	}

	case VOTE_MAP: {
		const char	*info;
		int			gametype = g_gametype.integer;

		if ( !arg2[0] ) {
			Vote_Print( ent, "Usage: callvote map <map> [mode]" );
			Vote_PrintMaps( ent, gametype );
			return;
		}
		info = Vote_MapInfo( arg2 );
		if ( !info ) {
			Vote_Print( ent, va( "%s is not a map you can vote for here.", arg2 ) );
			Vote_PrintMaps( ent, gametype );
			return;
		}
		if ( arg3[0] ) {
			if ( !Vote_Allowed( VOTE_MODE ) ) {
				Vote_Print( ent, "This server does not allow votes on the mode." );
				return;
			}
			gametype = Vote_ParseMode( arg3 );
			if ( gametype < 0 ) {
				Vote_Print( ent, va( "Unknown mode: %s", arg3 ) );
				return;
			}
		}
		if ( !G_ArenaHasGametype( info, gametype ) ) {
			Vote_Print( ent, va( "%s has no %s.", Vote_MapTitle( info, arg2 ), BG_GametypeDisplayName( gametype ) ) );
			Vote_Print( ent, va( "Its modes: %s", Vote_MapModes( info ) ) );
			return;
		}
		Q_strncpyz( arg2, Info_ValueForKey( info, "map" ), sizeof( arg2 ) );	/* the arena's spelling */
		Vote_SetMapChange( arg2, gametype );
		if ( gametype != g_gametype.integer ) {
			Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "Map: %s (%s)",
				Vote_MapTitle( info, arg2 ), BG_GametypeDisplayName( gametype ) );
		} else {
			Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "Map: %s",
				Vote_MapTitle( info, arg2 ) );
		}
		break;
	}

	case VOTE_MODE: {
		char		map[MAX_QPATH];
		const char	*info;
		int			gametype;

		trap_Cvar_VariableStringBuffer( "mapname", map, sizeof( map ) );
		info = G_GetArenaInfoForMap( map );
		gametype = Vote_ParseMode( arg2 );
		if ( gametype < 0 ) {
			Vote_Print( ent, arg2[0] ? va( "Unknown mode: %s", arg2 ) : "Usage: callvote mode <mode>" );
			Vote_Print( ent, va( "Modes on this map: %s", Vote_MapModes( info ) ) );
			return;
		}
		if ( gametype == g_gametype.integer ) {
			Vote_Print( ent, va( "%s is already running.", BG_GametypeDisplayName( gametype ) ) );
			return;
		}
		if ( !G_ArenaHasGametype( info, gametype ) ) {
			Vote_Print( ent, va( "This map has no %s. Its modes: %s", BG_GametypeDisplayName( gametype ),
				Vote_MapModes( info ) ) );
			return;
		}
		// the mode needs a fresh map load; the rotation sets its own mode
		// again on the next map
		Vote_SetMapChange( map, gametype );
		Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "Mode: %s (map restarts)",
			BG_GametypeDisplayName( gametype ) );
		break;
	}

	case VOTE_KICK:
		// "kick" takes a name, the old "clientkick" a client number
		i = ClientNumberFromString( ent, arg2, !Q_stricmp( arg1, "clientkick" ), Q_stricmp( arg1, "clientkick" ) != 0 );
		if ( i == -1 ) {
			return;
		}
		if ( level.clients[i].pers.localClient ) {
			Vote_Print( ent, "Cannot kick host player." );
			return;
		}
		if ( &g_entities[i] == ent ) {
			Vote_Print( ent, "Use /disconnect to leave." );
			return;
		}
		Com_sprintf( level.voteString, sizeof( level.voteString ), "clientkick %d", i );
		Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "Kick %s", level.clients[i].pers.netname );
		break;

	default: {	/* the limits */
		int min, max, value;

		if ( !Vote_LimitRange( kind, g_gametype.integer, &min, &max ) ) {
			Vote_Print( ent, va( "%s has no %s.", BG_GametypeDisplayName( g_gametype.integer ), voteOptions[kind].name ) );
			return;
		}
		value = atoi( arg2 );
		if ( !arg2[0] || value < min || value > max ) {
			Vote_Print( ent, va( "Usage: callvote %s <%i-%i>", voteOptions[kind].name, min, max ) );
			return;
		}
		Com_sprintf( level.voteString, sizeof( level.voteString ), "%s %i", voteOptions[kind].name, value );
		Com_sprintf( level.voteDisplayString, sizeof( level.voteDisplayString ), "%s: %i", Vote_LimitTitle( kind ), value );
		break;
	}
	}

	ent->client->pers.voteCount++;
	ent->client->pers.lastVoteTime = level.time;

	trap_SendServerCommand( -1, va( "print \"%s^7 called a vote: %s\n\"", ent->client->pers.netname,
		level.voteDisplayString ) );
	G_LogPrintf( "Vote: %i %s: %s\n", (int)( ent - g_entities ), ent->client->pers.netname, level.voteString );

	// start the voting, the caller automatically votes yes
	level.voteTime = level.time;
	level.voteYes = 1;
	level.voteNo = 0;

	for ( i = 0; i < level.maxclients; i++ ) {
		level.clients[i].ps.eFlags &= ~EF_VOTED;
	}
	ent->client->ps.eFlags |= EF_VOTED;

	trap_SetConfigstring( CS_VOTE_TIME, va( "%i", level.voteTime ) );
	trap_SetConfigstring( CS_VOTE_STRING, level.voteDisplayString );
	trap_SetConfigstring( CS_VOTE_YES, va( "%i", level.voteYes ) );
	trap_SetConfigstring( CS_VOTE_NO, va( "%i", level.voteNo ) );
}
