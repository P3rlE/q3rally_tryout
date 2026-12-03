/*
===========================================================================
Copyright (C) 2026 Q3Rally Team (Per Thormann - q3rally@gmail.com)

This file is part of q3rally source code.

q3rally source code is free software; you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2 of the License,
or (at your option) any later version.
===========================================================================

The driving school's loading screen and briefing (tools/ui_webstyle/hud_design
gen.py: school_loading). A lesson's map (its arena has "lesson") loads under
this screen instead of the map loading screen: the lesson, what it teaches,
the task, the medal marks and the best so far. Once the map is in, the same
screen stays as a menu ("ui_schoolbrief", sent by the cgame) with Start; the
car waits (g_rally_tutorial.c) until Start sends "school_start" to the cgame.
*/

#include "ui_local.h"
#include "ui_rally_maploadlayout.h"

static const vec4_t schoolSurface = { 0x16 / 255.0f, 0x16 / 255.0f, 0x16 / 255.0f, 1.0f };
static const vec4_t schoolLine    = { 0x33 / 255.0f, 0x33 / 255.0f, 0x33 / 255.0f, 1.0f };
static const vec4_t schoolSep     = { 0x37 / 255.0f, 0x37 / 255.0f, 0x37 / 255.0f, 1.0f };
static const vec4_t schoolText    = { 0xdd / 255.0f, 0xdd / 255.0f, 0xdd / 255.0f, 1.0f };
static const vec4_t schoolMedal[4] = {
	{ 0.23f, 0.23f, 0.23f, 1.0f },
	{ 201 / 255.0f, 138 / 255.0f, 82 / 255.0f, 1.0f },	/* bronze */
	{ 201 / 255.0f, 206 / 255.0f, 214 / 255.0f, 1.0f },	/* silver */
	{ 242 / 255.0f, 193 / 255.0f, 78 / 255.0f, 1.0f },	/* gold */
};

static struct {
	menuframework_s	menu;
	wsRect_t		start;
	int				openedAt;
} s_school;

/* the arena of a driving school lesson, NULL: not one */
const char *UI_SchoolArena( const char *map ) {
	const char *info;
	if ( !map || !map[0] ) return NULL;
	info = UI_GetArenaInfoByMap( map );
	if ( !info || atoi( Info_ValueForKey( info, "lesson" ) ) <= 0 ) return NULL;
	return info;
}

/* a medal mark as text, by what the lesson measures (its arena's "medal") */
static void UI_SchoolValue( const char *kind, float v, char *out, int size ) {
	qboolean metric = trap_Cvar_VariableValue( "cg_metricUnits" ) != 0.0f;
	if ( !Q_stricmp( kind, "speed" ) ) {
		if ( metric ) Com_sprintf( out, size, "%d km/h", (int)( v + 0.5f ) );
		else Com_sprintf( out, size, "%d mph", (int)( v * 0.621371f + 0.5f ) );
	} else if ( !Q_stricmp( kind, "stop" ) ) {
		if ( metric ) Com_sprintf( out, size, "%.1f m", v );
		else Com_sprintf( out, size, "%.1f ft", v * 3.28084f );
	} else if ( !Q_stricmp( kind, "place" ) ) {
		Com_sprintf( out, size, "P%d", (int)( v + 0.5f ) );
	} else {
		int ms = (int)( v * 1000.0f + 0.5f );
		Com_sprintf( out, size, "%d:%02d.%d", ms / 60000, ( ms / 1000 ) % 60, ( ms / 100 ) % 10 );
	}
}

static void UI_SchoolMedal( float x, float y, float size, int medal ) {
	static qhandle_t disc, ribbon;
	if ( !disc ) {
		disc = trap_R_RegisterShaderNoMip( "menu/art/hud_medal" );
		ribbon = trap_R_RegisterShaderNoMip( "menu/art/hud_medal_ribbon" );
	}
	trap_R_SetColor( medal > 0 ? wsAccent : schoolLine );
	trap_R_DrawStretchPic( WS_Round( x ), WS_Round( y ), WS_Round( size ), WS_Round( size ), 0, 0, 1, 1, ribbon );
	trap_R_SetColor( schoolMedal[medal] );
	trap_R_DrawStretchPic( WS_Round( x ), WS_Round( y ), WS_Round( size ), WS_Round( size ), 0, 0, 1, 1, disc );
	trap_R_SetColor( NULL );
}

static void UI_SchoolSection( const wsRect_t *box ) {
	float x0 = WS_Round( box->x ), y0 = WS_Round( box->y ), x1 = WS_Round( box->x + box->w ), y1 = WS_Round( box->y + box->h );
	WS_FillRect( x0, y0, x1 - x0, y1 - y0, schoolLine );
	WS_FillRect( x0, y0, x1 - x0, 2, wsAccent );
	WS_FillRect( x0 + 1, y0 + 2, x1 - x0 - 2, y1 - y0 - 3, schoolSurface );
}

/* a label (mono, uppercase) in a colour */
static float UI_SchoolLabel( float x, float y, const char *text, const float *color ) {
	wsTextStyle_t label;
	wsLines_t lines;
	char shown[128];
	WS_LabelStyle( &label );
	label.uppercase = qtrue;
	WS_Transform( &label, text, shown, sizeof( shown ) );
	WS_Wrap( &label, shown, 1.0e6f, &lines );
	WS_DrawLines( &label, x, y, shown, &lines, color );
	return lines.width[0];
}

/* a paragraph; returns its height */
static float UI_SchoolText( const wsTextStyle_t *style, float x, float y, float w, const char *text, const float *color ) {
	wsLines_t lines;
	WS_Wrap( style, text, w, &lines );
	WS_DrawLines( style, x, y, text, &lines, color );
	return lines.count * style->lineHeight;
}

/*
========================
UI_DrawSchoolScreen

The lesson's screen: loading (ready: qfalse; detail and the progress, -1 when
unknown) or waiting for Start. The frame is the map loading screen's
(MapLoad_Layout), the sections reach down to the page's padding.
========================
*/
void UI_DrawSchoolScreen( const char *map, const char *info, qboolean ready, const char *detail, float progress ) {
	mapLoadLayout_t l;
	wsTextStyle_t label, body, h1, h1em, title, big, mono;
	char shown[256], line[128], value[32], best[64];
	const char *kind = Info_ValueForKey( info, "medal" );
	int lesson = atoi( Info_ValueForKey( info, "lesson" ) ), i, bestMedal = 0;
	float x, y, w, h, shotW, shotH, tx, bottom, bestValue = 0.0f;
	qhandle_t shot;

	memset( &l, 0, sizeof( l ) );
	Q_strncpyz( l.name, Info_ValueForKey( info, "longname" ), sizeof( l.name ) );
	Q_strncpyz( l.detail, detail ? detail : "", sizeof( l.detail ) );
	l.image = qtrue;
	MapLoad_Layout( &l, WS_ViewportWidth(), WS_ViewportHeight() );
	WS_LabelStyle( &label );
	WS_BodyStyle( &body );
	h1.font = WS_CONDENSED; h1.size = l.h1Size; h1.spacing = 0.0f; h1.lineHeight = l.h1Size; h1.uppercase = qtrue;
	h1em = h1; h1em.font = WS_CONDENSED_ITALIC;
	title = l.title;
	big = l.title;
	big.size = big.lineHeight = WS_Clamp( 1.6f * WS_REM, 0.035f * l.width, 2.9f * WS_REM );
	body.size = 1.125f * WS_REM;
	body.lineHeight = 1.75f * WS_REM;
	mono.font = WS_MONO; mono.size = 1.125f * WS_REM; mono.spacing = 0.0f; mono.lineHeight = 1.5f * WS_REM; mono.uppercase = qfalse;

	WS_DrawBackground( l.pageWidth, l.height );
	UI_SchoolLabel( l.contentX, l.labelY, "Q3Rally / Driving school", wsAccent );
	/* "LESSON 2. BRAKING." at the right */
	Com_sprintf( line, sizeof( line ), "Lesson %d. ", lesson );
	WS_Transform( &h1, line, shown, sizeof( shown ) );
	w = WS_StyledWidth( &h1, line );
	Com_sprintf( value, sizeof( value ), "%s.", l.name );
	WS_Transform( &h1em, value, best, sizeof( best ) );
	x = l.contentX + l.contentW - w - WS_StyledWidth( &h1em, best );
	if ( x < l.contentX ) x = l.contentX;
	WS_DrawText( &h1, x, l.h1Y, shown, strlen( shown ), wsWhite );
	WS_DrawText( &h1em, x + w, l.h1Y, best, strlen( best ), wsAccent );

	/* both sections down to the page's padding */
	h = l.height - l.pad - l.preview.y;
	if ( h < l.preview.h ) h = l.preview.h;
	l.preview.h = l.status.h = h;
	bottom = l.preview.y + h - 1.0f - l.sectionPad;
	UI_SchoolSection( &l.preview );
	UI_SchoolSection( &l.status );

	/* the lesson: the levelshot, beside it the lesson's number, title, place */
	y = l.preview.y + 2.0f + l.sectionPad;
	shotW = l.previewW * 0.4f;
	shotH = shotW * 9.0f / 16.0f;
	Com_sprintf( line, sizeof( line ), "levelshots/%s", map );
	shot = trap_R_RegisterShaderNoMip( line );
	if ( shot ) {
		trap_R_SetColor( NULL );
		trap_R_DrawStretchPic( WS_Round( l.previewX ), WS_Round( y ), WS_Round( shotW ), WS_Round( shotH ),
		                       0.0f, 0.21875f, 1.0f, 0.78125f, shot );
	}
	tx = l.previewX + shotW + 24.0f;
	Com_sprintf( line, sizeof( line ), "Driving school \xb7 %d / 8", lesson );
	UI_SchoolLabel( tx, y, line, wsAccent );
	WS_Transform( &big, l.name, shown, sizeof( shown ) );
	WS_DrawText( &big, tx, y + WS_LABEL_LINE + 8.0f, shown, strlen( shown ), wsWhite );
	WS_BodyStyle( &label );
	UI_SchoolText( &label, tx, y + WS_LABEL_LINE + 16.0f + big.lineHeight, l.previewX + l.previewW - tx,
	               Info_ValueForKey( info, "place" ), wsSummary );
	y += shotH + 20.0f;
	WS_FillRect( WS_Round( l.previewX ), WS_Round( y ), WS_Round( l.previewW ), 1, schoolSep );
	y += 20.0f;
	UI_SchoolLabel( l.previewX, y, "You learn", wsMuted );
	y += WS_LABEL_LINE + 8.0f;
	y += UI_SchoolText( &body, l.previewX, y, l.previewW, Info_ValueForKey( info, "learn" ), schoolText ) + 16.0f;
	UI_SchoolLabel( l.previewX, y, "The task", wsMuted );
	y += WS_LABEL_LINE + 8.0f;
	UI_SchoolText( &body, l.previewX, y, l.previewW, Info_ValueForKey( info, "task" ), schoolText );

	/* the status: loading or ready, the medal marks, the best, Start */
	x = l.statusX;
	w = l.statusW;
	y = l.status.y + 2.0f + l.sectionPad;
	UI_SchoolLabel( x, y, ready ? "Lesson ready" : "Connection / loading", wsAccent );
	y += WS_LABEL_LINE + WS_HEADING_MARGIN;
	WS_Transform( &title, ready ? "Ready when you are" : l.detail, shown, sizeof( shown ) );
	WS_DrawText( &title, x, y, shown, strlen( shown ), wsWhite );
	y += title.lineHeight + 28.0f;
	if ( ready || progress >= 1.0f ) WS_DrawProgress( x, y, w, 1.0f );
	else if ( progress >= 0.0f ) WS_DrawProgress( x, y, w, progress );
	else {
		float phase = ( uis.realtime % 2000 ) / 2000.0f;
		WS_DrawProgressRange( x, y, w, phase * 1.2f - 0.2f, phase * 1.2f );
	}
	y += WS_REM + 22.0f;
	WS_FillRect( WS_Round( x ), WS_Round( y ), WS_Round( w ), 1, schoolSep );
	y += 20.0f;
	UI_SchoolLabel( x, y, "Medals", wsMuted );
	y += WS_LABEL_LINE + 10.0f;
	for ( i = 0; i < 3; i++ ) {
		static const char *names[3] = { "Gold", "Silver", "Bronze" };
		UI_SchoolMedal( x, y + ( mono.lineHeight - 23.0f ) * 0.5f, 23.0f, 3 - i );
		UI_SchoolLabel( x + 33.0f, y + ( mono.lineHeight - WS_LABEL_LINE ) * 0.5f, names[i], wsSummary );
		if ( i < 2 ) UI_SchoolValue( kind, atof( Info_ValueForKey( info, i == 0 ? "gold" : "silver" ) ), value, sizeof( value ) );
		else Q_strncpyz( value, "finish the lesson", sizeof( value ) );
		WS_DrawText( &mono, x + 140.0f, y, value, strlen( value ), wsWhite );
		y += mono.lineHeight + 8.0f;
	}
	trap_Cvar_VariableStringBuffer( va( "school_best%d", lesson ), best, sizeof( best ) );
	if ( best[0] ) sscanf( best, "%d %f", &bestMedal, &bestValue );
	if ( bestMedal > 0 ) {
		y += 6.0f;
		w = UI_SchoolLabel( x, y + ( mono.lineHeight - WS_LABEL_LINE ) * 0.5f, "Your best", wsMuted );
		UI_SchoolMedal( x + w + 12.0f, y + ( mono.lineHeight - 21.0f ) * 0.5f, 21.0f, bestMedal > 3 ? 3 : bestMedal );
		UI_SchoolValue( kind, bestValue, value, sizeof( value ) );
		WS_DrawText( &mono, x + w + 42.0f, y, value, strlen( value ), wsWhite );
	}

	/* at the bottom (or under the marks when the screen is low): the note, and
	 * ready: Start with its keys */
	WS_BodyStyle( &body );
	y += mono.lineHeight + 24.0f;
	{
		const char *note = ready ? "Read the briefing, then start: the clock runs from the first metre."
		                         : "The lesson waits for you once the track is ready.";
		wsLines_t lines;
		float noteH, below = ready ? 16.0f + WS_BUTTON_HEIGHT : 0.0f;
		WS_Wrap( &body, note, l.statusW, &lines );
		noteH = lines.count * WS_BODY_LINE;
		if ( y < bottom - below - noteH ) y = bottom - below - noteH;
		UI_SchoolText( &body, x, y, l.statusW, note, wsWhite );
		y += noteH + 16.0f;
	}
	if ( ready ) {
		s_school.start.x = x;
		s_school.start.w = WS_ButtonWidth( "Start lesson" );
		s_school.start.h = WS_BUTTON_HEIGHT;
		s_school.start.y = y;
		WS_DrawButton( &s_school.start, "Start lesson", qfalse, qtrue );
		w = UI_SchoolLabel( x + s_school.start.w + 18.0f, s_school.start.y + ( s_school.start.h - WS_LABEL_LINE ) * 0.5f,
		                    "Fire \xb7 start", wsSummary );
		UI_SchoolLabel( x + s_school.start.w + 36.0f + w, s_school.start.y + ( s_school.start.h - WS_LABEL_LINE ) * 0.5f,
		                "Esc \xb7 menu", wsMuted );
	}
}

/* ------------------------------------------------------------------ the briefing menu */

static void UI_SchoolBrief_Draw( void ) {
	char info[MAX_INFO_STRING], map[MAX_QPATH];
	const char *arena;
	map[0] = 0;
	if ( trap_GetConfigString( CS_SERVERINFO, info, sizeof( info ) ) ) {
		Q_strncpyz( map, Info_ValueForKey( info, "mapname" ), sizeof( map ) );
	}
	arena = UI_SchoolArena( map );
	if ( !arena ) {
		UI_PopMenu();
		return;
	}
	UI_DrawSchoolScreen( map, arena, qtrue, NULL, 1.0f );
	UI_DrawHandlePic( uis.cursorx - 16, uis.cursory - 16, 32, 32, uis.cursor );
}

static void UI_SchoolBrief_Go( void ) {
	UI_ForceMenuOff();
	trap_Cmd_ExecuteText( EXEC_APPEND, "school_start\n" );
}

static sfxHandle_t UI_SchoolBrief_Key( int key ) {
	char binding[64];
	float cx = uis.cursorx * uis.xscale + uis.bias, cy = uis.cursory * uis.yscale;
	const wsRect_t *b = &s_school.start;
	if ( uis.realtime - s_school.openedAt < 300 ) return 0;
	if ( key == K_ESCAPE ) {
		UI_ForceMenuOff();
		trap_Cmd_ExecuteText( EXEC_APPEND, "disconnect\n" );
		return 0;
	}
	trap_Key_GetBindingBuf( key, binding, sizeof( binding ) );
	if ( key == K_ENTER || key == K_KP_ENTER || key == K_SPACE || !Q_stricmp( binding, "+attack" ) ||
	     ( key == K_MOUSE1 && cx >= b->x && cx < b->x + b->w && cy >= b->y && cy < b->y + b->h ) ) {
		UI_SchoolBrief_Go();
	}
	return 0;
}

/* "ui_schoolbrief": the lesson is in; its screen stays until Start */
void UI_SchoolBriefMenu( void ) {
	memset( &s_school, 0, sizeof( s_school ) );
	s_school.menu.draw = UI_SchoolBrief_Draw;
	s_school.menu.key = UI_SchoolBrief_Key;
	s_school.menu.fullscreen = qtrue;
	s_school.openedAt = uis.realtime;
	uis.menusp = 0;
	UI_PushMenu( &s_school.menu );
}
