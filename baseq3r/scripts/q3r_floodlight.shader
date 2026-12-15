// Floodlight Speedway - stage 1 blockout surfaces.
// Written by tools/maptools/make_floodlight.py. Compile with -custinfoparms.

textures/q3r_floodlight/asphalt
{
	qer_editorimage textures/q3r_road/asph02.jpg
	surfaceparm SURF_ASPHALT
	q3map_lightmapSampleSize 64
	{
		map textures/q3r_road/asph02.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/concrete
{
	qer_editorimage textures/q3r_road/concrete.jpg
	q3map_lightmapSampleSize 64
	{
		map textures/q3r_road/concrete.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/grass
{
	qer_editorimage textures/q3r_layout/lightgreen.jpg
	surfaceparm SURF_GRASS
	q3map_lightmapSampleSize 128
	{
		map textures/q3r_layout/lightgreen.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/hallwall
{
	qer_editorimage textures/q3r_layout/wall.jpg
	q3map_lightmapSampleSize 64
	{
		map textures/q3r_layout/wall.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/roof
{
	qer_editorimage textures/q3r_layout/ceiling.jpg
	q3map_lightmapSampleSize 128
	{
		map textures/q3r_layout/ceiling.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/steel
{
	qer_editorimage textures/q3r_layout/bridge.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_layout/bridge.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/crane
{
	qer_editorimage textures/q3r_layout/lift.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_layout/lift.jpg
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/container
{
	qer_editorimage textures/q3r_layout/white.jpg
	surfaceparm SURF_METAL
	{
		map textures/q3r_layout/white.jpg
		rgbGen const ( 0.72 0.36 0.14 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/barrier
{
	qer_editorimage textures/q3r_road/cement_redwhite.tga
	{
		map textures/q3r_road/cement_redwhite.tga
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/checker
{
	qer_editorimage textures/q3r_dirt_grass/checker01.tga
	surfaceparm nonsolid
	surfaceparm nomarks
	polygonOffset
	{
		map textures/q3r_dirt_grass/checker01.tga
		rgbGen identity
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/red
{
	qer_editorimage textures/q3r_layout/white.jpg
	{
		map textures/q3r_layout/white.jpg
		rgbGen const ( 0.80 0.18 0.14 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/blue
{
	qer_editorimage textures/q3r_layout/white.jpg
	{
		map textures/q3r_layout/white.jpg
		rgbGen const ( 0.16 0.34 0.82 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/green
{
	qer_editorimage textures/q3r_layout/white.jpg
	{
		map textures/q3r_layout/white.jpg
		rgbGen const ( 0.20 0.60 0.24 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

textures/q3r_floodlight/yellow
{
	qer_editorimage textures/q3r_layout/white.jpg
	{
		map textures/q3r_layout/white.jpg
		rgbGen const ( 0.94 0.74 0.10 )
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen identity
	}
}

