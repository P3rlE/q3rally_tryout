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

/* the 124 old flat rims (models/players/wheels, until 2026) and the 3D design
 * closest to each, with a colour where the old one was not silver */
static const char *const rallyOldRims[][2] = {
	{ "amg_163", "tear5" },
	{ "amg_170", "tear5" },
	{ "amg_215", "tear5" },
	{ "amg_220", "tear5" },
	{ "amg_aero", "aero5" },
	{ "amg_aero2pc", "aero5" },
	{ "amg_aero3pc", "aero5" },
	{ "amg_aero_ii", "aero5" },
	{ "amg_sl2pc", "tear5" },
	{ "atp_5_razze", "star5" },
	{ "atp_7190", "ring10" },
	{ "atp_7200", "ring10" },
	{ "atp_8026", "mesh10" },
	{ "atp_riva", "curve5" },
	{ "atp_s5", "star5" },
	{ "atp_spa", "ring10" },
	{ "atp_spa2pc", "ring10" },
	{ "atp_twist", "twist5" },
	{ "atp_type5", "star5" },
	{ "bbs_delta", "curve5" },
	{ "bbs_lm", "mesh10" },
	{ "bbs_rc", "mesh10:b8862a" },
	{ "bbs_rk", "spoke10" },
	{ "bbs_rk_ii", "mesh10" },
	{ "bbs_rs_ii", "mesh10" },
	{ "bbs_rv", "y5" },
	{ "bbs_rw_ii", "split8" },
	{ "bbs_rx", "mesh10" },
	{ "bbs_rz_ii", "deepmesh" },
	{ "bor_cw3", "curve5" },
	{ "bor_cw4", "star5" },
	{ "bor_tr", "curve5" },
	{ "bor_type_b", "split5" },
	{ "bor_type_c", "star5" },
	{ "bor_type_e", "curve5" },
	{ "bor_type_h", "star5" },
	{ "bor_type_m", "split5" },
	{ "bor_type_s", "y5" },
	{ "bor_type_t", "star5" },
	{ "bor_type_td", "curve5" },
	{ "brey_comp", "web" },
	{ "brey_inspiration", "split5" },
	{ "brey_magic", "spoke15" },
	{ "brey_softline", "curve5" },
	{ "carlsson_116", "spoke15" },
	{ "carlsson_16", "aero5" },
	{ "carlsson_16_evo", "aero5" },
	{ "carlsson_1_5", "tear5" },
	{ "carlsson_26", "holes7" },
	{ "carlsson_2_5", "star5" },
	{ "carlsson_36", "deep5" },
	{ "fi_500_modular", "deep5:4a4d52" },
	{ "fi_argus", "curve5" },
	{ "fi_av3", "split6" },
	{ "fi_formula", "y5" },
	{ "fi_polaris", "star5" },
	{ "fi_tubolare", "split5" },
	{ "fi_tubotruck", "split5" },
	{ "fi_vela", "star5" },
	{ "ko_k1_racing", "star5" },
	{ "ko_s6c", "six" },
	{ "ko_seneca_racing", "y6" },
	{ "ko_seneca_rg", "star5:4a4d52" },
	{ "mm_cup_1", "star5" },
	{ "mm_daisy", "daisy8" },
	{ "mm_emotion", "y5" },
	{ "mm_evo", "curve5" },
	{ "mm_glide", "split6" },
	{ "mm_m11_2", "star5" },
	{ "mm_m11_2_sport", "star5:4a4d52" },
	{ "mm_r5", "star5" },
	{ "mm_sfera", "curve5" },
	{ "mm_spider", "blade5" },
	{ "murcielago", "dial5" },
	{ "oz_altair_plus", "aero5" },
	{ "oz_ceres", "aero5" },
	{ "oz_competition", "split5" },
	{ "oz_f1_cup", "split8:4a4d52" },
	{ "oz_f1_cup_corsa", "spoke15:e9e7e1" },
	{ "oz_f1_plus", "y6" },
	{ "oz_futura", "deep5" },
	{ "oz_mito_mod", "deep5" },
	{ "oz_monte_carlo", "blade5" },
	{ "oz_navajo", "tear5" },
	{ "oz_nova", "ring10" },
	{ "oz_nova_1pc", "ring10" },
	{ "oz_nova_st", "spoke15" },
	{ "oz_opera", "aero5" },
	{ "oz_racing_f1", "spoke10" },
	{ "oz_superturismo", "spoke15" },
	{ "oz_vela", "star5" },
	{ "q3r_bastion", "cap10:1c1d20" },
	{ "q3r_crown", "turbine:e9e7e1" },
	{ "q3r_rally13", "split6:e9e7e1" },
	{ "q3r_rally13_dark", "split6:1c1d20" },
	{ "q3r_stage6", "concave6:1c1d20" },
	{ "q3r_talon", "y6:8a5a32" },
	{ "sport_282", "star5" },
	{ "sport_298", "y5" },
	{ "sport_5055", "star5" },
	{ "sport_6516", "star5" },
	{ "sport_6521", "split5" },
	{ "ssr_gt1", "split5" },
	{ "ssr_integral", "twist5" },
	{ "svt_cobra", "star5" },
	{ "svt_cobra_99", "star5" },
	{ "svt_cobra_contour", "star5" },
	{ "svt_cobra_r", "blade5" },
	{ "svt_lightning", "star5" },
	{ "svt_tbird", "star5" },
	{ "teamloco_134", "spoke10" },
	{ "teamloco_142", "six" },
	{ "teamloco_142_anth", "star7" },
	{ "teamloco_143", "star5" },
	{ "teamloco_144", "fan20" },
	{ "teamloco_150", "spoke10" },
	{ "tgf_ax", "tear5" },
	{ "tgf_mx", "tear5" },
	{ "trm_sniper", "spoke10" },
	{ "trm_typhoon", "split5" },
	{ "viper_gts", "curve5" },
	{ "zagato_gtz_99", "wire" },
	{ "zagato_rz_12", "spoke15" },
	{ "zagato_sz_551536", "rally8" },
};

/* splits "design:rrggbb" into the design name and the colour (RGBA bytes);
 * an old rim name becomes its 3D design (rallyOldRims) */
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
	{
		int i;
		for ( i = 0; i < (int)( sizeof( rallyOldRims ) / sizeof( rallyOldRims[0] ) ); i++ ) {
			const char *to, *c;
			if ( Q_stricmp( design, rallyOldRims[i][0] ) ) {
				continue;
			}
			to = rallyOldRims[i][1];
			c = strchr( to, ':' );
			len = c ? (int)( c - to ) : (int)strlen( to );
			if ( len >= designSize ) {
				len = designSize - 1;
			}
			memcpy( design, to, len );
			design[len] = 0;
			if ( c && !colon ) {
				rgb = (int)strtol( c + 1, NULL, 16 );
			}
			break;
		}
	}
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
