// Project 25 Reveal - deathmatch in the launch hall of Project 25.
// Written by tools/maptools/make_p25reveal.py. Compile with -custinfoparms.

textures/q3r_p25reveal/floor
{
	qer_editorimage textures/q3r_p25reveal/hall_floor.jpg
	q3map_nonplanar
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_p25reveal/hall_floor.jpg
		tcGen vector ( 0.003906 0 0 ) ( 0 0.003906 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/hall_floor
{
	qer_editorimage textures/q3r_p25reveal/hall_floor.jpg
	q3map_nonplanar
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_p25reveal/hall_floor.jpg
		tcGen vector ( 0.003906 0 0 ) ( 0 0.003906 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/garage_floor
{
	qer_editorimage textures/q3r_p25reveal/garage_floor.jpg
	q3map_nonplanar
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_p25reveal/garage_floor.jpg
		tcGen vector ( 0.003906 0 0 ) ( 0 0.003906 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/studio_floor
{
	qer_editorimage textures/q3r_p25reveal/studio_floor.jpg
	q3map_nonplanar
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_p25reveal/studio_floor.jpg
		tcGen vector ( 0.003906 0 0 ) ( 0 0.003906 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/wall_panel
{
	qer_editorimage textures/q3r_p25reveal/wall_panel.jpg
	{
		map textures/q3r_p25reveal/wall_panel.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/ceiling
{
	qer_editorimage textures/q3r_building/wellblech.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_building/wellblech.jpg
		rgbGen const ( 0.16 0.16 0.19 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/bs_ceiling
{
	qer_editorimage textures/q3r_p25reveal/wall_panel.jpg
	{
		map textures/q3r_p25reveal/wall_panel.jpg
		rgbGen const ( 0.80 0.80 0.84 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/bs_wall
{
	qer_editorimage textures/q3r_building/concrete02.jpg
	{
		map textures/q3r_building/concrete02.jpg
		rgbGen const ( 0.88 0.88 0.90 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/stage_top
{
	qer_editorimage textures/q3r_p25reveal/stage_top.jpg
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_p25reveal/stage_top.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/stage_edge
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 300
	q3map_lightRGB 1.0 0.8 0.0
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.0 0.8 0.0 )
	}
}

textures/q3r_p25reveal/turntable
{
	qer_editorimage textures/q3r_p25reveal/turntable.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_p25reveal/turntable.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/turntable_edge
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 200
	q3map_lightRGB 0.9 0.92 1.0
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 0.9 0.92 1.0 )
	}
}

textures/q3r_p25reveal/deck
{
	qer_editorimage textures/base_floor/diamond2.jpg
	q3map_nonplanar
	surfaceparm SURF_METAL
	{
		map textures/base_floor/diamond2.jpg
		tcGen vector ( 0.007812 0 0 ) ( 0 0.007812 0 )
		rgbGen const ( 0.70 0.70 0.74 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/deck_edge
{
	qer_editorimage textures/q3r_p25reveal/hazard.jpg
	{
		map textures/q3r_p25reveal/hazard.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/deck_under
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.30 0.30 0.33 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/ramp
{
	qer_editorimage textures/base_floor/diamond2.jpg
	q3map_nonplanar
	surfaceparm SURF_METAL
	{
		map textures/base_floor/diamond2.jpg
		tcGen vector ( 0.007812 0 0 ) ( 0 0.007812 0 )
		rgbGen const ( 0.62 0.62 0.66 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/ramp_side
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.55 0.55 0.60 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/post
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.85 0.66 0.05 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/bank
{
	qer_editorimage textures/q3r_p25reveal/bank.jpg
	q3map_nonplanar
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_p25reveal/bank.jpg
		tcGen vector ( 0.003906 0 0 ) ( 0 0.003906 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/bank_side
{
	qer_editorimage textures/q3r_p25reveal/hazard.jpg
	{
		map textures/q3r_p25reveal/hazard.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/hazard
{
	qer_editorimage textures/q3r_p25reveal/hazard.jpg
	{
		map textures/q3r_p25reveal/hazard.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/frame
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.10 0.10 0.12 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/truss
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.34 0.34 0.37 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/cable
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.05 0.05 0.05 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/barrier_top
{
	qer_editorimage textures/q3r_road/concrete2.jpg
	{
		map textures/q3r_road/concrete2.jpg
		rgbGen const ( 0.50 0.50 0.54 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/banner0
{
	qer_editorimage textures/q3r_p25reveal/banner0.jpg
	{
		map textures/q3r_p25reveal/banner0.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/banner1
{
	qer_editorimage textures/q3r_p25reveal/banner1.jpg
	{
		map textures/q3r_p25reveal/banner1.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/banner2
{
	qer_editorimage textures/q3r_p25reveal/banner2.jpg
	{
		map textures/q3r_p25reveal/banner2.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/banner3
{
	qer_editorimage textures/q3r_p25reveal/banner3.jpg
	{
		map textures/q3r_p25reveal/banner3.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/crowdtop
{
	qer_editorimage textures/q3r_people/crowd01.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_people/crowd01.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/tribune_riser
{
	qer_editorimage textures/q3r_road/concrete2.jpg
	{
		map textures/q3r_road/concrete2.jpg
		rgbGen const ( 0.42 0.42 0.46 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/crowdrow1
{
	qer_editorimage textures/q3r_people/peeprow01.tga
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm alphashadow
	cull none
	{
		map textures/q3r_people/peeprow01.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/q3r_p25reveal/crowdrow2
{
	qer_editorimage textures/q3r_people/peeprow02.tga
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm alphashadow
	cull none
	{
		map textures/q3r_people/peeprow02.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/q3r_p25reveal/crowdrow3
{
	qer_editorimage textures/q3r_people/peeprow03.tga
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm alphashadow
	cull none
	{
		map textures/q3r_people/peeprow03.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/q3r_p25reveal/crowdrow4
{
	qer_editorimage textures/q3r_people/peeprow04.tga
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm alphashadow
	cull none
	{
		map textures/q3r_people/peeprow04.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/q3r_p25reveal/screen_main
{
	qer_editorimage textures/q3r_p25reveal/screen_main.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 90
	q3map_lightImage textures/q3r_p25reveal/screen_main.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/screen_main.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/screen_cube
{
	qer_editorimage textures/q3r_p25reveal/screen_cube.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 70
	q3map_lightImage textures/q3r_p25reveal/screen_cube.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/screen_cube.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/screen_side
{
	qer_editorimage textures/q3r_p25reveal/screen_side.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 60
	q3map_lightImage textures/q3r_p25reveal/screen_side.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/screen_side.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/ticker
{
	qer_editorimage textures/q3r_p25reveal/ticker.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 40
	q3map_lightImage textures/q3r_p25reveal/ticker.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/ticker.jpg
		tcMod scroll 0.12 0
		rgbGen identity
	}
}

textures/q3r_p25reveal/sign_garage
{
	qer_editorimage textures/q3r_p25reveal/sign_garage.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 50
	q3map_lightImage textures/q3r_p25reveal/sign_garage.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/sign_garage.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/sign_studio
{
	qer_editorimage textures/q3r_p25reveal/sign_studio.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 50
	q3map_lightImage textures/q3r_p25reveal/sign_studio.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/sign_studio.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/cube_under
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 200
	q3map_lightRGB 1.0 0.85 0.45
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.0 0.85 0.45 )
	}
}

textures/q3r_p25reveal/lamp_white
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 600
	q3map_lightRGB 0.95 0.97 1.0
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 0.95 0.97 1.0 )
	}
}

textures/q3r_p25reveal/lift
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.20 0.36 0.70 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/cabinet
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.72 0.12 0.10 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/cabinet_top
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.30 0.30 0.32 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/tyre
{
	qer_editorimage textures/q3r_metals/plate01.tga
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.07 0.07 0.08 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/pegboard
{
	qer_editorimage textures/q3r_building/concrete02.jpg
	{
		map textures/q3r_building/concrete02.jpg
		rgbGen const ( 0.55 0.50 0.42 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/clay_plate
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.55 0.56 0.60 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/steel
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.80 0.80 0.82 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/desk
{
	qer_editorimage textures/q3r_building/concrete02.jpg
	{
		map textures/q3r_building/concrete02.jpg
		rgbGen const ( 0.95 0.95 0.96 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/sketch0
{
	qer_editorimage textures/q3r_p25reveal/sketch0.jpg
	{
		map textures/q3r_p25reveal/sketch0.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/sketch1
{
	qer_editorimage textures/q3r_p25reveal/sketch1.jpg
	{
		map textures/q3r_p25reveal/sketch1.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/sketch2
{
	qer_editorimage textures/q3r_p25reveal/sketch2.jpg
	{
		map textures/q3r_p25reveal/sketch2.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/tape
{
	qer_editorimage textures/q3r_p25reveal/tape.jpg
	{
		map textures/q3r_p25reveal/tape.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/boundary
{
	qer_trans 0.15
	// invisible but SOLID (Bullet only takes solid brushes)
	surfaceparm nodraw
	surfaceparm nolightmap
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm noimpact
	surfaceparm detail
}

models/mapobjects/q3r_p25reveal/clay
{
	qer_editorimage models/mapobjects/q3r_p25reveal/clay.jpg
	{
		map models/mapobjects/q3r_p25reveal/clay.jpg
		rgbGen lightingDiffuse
	}
}
