// q3r_sk1 "Canyon Cruise": the rock. Written by tools/maptools/make_canyoncruise.py.
// Non-planar with a shade angle so the faceted cliffs merge into few draw surfaces; the backdrop gets
// coarse lightmaps.

textures/q3r_canyoncruise/rock
{
	qer_editorimage textures/q3r_canyoncruise/rock.jpg
	q3map_nonplanar
	q3map_shadeAngle 40
	q3map_lightmapSampleSize 16
	surfaceparm nomarks
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/rock.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_canyoncruise/rock_wet
{
	qer_editorimage textures/q3r_canyoncruise/rock_wet.jpg
	q3map_nonplanar
	q3map_shadeAngle 40
	q3map_lightmapSampleSize 16
	surfaceparm nomarks
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/rock_wet.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_canyoncruise/ledge
{
	qer_editorimage textures/q3r_canyoncruise/ledge.jpg
	q3map_nonplanar
	q3map_shadeAngle 40
	q3map_lightmapSampleSize 16
	surfaceparm nomarks
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/ledge.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_canyoncruise/rock_far
{
	qer_editorimage textures/q3r_canyoncruise/rock.jpg
	q3map_nonplanar
	q3map_shadeAngle 60
	q3map_lightmapSampleSize 64
	surfaceparm nomarks
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/rock.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_canyoncruise/ledge_far
{
	qer_editorimage textures/q3r_canyoncruise/ledge.jpg
	q3map_nonplanar
	q3map_shadeAngle 60
	q3map_lightmapSampleSize 64
	surfaceparm nomarks
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/ledge.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_canyoncruise/waterfall
{
	qer_editorimage textures/q3r_liquids/waterfall_body.jpg
	qer_trans 0.7
	surfaceparm nonsolid
	surfaceparm trans
	surfaceparm nomarks
	surfaceparm nolightmap
	cull disable
	{
		map textures/q3r_liquids/waterfall_body.jpg
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.30 0.29 0.27 )
		alphaGen const 0.78
		tcMod turb 0 0.012 0 0.6
		tcMod scroll 0 -1.1
	}
	{
		map textures/q3r_liquids/waterfall_streaks.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen const ( 0.22 0.22 0.22 )
		tcMod scroll 0 -2.4
	}
	{
		map textures/q3r_liquids/waterfall_streaks.tga
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen const ( 0.14 0.16 0.18 )
		tcMod scale 1.3 0.8
		tcMod scroll 0.06 -1.7
	}
}
