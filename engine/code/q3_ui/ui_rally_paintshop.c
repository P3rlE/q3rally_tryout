/*
 * Local Q3Rally Paintshop. Distributed under GPL-2.0-or-later.
 */

#include "ui_local.h"
#include "../qcommon/paintshop.h"
#include "../qcommon/paintshop_stickers.h"
#include "ui_rally_frontpage.h"
#include "ui_rally_library.h"
#include "ui_rally_paintshop.h"
#include "ui_rally_paintshop_gallery.h"

static const int palette[] = {
	0xe7e4dc, 0x777a84, 0x25242a, 0x9a6d4e, 0xffc333, 0xff681f,
	0xcc253b, 0xa54280, 0x6546c2, 0x305fdb, 0x1b9ca1, 0x36a15f
};
static const char *const stripeNames[] = { "Off", "Single", "Twin" };
static const char *const toolNames[] = { "Body", "Stripes" };
static const char *const panelStyles[] = { "Factory color", "Custom color" };
static const char *const positionNames[] = { "Hood", "Roof", "Rear" };
static const char copyOppositeLabel[] = "Copy to opposite side";
static const char mirrorArtworkLabel[] = "Mirror artwork";

enum { PAINTSHOP_TOOL_NUMBER = PAINTSHOP_COLOR_COUNT, PAINTSHOP_TOOL_STICKERS, PAINTSHOP_TOOL_COUNT };
#define PAINTSHOP_STICKER_PAGE_SIZE 8

typedef struct {
	wsRect_t previous, next;
	float textX, textY;
} paintshopStepRow_t;

typedef struct {
	int category, page, pages;
	int pending, selected;
	int items[PAINTSHOP_STICKER_PAGE_SIZE];
	wsRect_t thumbnails[PAINTSHOP_STICKER_PAGE_SIZE], remove, reset, copyOpposite, mirrorArtwork;
	paintshopStepRow_t categoryControl, pageControl, stickerControl, sizeControl, rotationControl;
} paintshopStickerUI_t;

static struct {
	menuframework_s menu;
	profile_favorite_car_t setup;
	paintshopSave_t save;
	playerInfo_t car;
	char label[24], vehicleName[64], saveLabel[24], status[96], hex[7];
	paintshopRecipe_t recipe;
	paintshopPanelType_t panel;
	int tool, numberPositions;
	int lastPanelColor, hexLength;
	qboolean editing, replaceNumber, repaint, ready, dragging;
	float yaw, elevation, distance, pointerX, pointerY;
	float downX, downY;		/* where the left button went down on the car */
	qboolean moved;			/* ... and whether it was dragged since (a drag turns the view, a click places) */
	paintshopRecipe_t initial;	/* the design as it was opened or last saved */
	qboolean confirm;		/* the unsaved-changes question is open */
	libraryDialog_t dialog;
	float scroll, maxScroll;
	wsRect_t back, image, tools[PAINTSHOP_TOOL_COUNT], styles[3], swatch[ARRAY_LEN( palette )], field, commit;
	wsRect_t positions[PAINTSHOP_NUMBER_POSITION_COUNT], clearNumber, publish;
	paintshopStickerUI_t stickers;
} shop;

static void Paintshop_PlaceSticker( float x, float y );
static qboolean Paintshop_Dirty( void );

static int Paintshop_HexDigit( int c ) {
	if ( c >= '0' && c <= '9' ) return c - '0';
	if ( c >= 'a' && c <= 'f' ) return c - 'a' + 10;
	if ( c >= 'A' && c <= 'F' ) return c - 'A' + 10;
	return -1;
}

static qboolean Paintshop_ReadNumberRecipe( const char *key, paintshopRecipe_t *recipe ) {
	int color, i, value, digit;
	size_t length = strlen( key );
	const int header = PAINTSHOP_COLOR_COUNT * PAINTSHOP_COLOR_KEY_DIGITS + 2;

	if ( length <= header || length > header + PAINTSHOP_NUMBER_DIGITS ) return qfalse;
	for ( color = 0; color < PAINTSHOP_COLOR_COUNT; color++ ) {
		value = 0;
		for ( i = 0; i < PAINTSHOP_COLOR_KEY_DIGITS; i++, key++ ) {
			if ( *key >= '0' && *key <= '9' ) digit = *key - '0';
			else if ( *key >= 'a' && *key <= 'z' ) digit = *key - 'a' + 10;
			else return qfalse;
			value = value * 36 + digit;
		}
		if ( value > 0xffffff ) {
			if ( color != PAINTSHOP_PANEL_COLOR || value != PAINTSHOP_COLOR_KEY_FACTORY ) return qfalse;
			value = PAINTSHOP_FACTORY_COLOR;
		}
		recipe->color[color] = value;
	}
	recipe->stripes = *key++ - '0';
	recipe->numberPosition = *key++ - '0';
	if ( recipe->stripes < PAINTSHOP_NO_STRIPES || recipe->stripes > PAINTSHOP_TWIN_STRIPES ||
	     recipe->numberPosition < 0 || recipe->numberPosition >= PAINTSHOP_NUMBER_POSITION_COUNT ) return qfalse;
	for ( i = 0; key[i]; i++ ) {
		if ( key[i] < '0' || key[i] > '9' ) return qfalse;
		recipe->number[i] = key[i];
	}
	recipe->number[i] = '\0';
	return qtrue;
}

qboolean UI_PaintshopRecipe( const char *paint, paintshopRecipe_t *recipe ) {
	paintshopRecipe_t parsed;
	int prefix = sizeof( PAINTSHOP_KEY_PREFIX ) - 1;
	int colors = PAINTSHOP_PANEL_COLOR;
	int color, i, digit;
	const int numberPrefix = sizeof( PAINTSHOP_NUMBER_KEY_PREFIX ) - 1;

	memset( &parsed, 0, sizeof( parsed ) );
	if ( !Q_strncmp( paint, PAINTSHOP_NUMBER_KEY_PREFIX, numberPrefix ) ) {
		if ( !Paintshop_ReadNumberRecipe( paint + numberPrefix, &parsed ) ) return qfalse;
		*recipe = parsed;
		return qtrue;
	}
	if ( Q_strncmp( paint, PAINTSHOP_KEY_PREFIX, prefix ) ) {
		prefix = sizeof( PAINTSHOP_PANEL_KEY_PREFIX ) - 1;
		if ( Q_strncmp( paint, PAINTSHOP_PANEL_KEY_PREFIX, prefix ) ) return qfalse;
		colors = PAINTSHOP_COLOR_COUNT;
	}
	paint += prefix;
	if ( strlen( paint ) != colors * 6 + 1 ) return qfalse;
	parsed.color[PAINTSHOP_PANEL_COLOR] = PAINTSHOP_FACTORY_COLOR;
	for ( color = 0; color < colors; color++ ) {
		int rgb = 0;
		for ( i = 0; i < 6; i++ ) {
			digit = Paintshop_HexDigit( *paint++ );
			if ( digit < 0 ) return qfalse;
			rgb = rgb * 16 + digit;
		}
		parsed.color[color] = rgb;
	}
	parsed.stripes = *paint - '0';
	if ( parsed.stripes < PAINTSHOP_NO_STRIPES || parsed.stripes > PAINTSHOP_TWIN_STRIPES ) return qfalse;
	*recipe = parsed;
	return qtrue;
}

static void Paintshop_Color( int hex, vec4_t color ) {
	color[0] = ( ( hex >> 16 ) & 255 ) / 255.0f;
	color[1] = ( ( hex >> 8 ) & 255 ) / 255.0f;
	color[2] = ( hex & 255 ) / 255.0f;
	color[3] = 1.0f;
}

static void Paintshop_Refresh( void ) {
	qhandle_t skin;

	if ( !shop.repaint ) return;
	shop.repaint = qfalse;
	skin = trap_Paintshop( PAINTSHOP_PREVIEW, shop.setup.model, &shop.recipe, NULL );
	shop.ready = skin != 0 && shop.car.bodyModel != 0;
	if ( shop.ready ) {
		shop.car.bodySkin = skin;
		shop.status[0] = '\0';
	} else {
		Q_strncpyz( shop.status, "The paint preview could not be loaded.", sizeof( shop.status ) );
	}
}

static void Paintshop_Rect( wsRect_t *rect, float x, float y, float w, float h ) {
	rect->x = x;
	rect->y = y;
	rect->w = w;
	rect->h = h;
}

static void Paintshop_Drag( void ) {
	float x, y;

	if ( !shop.dragging ) return;
	Library_Cursor( &x, &y );
	if ( !trap_Key_IsDown( K_MOUSE1 ) ) {
		shop.dragging = qfalse;
		/* a click without a drag on the car places (or moves) the sticker */
		if ( !shop.moved && shop.tool == PAINTSHOP_TOOL_STICKERS ) Paintshop_PlaceSticker( shop.downX, shop.downY );
		return;
	}
	if ( fabs( x - shop.downX ) > 4.0f || fabs( y - shop.downY ) > 4.0f ) shop.moved = qtrue;
	if ( !shop.moved ) return;
	shop.yaw = AngleNormalize360( shop.yaw + ( x - shop.pointerX ) * 360.0f / shop.image.h );
	shop.elevation = WS_Clamp( WS_VIEW_MIN_ELEVATION, shop.elevation + ( y - shop.pointerY ) * 360.0f / shop.image.h,
	                           WS_VIEW_MAX_ELEVATION );
	shop.pointerX = x;
	shop.pointerY = y;
}

static const char *Paintshop_PanelLabel( void ) {
	return shop.panel == PAINTSHOP_HOOD ? "Hood" : "Roof";
}

static const char *Paintshop_ToolLabel( int tool ) {
	if ( tool == PAINTSHOP_TOOL_NUMBER ) return "Number";
	if ( tool == PAINTSHOP_TOOL_STICKERS ) return "Stickers";
	if ( tool == PAINTSHOP_PANEL_COLOR ) return Paintshop_PanelLabel();
	return toolNames[tool];
}

static void Paintshop_StepRow( paintshopStepRow_t *row, float x, float y, float width ) {
	float h = WS_BUTTON_HEIGHT - 6.0f;

	Paintshop_Rect( &row->previous, x, y, h, h );
	Paintshop_Rect( &row->next, x + width - h, y, h, h );
	row->textX = x + h + 8.0f;
	row->textY = y + ( h - WS_BODY_LINE ) * 0.5f;
}

static float Paintshop_LayoutStickers( float x, float y, float width ) {
	paintshopStickerUI_t *ui = &shop.stickers;
	float gap = 8.0f, rowHeight = WS_BUTTON_HEIGHT + 2.0f;
	float tile = MIN( 45.0f, ( width - 3.0f * gap ) / 4.0f );
	int i, count = 0, visible = 0;

	Paintshop_StepRow( &ui->categoryControl, x, y, width );
	y += rowHeight;
	for ( i = 0; i < ARRAY_LEN( ui->items ); i++ ) ui->items[i] = -1;
	for ( i = 0; i < ARRAY_LEN( paintshopStickers ); i++ ) {
		if ( paintshopStickers[i].category != ui->category ) continue;
		if ( count / PAINTSHOP_STICKER_PAGE_SIZE == ui->page ) ui->items[visible++] = i;
		count++;
	}
	ui->pages = ( count + PAINTSHOP_STICKER_PAGE_SIZE - 1 ) / PAINTSHOP_STICKER_PAGE_SIZE;
	for ( i = 0; i < visible; i++ ) {
		Paintshop_Rect( &ui->thumbnails[i], x + ( i % 4 ) * ( tile + gap ), y + ( i / 4 ) * ( tile + gap ), tile, tile );
	}
	y += ( ( visible + 3 ) / 4 ) * ( tile + gap );
	memset( &ui->pageControl, 0, sizeof( ui->pageControl ) );
	if ( ui->pages > 1 ) {
		Paintshop_StepRow( &ui->pageControl, x, y, width );
		y += rowHeight;
	}
	ui->stickerControl.previous.w = ui->stickerControl.next.w = 0.0f;
	memset( &ui->reset, 0, sizeof( ui->reset ) );
	memset( &ui->remove, 0, sizeof( ui->remove ) );
	memset( &ui->copyOpposite, 0, sizeof( ui->copyOpposite ) );
	memset( &ui->mirrorArtwork, 0, sizeof( ui->mirrorArtwork ) );
	if ( shop.recipe.stickerCount ) {
		Paintshop_StepRow( &ui->stickerControl, x, y, width );
		y += rowHeight;
	}
	if ( ui->selected >= 0 ) {
		Paintshop_StepRow( &ui->sizeControl, x, y, width );
		y += rowHeight;
		Paintshop_StepRow( &ui->rotationControl, x, y, width );
		y += rowHeight;
		Paintshop_Rect( &ui->copyOpposite, x, y, WS_ButtonWidth( copyOppositeLabel ), WS_BUTTON_HEIGHT );
		y += WS_BUTTON_HEIGHT + gap;
		Paintshop_Rect( &ui->reset, x, y, WS_ButtonWidth( "Reset" ), WS_BUTTON_HEIGHT );
		Paintshop_Rect( &ui->remove, x + ui->reset.w + gap, y, WS_ButtonWidth( "Remove" ), WS_BUTTON_HEIGHT );
		if ( ui->reset.w + ui->remove.w + WS_ButtonWidth( mirrorArtworkLabel ) + 2.0f * gap <= width ) {
			Paintshop_Rect( &ui->mirrorArtwork, ui->remove.x + ui->remove.w + gap, y,
			                WS_ButtonWidth( mirrorArtworkLabel ), WS_BUTTON_HEIGHT );
		} else {
			y += WS_BUTTON_HEIGHT + gap;
			Paintshop_Rect( &ui->mirrorArtwork, x, y, WS_ButtonWidth( mirrorArtworkLabel ), WS_BUTTON_HEIGHT );
		}
		y += WS_BUTTON_HEIGHT + 12.0f;
	}
	return y;
}

static void Paintshop_DrawStep( paintshopStepRow_t *row, const wsTextStyle_t *body, float dy, const char *label,
                                qboolean first, qboolean last ) {
	if ( !row->previous.w ) return;
	row->previous.y += dy;
	row->next.y += dy;
	Library_DrawButton( &row->previous, "<", qtrue, first );
	Library_DrawButton( &row->next, ">", qtrue, last );
	WS_DrawText( body, row->textX, row->textY + dy, label, strlen( label ), wsWhite );
}

static void Paintshop_DrawStickers( const wsTextStyle_t *body, float dy ) {
	paintshopStickerUI_t *ui = &shop.stickers;
	int i;

	Paintshop_DrawStep( &ui->categoryControl, body, dy, paintshopStickerCategories[ui->category], qfalse, qfalse );
	for ( i = 0; i < ARRAY_LEN( ui->items ) && ui->items[i] >= 0; i++ ) {
		int item = ui->items[i];
		const paintshopStickerInfo_t *sticker = &paintshopStickers[item];
		wsRect_t *tile = &ui->thumbnails[i];
		float w = tile->w - 8.0f, h = tile->h - 8.0f;
		qhandle_t shader;
		tile->y += dy;
		WS_FillRect( tile->x, tile->y, tile->w, tile->h, item == ui->pending ? wsAccent : wsLine );
		WS_FillRect( tile->x + 1, tile->y + 1, tile->w - 2, tile->h - 2, wsSurface );
		shader = trap_R_RegisterShaderNoMip( va( PAINTSHOP_STICKER_PATH "%s.png", sticker->id ) );
		if ( sticker->aspect >= 1.0f ) h /= sticker->aspect;
		else w *= sticker->aspect;
		if ( shader ) {
			trap_R_SetColor( NULL );
			trap_R_DrawStretchPic( tile->x + ( tile->w - w ) * 0.5f, tile->y + ( tile->h - h ) * 0.5f, w, h, 0, 0, 1, 1, shader );
		}
	}
	Paintshop_DrawStep( &ui->pageControl, body, dy, va( "Page %d / %d", ui->page + 1, ui->pages ),
	                    ui->page == 0, ui->page + 1 >= ui->pages );
	Paintshop_DrawStep( &ui->stickerControl, body, dy,
	                    ui->selected >= 0 ? va( "Sticker %d / %d", ui->selected + 1, shop.recipe.stickerCount ) :
	                    va( "%d placed", shop.recipe.stickerCount ), qfalse, qfalse );
	if ( ui->selected >= 0 ) {
		const paintshopSticker_t *sticker = &shop.recipe.stickers[ui->selected];
		Paintshop_DrawStep( &ui->sizeControl, body, dy, va( "Size  %d%%", sticker->size ),
		                    sticker->size <= PAINTSHOP_STICKER_MIN_SIZE, sticker->size >= PAINTSHOP_STICKER_MAX_SIZE );
		Paintshop_DrawStep( &ui->rotationControl, body, dy, va( "Rotation  %d deg", sticker->rotation ),
		                    sticker->rotation <= -180, sticker->rotation >= 180 );
		ui->reset.y += dy;
		ui->remove.y += dy;
		ui->copyOpposite.y += dy;
		ui->mirrorArtwork.y += dy;
		Library_DrawButton( &ui->copyOpposite, copyOppositeLabel, qtrue, shop.recipe.stickerCount >= PAINTSHOP_MAX_STICKERS );
		WS_DrawButton( &ui->reset, "Reset", qtrue, qfalse );
		WS_DrawButton( &ui->remove, "Remove", qtrue, qfalse );
		WS_DrawButton( &ui->mirrorArtwork, mirrorArtworkLabel, !( shop.recipe.flippedStickers & ( 1u << ui->selected ) ), qfalse );
	}
}

static void Paintshop_PlaceSticker( float x, float y ) {
	paintshopStickerUI_t *ui = &shop.stickers;
	paintshopPick_t pick;
	paintshopSticker_t sticker;

	if ( ui->pending >= 0 ) {
		if ( shop.recipe.stickerCount >= PAINTSHOP_MAX_STICKERS ) {
			Q_strncpyz( shop.status, "This design already has 16 stickers.", sizeof( shop.status ) );
			return;
		}
		memset( &sticker, 0, sizeof( sticker ) );
		sticker.item = ui->pending;
		sticker.size = PAINTSHOP_STICKER_DEFAULT_SIZE;
	} else if ( ui->selected >= 0 ) {
		sticker = shop.recipe.stickers[ui->selected];
	} else {
		Q_strncpyz( shop.status, "Choose a sticker first.", sizeof( shop.status ) );
		return;
	}
	if ( !UI_PickVehicleView( shop.image.x, shop.image.y, shop.image.w, shop.image.h, &shop.car,
	                         shop.yaw, shop.elevation, shop.distance, x, y, &pick ) ||
	     !trap_PaintshopPick( shop.setup.model, &pick, &sticker ) ) {
		Q_strncpyz( shop.status, "Click a painted panel on the car.", sizeof( shop.status ) );
		return;
	}
	if ( ui->pending >= 0 ) {
		ui->selected = shop.recipe.stickerCount++;
		ui->pending = -1;
	}
	shop.recipe.stickers[ui->selected] = sticker;
	shop.repaint = qtrue;
}

static void Paintshop_CopyOpposite( void ) {
	paintshopStickerUI_t *ui = &shop.stickers;
	paintshopSticker_t copy = shop.recipe.stickers[ui->selected];
	int side;

	if ( shop.recipe.stickerCount >= PAINTSHOP_MAX_STICKERS ) {
		Q_strncpyz( shop.status, "This design already has 16 stickers.", sizeof( shop.status ) );
		return;
	}
	side = trap_PaintshopCopyOpposite( shop.setup.model, &copy );
	if ( side == PAINTSHOP_OPPOSITE_SHARED_ATLAS ) {
		Q_strncpyz( shop.status, "These panels share a texture. Try a different area.", sizeof( shop.status ) );
		return;
	}
	if ( !side ) {
		Q_strncpyz( shop.status, "No matching painted area on the opposite side.", sizeof( shop.status ) );
		return;
	}
	ui->selected = shop.recipe.stickerCount++;
	shop.recipe.stickers[ui->selected] = copy;
	shop.yaw = AngleNormalize360( side * WS_Clamp( 30.0f, fabs( AngleNormalize180( shop.yaw ) ), 150.0f ) );
	shop.repaint = qtrue;
}

static int Paintshop_StepAt( const paintshopStepRow_t *row, float x, float y ) {
	if ( Library_Inside( &row->previous, x, y ) ) return -1;
	if ( Library_Inside( &row->next, x, y ) ) return 1;
	return 0;
}

static qboolean Paintshop_ClickStickers( float x, float y ) {
	paintshopStickerUI_t *ui = &shop.stickers;
	int i, step;

	step = Paintshop_StepAt( &ui->categoryControl, x, y );
	if ( step ) {
		ui->category = ( ui->category + step + ARRAY_LEN( paintshopStickerCategories ) ) % ARRAY_LEN( paintshopStickerCategories );
		ui->page = 0;
		return qtrue;
	}
	step = Paintshop_StepAt( &ui->pageControl, x, y );
	if ( step ) {
		ui->page = Com_Clamp( 0, ui->page + step, ui->pages - 1 );
		return qtrue;
	}
	for ( i = 0; i < ARRAY_LEN( ui->items ) && ui->items[i] >= 0; i++ ) {
		if ( Library_Inside( &ui->thumbnails[i], x, y ) ) {
			ui->pending = ui->items[i];
			ui->selected = -1;
			shop.status[0] = '\0';
			return qtrue;
		}
	}
	step = Paintshop_StepAt( &ui->stickerControl, x, y );
	if ( step && shop.recipe.stickerCount ) {
		int count = shop.recipe.stickerCount;
		ui->selected = ( ui->selected + step + count + ( ui->selected < 0 && step < 0 ) ) % count;
		ui->pending = -1;
		shop.status[0] = '\0';
		return qtrue;
	}
	if ( ui->selected >= 0 ) {
		paintshopSticker_t *sticker = &shop.recipe.stickers[ui->selected];
		step = Paintshop_StepAt( &ui->sizeControl, x, y );
		if ( step ) {
			sticker->size = Com_Clamp( PAINTSHOP_STICKER_MIN_SIZE, sticker->size + step * 5, PAINTSHOP_STICKER_MAX_SIZE );
		} else if ( ( step = Paintshop_StepAt( &ui->rotationControl, x, y ) ) != 0 ) {
			sticker->rotation = Com_Clamp( -180, sticker->rotation + step * 5, 180 );
		} else if ( Library_Inside( &ui->copyOpposite, x, y ) ) {
			Paintshop_CopyOpposite();
			return qtrue;
		} else if ( Library_Inside( &ui->mirrorArtwork, x, y ) ) {
			shop.recipe.flippedStickers ^= 1u << ui->selected;
		} else if ( Library_Inside( &ui->reset, x, y ) ) {
			sticker->size = PAINTSHOP_STICKER_DEFAULT_SIZE;
			sticker->rotation = 0;
			shop.recipe.flippedStickers &= ~( 1u << ui->selected );
		} else if ( Library_Inside( &ui->remove, x, y ) ) {
			unsigned lower = ( 1u << ui->selected ) - 1u;
			unsigned mask = shop.recipe.flippedStickers;

			shop.recipe.flippedStickers = ( mask & lower ) | ( ( mask >> 1 ) & ~lower );
			shop.recipe.stickerCount--;
			for ( i = ui->selected; i < shop.recipe.stickerCount; i++ ) shop.recipe.stickers[i] = shop.recipe.stickers[i + 1];
			if ( ui->selected >= shop.recipe.stickerCount ) ui->selected = shop.recipe.stickerCount - 1;
		} else return qfalse;
		shop.repaint = qtrue;
		return qtrue;
	}
	return qfalse;
}

static void Paintshop_Draw( void ) {
	wsFrontPage_t page;
	wsTextStyle_t body, title;
	wsRect_t preview, panel, viewport, thumb;
	wsLines_t statusLines;
	float width = WS_ViewportWidth(), height = WS_ViewportHeight();
	float top, wide, x, y, boxWidth, gap = 8.0f;
	float panelBottom, bottom, dy, size, paletteStep, numberLabelY = 0.0f, positionsY = 0.0f;
	int i, columns, rows, selected, toolCount, toolIndex = 0, available = 0;
	qboolean hasPanel = shop.panel >= PAINTSHOP_ROOF;
	qboolean numberTool = shop.tool == PAINTSHOP_TOOL_NUMBER;
	qboolean stickerTool = shop.tool == PAINTSHOP_TOOL_STICKERS;
	int styleCount = shop.tool == PAINTSHOP_STRIPE_COLOR ? ARRAY_LEN( stripeNames ) :
	                 shop.tool == PAINTSHOP_PANEL_COLOR ? ARRAY_LEN( panelStyles ) : 0;
	qboolean customPanel = shop.recipe.color[PAINTSHOP_PANEL_COLOR] != PAINTSHOP_FACTORY_COLOR;
	qboolean stacked = width < 760.0f;
	qboolean showPalette = shop.tool == PAINTSHOP_BODY_COLOR ||
	                       ( shop.tool == PAINTSHOP_STRIPE_COLOR && shop.recipe.stripes != PAINTSHOP_NO_STRIPES ) ||
	                       ( shop.tool == PAINTSHOP_PANEL_COLOR && customPanel );
	char value[18];
	const char *viewHint = "Drag to rotate. Scroll to zoom.";

	Paintshop_Drag();
	Paintshop_Refresh();
	WS_BodyStyle( &body );
	title = body;
	title.font = WS_CONDENSED;
	title.size = title.lineHeight = 32.0f;
	WS_FrontPageLabeled( &page, width, height, shop.label, "Paint", "shop.", "" );
	top = WS_PlaceHeaderButton( &page, "Back to bay", &shop.back );
	wide = stacked ? page.contentW : ( page.contentW - 16.0f ) * 0.64f;
	Paintshop_Rect( &preview, page.contentX, top, wide, 80.0f + WS_Clamp( 250.0f, height * 0.42f, 520.0f ) );
	Paintshop_Rect( &panel, stacked ? preview.x : preview.x + preview.w + 16.0f,
	                stacked ? preview.y + preview.h + 16.0f : top, stacked ? page.contentW : page.contentW - wide - 16.0f, 0.0f );
	x = panel.x + page.sectionPad;
	y = panel.y + page.sectionPad;
	boxWidth = panel.w - page.sectionPad * 2.0f;
	toolCount = 3 + hasPanel + ( shop.numberPositions != 0 );
	columns = boxWidth < 250.0f ? 2 : boxWidth < 400.0f && toolCount > 3 ? 3 : toolCount;
	rows = ( toolCount + columns - 1 ) / columns;
	size = ( boxWidth - ( columns - 1 ) * gap ) / columns;
	memset( &shop.tools, 0, sizeof( shop.tools ) );
	for ( i = 0; i < ARRAY_LEN( shop.tools ); i++ ) {
		if ( ( i == PAINTSHOP_PANEL_COLOR && !hasPanel ) || ( i == PAINTSHOP_TOOL_NUMBER && !shop.numberPositions ) ) continue;
		Paintshop_Rect( &shop.tools[i], x + ( toolIndex % columns ) * ( size + gap ),
		                y + ( toolIndex / columns ) * ( WS_BUTTON_HEIGHT + gap ), size, WS_BUTTON_HEIGHT );
		toolIndex++;
	}
	y += rows * WS_BUTTON_HEIGHT + ( rows - 1 ) * gap + 20.0f;
	memset( &shop.styles, 0, sizeof( shop.styles ) );
	if ( styleCount ) {
		size = ( boxWidth - ( styleCount - 1 ) * gap ) / styleCount;
		for ( i = 0; i < styleCount; i++ ) {
			Paintshop_Rect( &shop.styles[i], x + i * ( size + gap ), y, size, WS_BUTTON_HEIGHT );
		}
		y += WS_BUTTON_HEIGHT + 16.0f;
	}
	memset( &shop.swatch, 0, sizeof( shop.swatch ) );
	memset( &shop.field, 0, sizeof( shop.field ) );
	if ( showPalette ) {
		y += WS_BODY_LINE + gap;
		columns = boxWidth >= 260.0f ? 6 : 4;
		rows = ( ARRAY_LEN( palette ) + columns - 1 ) / columns;
		size = ( boxWidth - ( columns - 1 ) * gap ) / columns;
		if ( size > 46.0f ) size = 46.0f;
		paletteStep = size + gap;
		for ( i = 0; i < ARRAY_LEN( palette ); i++ ) {
			Paintshop_Rect( &shop.swatch[i], x + ( i % columns ) * paletteStep,
			                y + ( i / columns ) * paletteStep, size, size );
		}
		y += rows * paletteStep + 4.0f;
		Paintshop_Rect( &shop.field, x, y, WS_ButtonWidth( "#FFFFFF" ) + 16.0f, WS_BUTTON_HEIGHT );
		y += WS_BUTTON_HEIGHT + 18.0f;
	}
	memset( &shop.positions, 0, sizeof( shop.positions ) );
	memset( &shop.clearNumber, 0, sizeof( shop.clearNumber ) );
	if ( numberTool ) {
		numberLabelY = y;
		y += WS_BODY_LINE + gap;
		size = WS_ButtonWidth( "000_" ) + 16.0f;
		Paintshop_Rect( &shop.field, x, y, size, WS_BUTTON_HEIGHT );
		Paintshop_Rect( &shop.clearNumber, x + size + gap, y, WS_ButtonWidth( "Clear" ), WS_BUTTON_HEIGHT );
		y += WS_BUTTON_HEIGHT + 16.0f;
		positionsY = y;
		y += WS_BODY_LINE + gap;
		for ( i = 0; i < PAINTSHOP_NUMBER_POSITION_COUNT; i++ ) {
			if ( shop.numberPositions & ( 1 << i ) ) available++;
		}
		if ( available ) {
			int entry = 0;
			size = ( boxWidth - ( available - 1 ) * gap ) / available;
			for ( i = 0; i < PAINTSHOP_NUMBER_POSITION_COUNT; i++ ) {
				if ( !( shop.numberPositions & ( 1 << i ) ) ) continue;
				Paintshop_Rect( &shop.positions[i], x + entry * ( size + gap ), y, size, WS_BUTTON_HEIGHT );
				entry++;
			}
			y += WS_BUTTON_HEIGHT + 18.0f;
		}
	}
	if ( stickerTool ) {
		y = Paintshop_LayoutStickers( x, y, boxWidth );
		if ( shop.status[0] ) viewHint = shop.status;
		else if ( shop.stickers.pending >= 0 ) viewHint = va( "Click the car to place %s.", paintshopStickers[shop.stickers.pending].label );
		else if ( shop.stickers.selected >= 0 ) {
			const paintshopSticker_t *sticker = &shop.recipe.stickers[shop.stickers.selected];
			viewHint = va( "Click the car to move %s. Drag to rotate.", paintshopStickers[sticker->item].label );
		} else viewHint = "Choose a sticker, then click the car.";
	}
	Paintshop_Rect( &shop.commit, x, y, WS_ButtonWidth( shop.saveLabel ), WS_BUTTON_HEIGHT );
	size = WS_ButtonWidth( "Publish design" );
	if ( shop.commit.w + size + gap > boxWidth ) {
		y += WS_BUTTON_HEIGHT + gap;
		Paintshop_Rect( &shop.publish, x, y, size, WS_BUTTON_HEIGHT );
	} else {
		Paintshop_Rect( &shop.publish, x + shop.commit.w + gap, y, size, WS_BUTTON_HEIGHT );
	}
	y += WS_BUTTON_HEIGHT;
	WS_Wrap( &body, shop.status, boxWidth, &statusLines );
	panelBottom = y + ( statusLines.count ? 12.0f + statusLines.count * WS_BODY_LINE : 0.0f ) + page.sectionPad;
	panel.h = panelBottom - panel.y;
	bottom = ( panelBottom > preview.y + preview.h ? panelBottom : preview.y + preview.h ) + page.pad;
	shop.maxScroll = bottom > height ? bottom - height : 0.0f;
	shop.scroll = WS_Clamp( 0.0f, shop.scroll, shop.maxScroll );
	dy = -shop.scroll;
	page.headerY += dy;
	page.h1Y += dy;
	shop.back.y += dy;
	preview.y += dy;
	if ( stickerTool && !stacked && shop.scroll > 0.0f && preview.y < page.sectionPad ) preview.y = page.sectionPad;
	panel.y += dy;
	shop.commit.y += dy;
	shop.publish.y += dy;
	shop.field.y += dy;

	WS_DrawBackground( page.pageWidth, bottom );
	WS_DrawFrontHeader( &page, "Paint", "shop.", "" );
	WS_DrawButton( &shop.back, "Back to bay", qtrue, qfalse );
	WS_DrawSection( &preview, qtrue );
	WS_DrawText( &title, preview.x + page.sectionPad, preview.y + page.sectionPad,
	             shop.vehicleName, strlen( shop.vehicleName ), wsWhite );
	Paintshop_Rect( &shop.image, preview.x + 1.0f, preview.y + 48.0f, preview.w - 2.0f, preview.h - 80.0f );
	UI_DrawVehicleWebView( shop.image.x, shop.image.y, shop.image.w, shop.image.h, &shop.car,
	                       uis.realtime, shop.yaw, shop.elevation, shop.distance );
	WS_DrawText( &body, preview.x + page.sectionPad, preview.y + preview.h - 28.0f, viewHint, strlen( viewHint ), wsWhite );
	WS_DrawSection( &panel, qfalse );
	for ( i = 0; i < ARRAY_LEN( shop.tools ); i++ ) {
		if ( !shop.tools[i].w ) continue;
		shop.tools[i].y += dy;
		WS_DrawButton( &shop.tools[i], Paintshop_ToolLabel( i ), i != shop.tool, qfalse );
	}
	for ( i = 0; i < styleCount; i++ ) {
		qboolean stripes = shop.tool == PAINTSHOP_STRIPE_COLOR;
		const char *label = stripes ? stripeNames[i] : panelStyles[i];
		int current = stripes ? shop.recipe.stripes : customPanel;
		shop.styles[i].y += dy;
		WS_DrawButton( &shop.styles[i], label, i != current, qfalse );
	}
	if ( showPalette ) {
		const char *label = shop.tool == PAINTSHOP_BODY_COLOR ? "Body color" :
		                    shop.tool == PAINTSHOP_STRIPE_COLOR ? "Stripe color" :
		                    shop.panel == PAINTSHOP_HOOD ? "Hood color" : "Roof color";
		WS_DrawText( &body, x, shop.swatch[0].y + dy - WS_BODY_LINE - gap, label, strlen( label ), wsWhite );
		for ( i = 0; i < ARRAY_LEN( palette ); i++ ) {
			wsRect_t *swatch = &shop.swatch[i];
			vec4_t color;
			swatch->y += dy;
			Paintshop_Color( palette[i], color );
			selected = shop.recipe.color[shop.tool] == palette[i];
			WS_FillRect( swatch->x, swatch->y, swatch->w, swatch->h, selected ? wsWhite : wsLine );
			WS_FillRect( swatch->x + 2.0f, swatch->y + 2.0f, swatch->w - 4.0f, swatch->h - 4.0f, color );
		}
		if ( shop.editing ) Com_sprintf( value, sizeof( value ), "#%s_", shop.hex );
		else Com_sprintf( value, sizeof( value ), "#%06X", shop.recipe.color[shop.tool] );
		WS_DrawButton( &shop.field, value, qtrue, qfalse );
		WS_DrawText( &body, shop.field.x + shop.field.w + gap, shop.field.y + 12.0f, "Hex color", 9, wsWhite );
	}
	if ( numberTool ) {
		const char *numberLabel = "Start number (up to 3 digits)";
		WS_DrawText( &body, x, numberLabelY + dy, numberLabel, strlen( numberLabel ), wsWhite );
		Com_sprintf( value, sizeof( value ), shop.editing ? "%s_" : "%s",
		             shop.recipe.number[0] || shop.editing ? shop.recipe.number : "None" );
		WS_DrawButton( &shop.field, value, !shop.editing, qfalse );
		shop.clearNumber.y += dy;
		Library_DrawButton( &shop.clearNumber, "Clear", qtrue, !shop.recipe.number[0] );
		WS_DrawText( &body, x, positionsY + dy, "Position", 8, wsWhite );
		for ( i = 0; i < PAINTSHOP_NUMBER_POSITION_COUNT; i++ ) {
			if ( !shop.positions[i].w ) continue;
			shop.positions[i].y += dy;
			WS_DrawButton( &shop.positions[i], positionNames[i], i != shop.recipe.numberPosition, qfalse );
		}
	}
	if ( stickerTool ) Paintshop_DrawStickers( &body, dy );
	Library_DrawButton( &shop.commit, shop.saveLabel, qfalse, !shop.ready );
	Library_DrawButton( &shop.publish, "Publish design", qtrue, !shop.ready );
	WS_DrawLines( &body, x, shop.commit.y + shop.commit.h + 12.0f, shop.status, &statusLines, wsWhite );
	if ( !shop.status[0] && Paintshop_Dirty() ) {
		static const char unsaved[] = "Unsaved changes";
		float right = shop.publish.x + shop.publish.w + gap;
		if ( right + WS_TextWidth( &body, unsaved, strlen( unsaved ) ) <= x + boxWidth ) {
			WS_DrawText( &body, right, shop.publish.y + ( WS_BUTTON_HEIGHT - WS_BODY_LINE ) * 0.5f, unsaved, strlen( unsaved ), wsAccent );
		}
	}
	if ( shop.maxScroll > 0.0f ) {
		Paintshop_Rect( &viewport, 0.0f, 0.0f, width, height );
		WS_ScrollThumb( &viewport, bottom, shop.scroll, &thumb );
		WS_DrawScrollbar( &viewport, &thumb );
	}
	if ( shop.confirm ) {
		const char *buttons[3];
		buttons[0] = shop.saveLabel;
		buttons[1] = "Discard";
		buttons[2] = "Keep editing";
		Library_DrawDialog( &shop.dialog, shop.label, "Unsaved changes",
		                    va( "Your paint for the %s is not saved yet. Save it to the bay or discard it?", shop.vehicleName ),
		                    buttons, 3, shop.ready ? 0u : 1u );
	}
}

static void Paintshop_ChooseColor( int color ) {
	shop.recipe.color[shop.tool] = color;
	if ( shop.tool == PAINTSHOP_PANEL_COLOR ) shop.lastPanelColor = color;
	shop.repaint = qtrue;
	shop.editing = qfalse;
}

static void Paintshop_Save( void );

/* two designs that paint the same car */
static qboolean Paintshop_SameRecipe( const paintshopRecipe_t *a, const paintshopRecipe_t *b ) {
	int i;
	unsigned used;

	for ( i = 0; i < PAINTSHOP_COLOR_COUNT; i++ ) if ( a->color[i] != b->color[i] ) return qfalse;
	if ( a->stripes != b->stripes || strcmp( a->number, b->number ) || a->stickerCount != b->stickerCount ) return qfalse;
	if ( a->number[0] && a->numberPosition != b->numberPosition ) return qfalse;
	for ( i = 0; i < a->stickerCount; i++ ) {
		if ( memcmp( &a->stickers[i], &b->stickers[i], sizeof( a->stickers[i] ) ) ) return qfalse;
	}
	used = a->stickerCount >= 32 ? ~0u : ( 1u << a->stickerCount ) - 1u;
	return ( a->flippedStickers & used ) == ( b->flippedStickers & used );
}

static qboolean Paintshop_Dirty( void ) {
	return !Paintshop_SameRecipe( &shop.recipe, &shop.initial );
}

/* "Back to bay", Esc: ask first when the design is not saved */
static void Paintshop_Back( void ) {
	if ( Paintshop_Dirty() ) shop.confirm = qtrue;
	else UI_PopMenu();
}

static void Paintshop_Save( void ) {
	profile_favorite_car_t saved = shop.setup;
	char paint[PAINTSHOP_KEY_SIZE];

	if ( !shop.ready ) return;
	if ( trap_Paintshop( PAINTSHOP_SAVE, saved.model, &shop.recipe, paint ) ) {
		Q_strncpyz( saved.skin, paint, sizeof( saved.skin ) );
		if ( shop.save( &saved ) ) {
			UI_PopMenu();
			return;
		}
	}
	Q_strncpyz( shop.status, "Could not save this paint to the bay. Check the active driver profile.", sizeof( shop.status ) );
}

static void Paintshop_Click( float x, float y ) {
	int i;

	shop.editing = qfalse;
	if ( Library_Inside( &shop.back, x, y ) ) { Paintshop_Back(); return; }
	if ( Library_Inside( &shop.commit, x, y ) ) { Paintshop_Save(); return; }
	if ( Library_Inside( &shop.publish, x, y ) ) {
		if ( shop.ready ) {
			shop.repaint = qtrue;
			UI_RallyGalleryPublish( shop.setup.model, &shop.recipe );
		}
		return;
	}
	if ( Library_Inside( &shop.field, x, y ) ) {
		shop.editing = qtrue;
		shop.replaceNumber = shop.tool == PAINTSHOP_TOOL_NUMBER;
		shop.hexLength = 0;
		shop.hex[0] = '\0';
		return;
	}
	for ( i = 0; i < ARRAY_LEN( shop.tools ); i++ ) {
		if ( Library_Inside( &shop.tools[i], x, y ) ) { shop.tool = i; return; }
	}
	for ( i = 0; i < ARRAY_LEN( shop.styles ); i++ ) {
		if ( Library_Inside( &shop.styles[i], x, y ) ) {
			if ( shop.tool == PAINTSHOP_STRIPE_COLOR ) shop.recipe.stripes = i;
			else shop.recipe.color[PAINTSHOP_PANEL_COLOR] = i ? shop.lastPanelColor : PAINTSHOP_FACTORY_COLOR;
			shop.repaint = qtrue;
			return;
		}
	}
	if ( Library_Inside( &shop.clearNumber, x, y ) ) {
		shop.recipe.number[0] = '\0';
		shop.repaint = qtrue;
		return;
	}
	for ( i = 0; i < ARRAY_LEN( shop.positions ); i++ ) {
		if ( Library_Inside( &shop.positions[i], x, y ) ) {
			shop.recipe.numberPosition = i;
			shop.repaint = qtrue;
			return;
		}
	}
	for ( i = 0; i < ARRAY_LEN( shop.swatch ); i++ ) {
		if ( Library_Inside( &shop.swatch[i], x, y ) ) { Paintshop_ChooseColor( palette[i] ); return; }
	}
	if ( shop.tool == PAINTSHOP_TOOL_STICKERS && Paintshop_ClickStickers( x, y ) ) return;
	if ( Library_Inside( &shop.image, x, y ) ) {
		shop.dragging = qtrue;
		shop.moved = qfalse;
		shop.pointerX = shop.downX = x;
		shop.pointerY = shop.downY = y;
	}
}

static sfxHandle_t Paintshop_Key( int key ) {
	float x, y;

	if ( shop.confirm ) {
		if ( key & K_CHAR_FLAG ) return 0;
		Library_Cursor( &x, &y );
		switch ( key == K_MOUSE1 ? Library_DialogButton( &shop.dialog, x, y ) :
		         key == K_ENTER || key == K_KP_ENTER ? 0 :
		         key == K_ESCAPE || key == K_PAD0_B || key == K_MOUSE2 ? 2 : -1 ) {
		case 0:
			shop.confirm = qfalse;
			Paintshop_Save();
			break;
		case 1:
			UI_PopMenu();
			break;
		case 2:
			shop.confirm = qfalse;
			break;
		}
		return 0;
	}
	if ( key & K_CHAR_FLAG ) {
		int c = key & ~K_CHAR_FLAG;
		if ( shop.editing && shop.tool == PAINTSHOP_TOOL_NUMBER ) {
			if ( c >= '0' && c <= '9' ) {
				int length = shop.replaceNumber ? 0 : strlen( shop.recipe.number );
				if ( length < PAINTSHOP_NUMBER_DIGITS ) {
					shop.recipe.number[length] = c;
					shop.recipe.number[length + 1] = '\0';
					shop.replaceNumber = qfalse;
					shop.repaint = qtrue;
				}
			}
			return 0;
		}
		if ( shop.editing && shop.hexLength < 6 && Paintshop_HexDigit( c ) >= 0 ) {
			shop.hex[shop.hexLength++] = c;
			shop.hex[shop.hexLength] = '\0';
			if ( shop.hexLength == 6 ) {
				int i, color = 0;
				for ( i = 0; i < 6; i++ ) color = color * 16 + Paintshop_HexDigit( shop.hex[i] );
				Paintshop_ChooseColor( color );
			}
		}
		return 0;
	}
	if ( key == K_MOUSE2 ) {
		/* right-click on the car still places a sticker (as before); it never
		 * leaves the Paintshop, a near miss used to throw the design away */
		Library_Cursor( &x, &y );
		if ( shop.tool == PAINTSHOP_TOOL_STICKERS && Library_Inside( &shop.image, x, y ) ) Paintshop_PlaceSticker( x, y );
		return 0;
	}
	if ( key == K_ESCAPE || key == K_PAD0_B ) {
		if ( shop.editing ) shop.editing = qfalse;
		else Paintshop_Back();
		return 0;
	}
	if ( shop.editing && key == K_ENTER ) shop.editing = qfalse;
	if ( shop.editing && key == K_BACKSPACE ) {
		if ( shop.tool == PAINTSHOP_TOOL_NUMBER ) {
			int length = strlen( shop.recipe.number );
			if ( length ) {
				shop.recipe.number[shop.replaceNumber ? 0 : length - 1] = '\0';
				shop.repaint = qtrue;
			}
			shop.replaceNumber = qfalse;
		} else if ( shop.hexLength > 0 ) {
			shop.hex[--shop.hexLength] = '\0';
		}
	}
	Library_Cursor( &x, &y );
	if ( key == K_MOUSE1 ) Paintshop_Click( x, y );
	if ( key == K_MWHEELUP || key == K_MWHEELDOWN ) {
		if ( Library_Inside( &shop.image, x, y ) ) {
			shop.distance = WS_Clamp( WS_VIEW_MIN_DISTANCE, shop.distance + ( key == K_MWHEELUP ? -0.15f : 0.15f ),
			                          WS_VIEW_MAX_DISTANCE );
		} else {
			shop.scroll += key == K_MWHEELUP ? -100.0f : 100.0f;
		}
	}
	if ( key == K_PGUP || key == K_PGDN ) shop.scroll += ( key == K_PGUP ? -0.85f : 0.85f ) * WS_ViewportHeight();
	return 0;
}

void UI_RallyPaintshopMenu( int bay, const char *vehicleName, const profile_favorite_car_t *setup, paintshopSave_t save ) {
	char model[MAX_QPATH], design[PAINTSHOP_KEY_SIZE];
	int position;

	memset( &shop, 0, sizeof( shop ) );
	shop.setup = *setup;
	shop.save = save;
	shop.panel = trap_Paintshop( PAINTSHOP_AVAILABLE, setup->model, NULL, NULL );
	shop.numberPositions = trap_Paintshop( PAINTSHOP_NUMBER_POSITIONS, setup->model, NULL, NULL );
	shop.recipe.color[PAINTSHOP_BODY_COLOR] = 0x305fdb;
	shop.recipe.color[PAINTSHOP_STRIPE_COLOR] = 0xe7e4dc;
	shop.recipe.color[PAINTSHOP_PANEL_COLOR] = PAINTSHOP_FACTORY_COLOR;
	if ( !UI_PaintshopRecipe( setup->skin, &shop.recipe ) &&
	     Q_strncmp( setup->skin, PAINTSHOP_DESIGN_KEY_PREFIX, sizeof( PAINTSHOP_DESIGN_KEY_PREFIX ) - 1 ) ) {
		/* a factory paint: start from its body color, not a fixed blue (needs
		 * a client that knows PAINTSHOP_FACTORY_BODY; older ones keep blue) */
		Q_strncpyz( design, setup->skin, sizeof( design ) );
		trap_Paintshop( PAINTSHOP_FACTORY_BODY, setup->model, &shop.recipe, design );
	}
	Q_strncpyz( design, setup->skin, sizeof( design ) );
	if ( !Q_strncmp( design, PAINTSHOP_DESIGN_KEY_PREFIX, sizeof( PAINTSHOP_DESIGN_KEY_PREFIX ) - 1 ) ) {
		trap_Paintshop( PAINTSHOP_LOAD_DESIGN, setup->model, &shop.recipe, design );
	}
	shop.stickers.category = 4;
	shop.stickers.pending = -1;
	shop.stickers.selected = shop.recipe.stickerCount ? 0 : -1;
	if ( !( shop.numberPositions & ( 1 << shop.recipe.numberPosition ) ) ) {
		for ( position = 0; position < PAINTSHOP_NUMBER_POSITION_COUNT; position++ ) {
			if ( shop.numberPositions & ( 1 << position ) ) {
				shop.recipe.numberPosition = position;
				break;
			}
		}
	}
	shop.lastPanelColor = shop.recipe.color[PAINTSHOP_PANEL_COLOR] == PAINTSHOP_FACTORY_COLOR ?
	                      0xe7e4dc : shop.recipe.color[PAINTSHOP_PANEL_COLOR];
	shop.initial = shop.recipe;
	shop.yaw = WS_VIEW_AZIMUTH;
	shop.elevation = WS_VIEW_ELEVATION;
	shop.distance = 2.2f;
	shop.repaint = qtrue;
	shop.menu.draw = Paintshop_Draw;
	shop.menu.key = Paintshop_Key;
	shop.menu.fullscreen = qtrue;
	Q_strncpyz( shop.vehicleName, vehicleName, sizeof( shop.vehicleName ) );
	Com_sprintf( shop.label, sizeof( shop.label ), "Q3RALLY / BAY %d", bay + 1 );
	Com_sprintf( shop.saveLabel, sizeof( shop.saveLabel ), "Save to Bay %d", bay + 1 );
	Com_sprintf( model, sizeof( model ), "%s/%s", setup->model, setup->skin );
	UI_PlayerInfo_SetModel( &shop.car, model, setup->rim, setup->head, setup->plate );
	UI_PushMenu( &shop.menu );
}
