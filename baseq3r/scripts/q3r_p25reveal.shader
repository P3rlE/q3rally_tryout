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
		rgbGen const ( 0.80 0.80 0.80 )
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
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/banner0.jpg
		rgbGen const ( 0.85 0.85 0.85 )
	}
}

textures/q3r_p25reveal/banner1
{
	qer_editorimage textures/q3r_p25reveal/banner1.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/banner1.jpg
		rgbGen const ( 0.85 0.85 0.85 )
	}
}

textures/q3r_p25reveal/banner2
{
	qer_editorimage textures/q3r_p25reveal/banner2.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/banner2.jpg
		rgbGen const ( 0.85 0.85 0.85 )
	}
}

textures/q3r_p25reveal/banner3
{
	qer_editorimage textures/q3r_p25reveal/banner3.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/banner3.jpg
		rgbGen const ( 0.85 0.85 0.85 )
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

textures/q3r_p25reveal/wall_band
{
	qer_editorimage textures/q3r_p25reveal/wall_panel.jpg
	{
		map textures/q3r_p25reveal/wall_panel.jpg
		rgbGen const ( 0.42 0.42 0.46 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/hazard_line
{
	qer_editorimage textures/q3r_signage/white.jpg
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.00 0.78 0.00 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/bay_line
{
	qer_editorimage textures/q3r_signage/white.jpg
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.00 0.80 0.00 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/chest_front
{
	qer_editorimage textures/q3r_p25reveal/chest_front.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_p25reveal/chest_front.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/chest_side
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.70 0.10 0.09 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/chest_top
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.20 0.20 0.22 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/rubber
{
	qer_editorimage textures/q3r_metals/plate01.tga
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.06 0.06 0.07 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/rack_steel
{
	qer_editorimage textures/q3r_p25reveal/alu.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_p25reveal/alu.jpg
		rgbGen const ( 0.55 0.57 0.62 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/rack_shelf
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.40 0.42 0.46 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/machine
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.30 0.31 0.34 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/machine_top
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.45 0.46 0.50 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/machine_red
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

textures/q3r_p25reveal/machine_yellow
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.95 0.72 0.05 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/funnel
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.75 0.60 0.06 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/balancer_front
{
	qer_editorimage textures/q3r_p25reveal/balancer_front.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/balancer_front.jpg
		rgbGen const ( 0.80 0.80 0.80 )
	}
}

textures/q3r_p25reveal/balancer_display
{
	qer_editorimage textures/q3r_p25reveal/balancer_display.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 10
	q3map_lightImage textures/q3r_p25reveal/balancer_display.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/balancer_display.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/bench_top
{
	qer_editorimage textures/q3r_p25reveal/bench_top.jpg
	{
		map textures/q3r_p25reveal/bench_top.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/pegboard
{
	qer_editorimage textures/q3r_p25reveal/pegboard.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/pegboard.jpg
		rgbGen const ( 0.80 0.80 0.80 )
	}
}

textures/q3r_p25reveal/carton
{
	qer_editorimage textures/q3r_p25reveal/carton.jpg
	{
		map textures/q3r_p25reveal/carton.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/carton_top
{
	qer_editorimage textures/q3r_p25reveal/carton.jpg
	{
		map textures/q3r_p25reveal/carton.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/bay1
{
	qer_editorimage textures/q3r_p25reveal/bay1.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/bay1.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/bay2
{
	qer_editorimage textures/q3r_p25reveal/bay2.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/bay2.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/bay3
{
	qer_editorimage textures/q3r_p25reveal/bay3.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/bay3.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/bay4
{
	qer_editorimage textures/q3r_p25reveal/bay4.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/bay4.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/bay5
{
	qer_editorimage textures/q3r_p25reveal/bay5.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/bay5.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/lamp_strip
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 800
	q3map_lightRGB 0.96 0.97 1.0
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 0.96 0.97 1.0 )
	}
}

textures/q3r_p25reveal/light_panel
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 500
	q3map_lightRGB 0.96 0.97 1.0
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 0.96 0.97 1.0 )
	}
}

textures/q3r_p25reveal/probe
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 60
	q3map_lightRGB 1.0 0.15 0.1
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.0 0.15 0.1 )
	}
}

textures/q3r_p25reveal/desk_top
{
	qer_editorimage textures/q3r_signage/white.jpg
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 0.92 0.92 0.92 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/alu
{
	qer_editorimage textures/q3r_p25reveal/alu.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_p25reveal/alu.jpg
		rgbGen const ( 0.74 0.75 0.78 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/chair
{
	qer_editorimage textures/q3r_metals/plate01.tga
	{
		map textures/q3r_metals/plate01.tga
		rgbGen const ( 0.12 0.12 0.14 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/plinth
{
	qer_editorimage textures/q3r_signage/white.jpg
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 0.88 0.88 0.88 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/surface_plate
{
	qer_editorimage textures/q3r_p25reveal/surface_plate.jpg
	{
		map textures/q3r_p25reveal/surface_plate.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/steel
{
	qer_editorimage textures/q3r_p25reveal/alu.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_p25reveal/alu.jpg
		rgbGen const ( 0.80 0.81 0.84 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/steel_top
{
	qer_editorimage textures/q3r_p25reveal/alu.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_p25reveal/alu.jpg
		rgbGen const ( 0.62 0.63 0.66 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_p25reveal/oven_front
{
	qer_editorimage textures/q3r_p25reveal/oven_front.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/oven_front.jpg
		rgbGen const ( 0.85 0.85 0.85 )
	}
}

textures/q3r_p25reveal/clay_tools
{
	qer_editorimage textures/q3r_p25reveal/clay_tools.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/clay_tools.jpg
		rgbGen const ( 0.80 0.80 0.80 )
	}
}

textures/q3r_p25reveal/cad0
{
	qer_editorimage textures/q3r_p25reveal/cad0.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 20
	q3map_lightImage textures/q3r_p25reveal/cad0.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/cad0.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/cad1
{
	qer_editorimage textures/q3r_p25reveal/cad1.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 20
	q3map_lightImage textures/q3r_p25reveal/cad1.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/cad1.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/cad2
{
	qer_editorimage textures/q3r_p25reveal/cad2.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_surfacelight 20
	q3map_lightImage textures/q3r_p25reveal/cad2.jpg
	q3map_lightSubdivide 128
	{
		map textures/q3r_p25reveal/cad2.jpg
		rgbGen identity
	}
}

textures/q3r_p25reveal/sketch0
{
	qer_editorimage textures/q3r_p25reveal/sketch0.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/sketch0.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/sketch1
{
	qer_editorimage textures/q3r_p25reveal/sketch1.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/sketch1.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/sketch2
{
	qer_editorimage textures/q3r_p25reveal/sketch2.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/sketch2.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/render
{
	qer_editorimage textures/q3r_p25reveal/render.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/render.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/tape
{
	qer_editorimage textures/q3r_p25reveal/tape.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/tape.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/cmf
{
	qer_editorimage textures/q3r_p25reveal/cmf.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/cmf.jpg
		rgbGen const ( 0.90 0.90 0.90 )
	}
}

textures/q3r_p25reveal/studio_graphic
{
	qer_editorimage textures/q3r_p25reveal/studio_graphic.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	{
		map textures/q3r_p25reveal/studio_graphic.jpg
		rgbGen const ( 0.90 0.90 0.90 )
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
