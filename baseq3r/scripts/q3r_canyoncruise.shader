// q3r_sk1 "Canyon Cruise": sandstone. Written by tools/maptools/make_canyoncruise.py.
// The rock is OBJ models (models/mapobjects/q3r_canyoncruise), baked into the BSP as lightmapped meta surfaces.

textures/q3r_canyoncruise/sandstone
{
	qer_editorimage textures/q3r_canyoncruise/sandstone.jpg
	q3map_forceMeta
	q3map_lightmapMergable
	q3map_lightmapSampleSize 16
	q3map_shadeAngle 65
	surfaceparm nonsolid
	surfaceparm nomarks
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/sandstone.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/strata.jpg
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		tcMod scale 0.1875 0.3
		rgbGen identity
	}
}

textures/q3r_canyoncruise/ledge
{
	qer_editorimage textures/q3r_canyoncruise/ledge.jpg
	q3map_forceMeta
	q3map_lightmapSampleSize 16
	q3map_shadeAngle 65
	surfaceparm nonsolid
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

textures/q3r_canyoncruise/plateau
{
	qer_editorimage textures/q3r_canyoncruise/plateau.jpg
	q3map_forceMeta
	q3map_lightmapSampleSize 64
	q3map_shadeAngle 80
	surfaceparm nonsolid
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/plateau.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_canyoncruise/block
{
	qer_editorimage textures/q3r_canyoncruise/sandstone.jpg
	q3map_lightmapSampleSize 16
	{
		map $lightmap
		rgbGen identity
	}
	{
		map textures/q3r_canyoncruise/sandstone.jpg
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}
