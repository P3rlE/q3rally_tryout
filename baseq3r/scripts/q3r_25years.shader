// 25 Years Circuit - the birthday circuit for Q3Rally's 25th, at sunset.
// Written by tools/maptools/make_25years.py. Compile with -custinfoparms.

textures/q3r_25years/sky
{
	qer_editorimage env/q3r_riviera/sunset_ft.tga
	surfaceparm noimpact
	surfaceparm nolightmap
	surfaceparm sky
	q3map_globaltexture
	q3map_sun 1 0.64 0.40 170 250 10
	q3map_skylight 135 4
	q3gl2_sun 1 0.64 0.40 120 250 10 0.6
	skyparms env/q3r_riviera/sunset - -
	q3r_haze 0.62 0.48 0.44 9000	// Q3Rally: warm evening haze
}

textures/q3r_25years/water
{
	qer_editorimage textures/q3r_liquids/water.tga
	qer_trans 0.35
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm nolightmap
	q3map_globaltexture
	cull disable
	q3r_water textures/q3r_liquids/water_normal.tga 320 0.02 0.018
	q3r_waterColor 0.05 0.14 0.18 0.75
	q3r_waterFresnel 0.10 4
	q3r_waterSpecular 1.0
	{
		map textures/q3r_liquids/water.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.12 0.26 0.32 )
		alphaGen const 0.82
		tcMod scale 0.25 0.25
		tcMod scroll 0.006 0.009
	}
	{
		map textures/q3r_liquids/water.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.95 0.62 0.42 )
		alphaGen const 0.14
		tcMod scale 0.33 0.33
		tcMod scroll -0.005 0.007
	}
}

textures/q3r_25years/metal
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm SURF_METAL
	{
		map textures/base_trim/tin.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/rail
{
	qer_editorimage textures/q3r_metals/plate01.tga
	surfaceparm SURF_METAL
	{
		map textures/q3r_metals/plate01.tga
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/railpost
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm SURF_METAL
	{
		map textures/base_trim/tin.jpg
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/concrete
{
	qer_editorimage textures/q3r_road/concrete2.jpg
	q3map_lightmapSampleSize 24
	{
		map textures/q3r_road/concrete2.jpg
		rgbGen const ( 0.88 0.86 0.82 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/damface
{
	qer_editorimage textures/q3r_road/concrete2.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_road/concrete2.jpg
		rgbGen const ( 0.80 0.78 0.74 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/parapet
{
	qer_editorimage textures/q3r_road/concrete2.jpg
	surfaceparm trans
	{
		map textures/q3r_road/concrete2.jpg
		rgbGen const ( 0.95 0.93 0.88 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/deck
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_nonplanar
	q3map_lightmapMergable
	q3map_lightmapSampleOffset 4
	q3map_shadeAngle 30
	surfaceparm SURF_ASPHALT
	{
		map textures/q3r_road/asph02.jpg
		tcGen vector ( 0.0039063 0 0 ) ( 0 0.0039063 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/tunnelwall
{
	qer_editorimage textures/q3r_building/concrete02.jpg
	q3map_lightmapSampleSize 24
	{
		map textures/q3r_building/concrete02.jpg
		rgbGen const ( 0.85 0.82 0.78 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/portal
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	{
		map textures/q3r_dirt_grass/rock03.tga
		rgbGen const ( 0.90 0.84 0.74 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/portalframe
{
	qer_editorimage textures/q3r_25years/concrete.jpg
	{
		map textures/q3r_25years/concrete.jpg
		rgbGen const ( 0.82 0.80 0.76 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/capgrass
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	surfaceparm SURF_GRASS
	{
		map textures/q3r_dirt_grass/grass07.tga
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/caprock
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_shadeAngle 70
	{
		map textures/q3r_dirt_grass/rock03.tga
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/rockmass
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_shadeAngle 70
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_dirt_grass/rock03.tga
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/tunnellamp
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm nonsolid
	q3map_surfacelight 400
	q3map_lightRGB 1.0 0.85 0.6
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.0 0.85 0.6 )
	}
}

textures/q3r_25years/bldga
{
	qer_editorimage textures/q3r_building/stuccowin01.jpg
	{
		map textures/q3r_building/stuccowin01.jpg
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/bldgb
{
	qer_editorimage textures/q3r_building/stuccowin03.jpg
	{
		map textures/q3r_building/stuccowin03.jpg
		rgbGen const ( 0.85 0.80 0.72 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/bldgc
{
	qer_editorimage textures/q3r_building/stuccowin04.jpg
	{
		map textures/q3r_building/stuccowin04.jpg
		rgbGen const ( 0.80 0.82 0.86 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/bldgd
{
	qer_editorimage textures/q3r_building/stuccowin01.jpg
	{
		map textures/q3r_building/stuccowin01.jpg
		rgbGen const ( 0.78 0.70 0.62 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/roofflat
{
	qer_editorimage textures/q3r_road/concrete2.jpg
	{
		map textures/q3r_road/concrete2.jpg
		rgbGen const ( 0.55 0.55 0.56 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_brick_a
{
	qer_editorimage textures/q3r_25years/facade_brick_a.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_brick_a.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_brick_b
{
	qer_editorimage textures/q3r_25years/facade_brick_b.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_brick_b.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_pier_a
{
	qer_editorimage textures/q3r_25years/facade_pier_a.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_pier_a.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_pier_b
{
	qer_editorimage textures/q3r_25years/facade_pier_b.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_pier_b.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_concrete_a
{
	qer_editorimage textures/q3r_25years/facade_concrete_a.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_concrete_a.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_concrete_b
{
	qer_editorimage textures/q3r_25years/facade_concrete_b.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_concrete_b.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_glass
{
	qer_editorimage textures/q3r_25years/facade_glass.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_glass.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_tower_a
{
	qer_editorimage textures/q3r_25years/facade_tower_a.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_tower_a.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_tower_b
{
	qer_editorimage textures/q3r_25years/facade_tower_b.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_tower_b.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_tower_c
{
	qer_editorimage textures/q3r_25years/facade_tower_c.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_tower_c.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/facade_tower_d
{
	qer_editorimage textures/q3r_25years/facade_tower_d.jpg
	q3map_lightmapSampleSize 32
	{
		map textures/q3r_25years/facade_tower_d.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/unit_shop_0
{
	qer_editorimage textures/q3r_25years/unit_shop_0.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_0.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_0.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_1
{
	qer_editorimage textures/q3r_25years/unit_shop_1.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_1.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_1.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_2
{
	qer_editorimage textures/q3r_25years/unit_shop_2.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_2.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_2.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_3
{
	qer_editorimage textures/q3r_25years/unit_shop_3.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_3.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_3.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_4
{
	qer_editorimage textures/q3r_25years/unit_shop_4.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_4.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_4.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_5
{
	qer_editorimage textures/q3r_25years/unit_shop_5.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_5.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_5.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_6
{
	qer_editorimage textures/q3r_25years/unit_shop_6.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_6.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_6.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_7
{
	qer_editorimage textures/q3r_25years/unit_shop_7.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_7.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_7.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_8
{
	qer_editorimage textures/q3r_25years/unit_shop_8.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_8.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_8.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_9
{
	qer_editorimage textures/q3r_25years/unit_shop_9.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_9.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_9.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_10
{
	qer_editorimage textures/q3r_25years/unit_shop_10.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_10.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_10.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_11
{
	qer_editorimage textures/q3r_25years/unit_shop_11.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_11.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_11.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_12
{
	qer_editorimage textures/q3r_25years/unit_shop_12.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_12.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_12.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_13
{
	qer_editorimage textures/q3r_25years/unit_shop_13.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_13.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_13.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_14
{
	qer_editorimage textures/q3r_25years/unit_shop_14.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_14.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_14.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shop_15
{
	qer_editorimage textures/q3r_25years/unit_shop_15.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shop_15.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_shop_15.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_lobby_0
{
	qer_editorimage textures/q3r_25years/unit_lobby_0.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_lobby_0.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_lobby_0.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_lobby_1
{
	qer_editorimage textures/q3r_25years/unit_lobby_1.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_lobby_1.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_lobby_1.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_lobby_2
{
	qer_editorimage textures/q3r_25years/unit_lobby_2.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_lobby_2.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_25years/unit_lobby_2.jpg
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.17 0.11 )	// lit inside
	}
}

textures/q3r_25years/unit_shutter_0
{
	qer_editorimage textures/q3r_25years/unit_shutter_0.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shutter_0.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/unit_shutter_1
{
	qer_editorimage textures/q3r_25years/unit_shutter_1.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shutter_1.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/unit_shutter_2
{
	qer_editorimage textures/q3r_25years/unit_shutter_2.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_shutter_2.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/unit_wall_0
{
	qer_editorimage textures/q3r_25years/unit_wall_0.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_wall_0.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/unit_wall_1
{
	qer_editorimage textures/q3r_25years/unit_wall_1.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_wall_1.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/unit_garage
{
	qer_editorimage textures/q3r_25years/unit_garage.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/unit_garage.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/awning_red
{
	qer_editorimage textures/q3r_25years/awning_red.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/awning_red.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/awning_green
{
	qer_editorimage textures/q3r_25years/awning_green.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/awning_green.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/awning_blue
{
	qer_editorimage textures/q3r_25years/awning_blue.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/awning_blue.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/charger
{
	qer_editorimage textures/q3r_25years/charger.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/charger.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/chargerside
{
	qer_editorimage textures/q3r_25years/concrete.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/concrete.jpg
		rgbGen const ( 0.95 0.95 0.94 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/binbody
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm nonsolid
	{
		map textures/base_trim/tin.jpg
		rgbGen const ( 0.22 0.42 0.26 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/binlid
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm nonsolid
	{
		map textures/base_trim/tin.jpg
		rgbGen const ( 0.12 0.12 0.13 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/cornice
{
	qer_editorimage textures/q3r_25years/concrete.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 24
	{
		map textures/q3r_25years/concrete.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/roof
{
	qer_editorimage textures/q3r_25years/roof.jpg
	q3map_lightmapSampleSize 48
	{
		map textures/q3r_25years/roof.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/sidewalk
{
	qer_editorimage textures/q3r_25years/sidewalk.jpg
	surfaceparm nonsolid
	q3map_lightmapSampleSize 16
	{
		map textures/q3r_25years/sidewalk.jpg
		rgbGen const ( 0.70 0.68 0.66 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/kerb
{
	qer_editorimage textures/q3r_25years/concrete.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/concrete.jpg
		rgbGen const ( 0.90 0.90 0.88 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/metal_nonsolid
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm nonsolid
	{
		map textures/base_trim/tin.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/lamphead
{
	qer_editorimage textures/q3r_signage/white.jpg
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm nonsolid
	q3map_surfacelight 600
	q3map_lightRGB 1.0 0.82 0.55
	{
		map textures/q3r_signage/white.jpg
		rgbGen const ( 1.0 0.82 0.55 )
	}
}

textures/q3r_25years/f_concrete
{
	qer_editorimage textures/q3r_25years/concrete.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/concrete.jpg
		rgbGen const ( 0.86 0.85 0.82 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_seatfront
{
	qer_editorimage textures/q3r_25years/concrete.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/concrete.jpg
		rgbGen const ( 0.55 0.56 0.60 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_crowdtop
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

textures/q3r_25years/f_crowdrow1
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

textures/q3r_25years/f_crowdrow2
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

textures/q3r_25years/f_crowdrow3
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

textures/q3r_25years/f_crowdrow4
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

textures/q3r_25years/f_roof
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm nonsolid
	{
		map textures/base_trim/tin.jpg
		rgbGen const ( 0.75 0.76 0.80 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_metal
{
	qer_editorimage textures/base_trim/tin.jpg
	surfaceparm nonsolid
	{
		map textures/base_trim/tin.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_banner
{
	qer_editorimage textures/q3r_25years/banner_sf.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	{
		map textures/q3r_25years/banner_sf.jpg
		rgbGen const ( 0.9 0.86 0.8 )
	}
}

textures/q3r_25years/f_tent_red
{
	qer_editorimage textures/q3r_25years/tent_red.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/tent_red.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_tent_blue
{
	qer_editorimage textures/q3r_25years/tent_blue.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/tent_blue.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_tent_green
{
	qer_editorimage textures/q3r_25years/tent_green.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/tent_green.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_tent_yellow
{
	qer_editorimage textures/q3r_25years/tent_yellow.jpg
	surfaceparm nonsolid
	{
		map textures/q3r_25years/tent_yellow.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/f_flag_blue
{
	qer_editorimage textures/q3r_25years/flag_blue.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull disable
	deformVertexes wave 40 sin 0 3 0 0.9
	{
		map textures/q3r_25years/flag_blue.jpg
		rgbGen const ( 0.85 0.8 0.75 )
	}
}

textures/q3r_25years/f_flag_red
{
	qer_editorimage textures/q3r_25years/flag_red.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull disable
	deformVertexes wave 40 sin 0 3 0 0.9
	{
		map textures/q3r_25years/flag_red.jpg
		rgbGen const ( 0.85 0.8 0.75 )
	}
}

textures/q3r_25years/f_flag_green
{
	qer_editorimage textures/q3r_25years/flag_green.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull disable
	deformVertexes wave 40 sin 0 3 0 0.9
	{
		map textures/q3r_25years/flag_green.jpg
		rgbGen const ( 0.85 0.8 0.75 )
	}
}

textures/q3r_25years/f_flag_yellow
{
	qer_editorimage textures/q3r_25years/flag_yellow.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	cull disable
	deformVertexes wave 40 sin 0 3 0 0.9
	{
		map textures/q3r_25years/flag_yellow.jpg
		rgbGen const ( 0.85 0.8 0.75 )
	}
}

textures/q3r_25years/f_sign25
{
	qer_editorimage textures/q3r_25years/sign25.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	q3map_surfacelight 300
	q3map_lightRGB 1 0.55 0.2
	{
		map textures/q3r_25years/sign25.jpg
		rgbGen identity
	}
}

textures/q3r_25years/nonsolidcaulk
{
	qer_editorimage textures/common/caulk.tga
	surfaceparm nodraw
	surfaceparm nonsolid
	surfaceparm nolightmap
	surfaceparm nomarks
}

textures/q3r_25years/checker
{
	qer_editorimage textures/q3r_25years/checker.jpg
	{
		map textures/q3r_25years/checker.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/banner_sf
{
	qer_editorimage textures/q3r_25years/banner_sf.jpg
	{
		map textures/q3r_25years/banner_sf.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/boundary
{
	qer_editorimage textures/base_floor/concrete.jpg
	qer_trans 0.15
	// invisible but SOLID; trans lets light through
	surfaceparm nodraw
	surfaceparm nolightmap
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm noimpact
	surfaceparm detail
}

// ground: t_* parents on the brush sides (collision, friction); q3map2 draws
// ter_<layer> / ter_<a>to<b> from maps/q3r_25years_index.pcx. Layers: 0 grass, 1 gravel, 2 asphalt, 3 rock, 4 cliff, 5 sand, 6 forest

textures/q3r_25years/t_grass
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_indexed
	q3map_shadeAngle 120
	q3map_nonplanar
	surfaceparm SURF_GRASS
}

textures/q3r_25years/t_gravel
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_indexed
	q3map_shadeAngle 120
	q3map_nonplanar
	surfaceparm SURF_GRAVEL
}

textures/q3r_25years/t_asphalt
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_indexed
	q3map_shadeAngle 120
	q3map_nonplanar
	surfaceparm SURF_ASPHALT
}

textures/q3r_25years/t_rock
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_indexed
	q3map_shadeAngle 120
	q3map_nonplanar
}

textures/q3r_25years/t_sand
{
	qer_editorimage textures/dip_valley/sand.jpg
	q3map_indexed
	q3map_shadeAngle 120
	q3map_nonplanar
	surfaceparm SURF_SAND
}

textures/q3r_25years/ter_0
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_1
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/stones01.tga
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_2
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_road/asph02.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_3
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/rock03.tga
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_4
{
	qer_editorimage textures/q3r_dirt_grass/redrock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/redrock03.tga
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_5
{
	qer_editorimage textures/dip_valley/sand.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/dip_valley/sand.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_6
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_0to1
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/stones01.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_0to2
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/q3r_road/asph02.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_0to3
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/rock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_0to4
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/redrock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_0to5
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/dip_valley/sand.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_0to6
{
	qer_editorimage textures/q3r_dirt_grass/grass07.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/grass07.tga
		tcGen vector ( 0.0031250 0 0 ) ( 0 0.0031250 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/grass07.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_1to2
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/stones01.tga
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/q3r_road/asph02.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_1to3
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/stones01.tga
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/rock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_1to4
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/stones01.tga
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/redrock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_1to5
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/stones01.tga
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/dip_valley/sand.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_1to6
{
	qer_editorimage textures/q3r_dirt_grass/stones01.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/stones01.tga
		tcGen vector ( 0.0062500 0 0 ) ( 0 0.0062500 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/grass07.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_2to3
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_road/asph02.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_dirt_grass/rock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_2to4
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_road/asph02.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_dirt_grass/redrock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_2to5
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_road/asph02.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/dip_valley/sand.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_2to6
{
	qer_editorimage textures/q3r_road/asph02.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_road/asph02.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.60 0.60 0.62 )
	}
	{
		map textures/q3r_dirt_grass/grass07.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_3to4
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/rock03.tga
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_dirt_grass/redrock03.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_3to5
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/rock03.tga
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/dip_valley/sand.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_3to6
{
	qer_editorimage textures/q3r_dirt_grass/rock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/rock03.tga
		tcGen vector ( 0.0034722 0 0 ) ( 0 0.0034722 0 )
		rgbGen const ( 0.92 0.88 0.80 )
	}
	{
		map textures/q3r_dirt_grass/grass07.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_4to5
{
	qer_editorimage textures/q3r_dirt_grass/redrock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/redrock03.tga
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/dip_valley/sand.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_4to6
{
	qer_editorimage textures/q3r_dirt_grass/redrock03.tga
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/q3r_dirt_grass/redrock03.tga
		tcGen vector ( 0.0018490 0.0018490 0 ) ( 0 0 0.0026042 )
		rgbGen const ( 0.95 0.78 0.62 )
	}
	{
		map textures/q3r_dirt_grass/grass07.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_25years/ter_5to6
{
	qer_editorimage textures/dip_valley/sand.jpg
	q3map_shadeAngle 120
	q3map_lightmapSampleSize 24
	q3map_nonplanar
	{
		map textures/dip_valley/sand.jpg
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen identity
	}
	{
		map textures/q3r_dirt_grass/grass07.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen vertex
		tcGen vector ( 0.0039062 0 0 ) ( 0 0.0039062 0 )
		rgbGen const ( 0.62 0.66 0.46 )
	}
	{
		map textures/q3r_25years/macro.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcGen vector ( 0.00023 0 0 ) ( 0 0.00023 0 )
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

// stage 2 models: leaves alpha tested and vertex lit, rocks vertex lit
models/mapobjects/q3r_25years/leaf_beech
{
	qer_editorimage models/mapobjects/q3r_25years/leaf_beech.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm trans
	cull disable
	{
		map models/mapobjects/q3r_25years/leaf_beech.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/leaf_oak
{
	qer_editorimage models/mapobjects/q3r_25years/leaf_oak.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm trans
	cull disable
	{
		map models/mapobjects/q3r_25years/leaf_oak.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/leaf_spruce
{
	qer_editorimage models/mapobjects/q3r_25years/leaf_spruce.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm trans
	cull disable
	{
		map models/mapobjects/q3r_25years/leaf_spruce.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/sprite_beech
{
	qer_editorimage models/mapobjects/q3r_25years/sprite_beech.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm trans
	surfaceparm noimpact
	cull disable
	{
		map models/mapobjects/q3r_25years/sprite_beech.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/sprite_oak
{
	qer_editorimage models/mapobjects/q3r_25years/sprite_oak.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm trans
	surfaceparm noimpact
	cull disable
	{
		map models/mapobjects/q3r_25years/sprite_oak.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/sprite_spruce
{
	qer_editorimage models/mapobjects/q3r_25years/sprite_spruce.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	surfaceparm nolightmap
	surfaceparm trans
	surfaceparm noimpact
	cull disable
	{
		map models/mapobjects/q3r_25years/sprite_spruce.tga
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/bark
{
	qer_editorimage models/mapobjects/GR_trees/stamm.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	{
		map models/mapobjects/GR_trees/stamm.jpg
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/oakbark
{
	qer_editorimage models/mapobjects/oak/oakstamm.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	{
		map models/mapobjects/oak/oakstamm.jpg
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/rock_red
{
	qer_editorimage textures/q3r_25years/rock_red.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	{
		map textures/q3r_25years/rock_red.jpg
		rgbGen vertex
	}
}

models/mapobjects/q3r_25years/rock_grey
{
	qer_editorimage textures/q3r_25years/rock_grey.jpg
	surfaceparm nonsolid
	surfaceparm nolightmap
	{
		map textures/q3r_25years/rock_grey.jpg
		rgbGen vertex
	}
}
