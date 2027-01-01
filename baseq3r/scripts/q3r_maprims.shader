// Written by tools/maptools/make_parked_cars.py: rims of the map models.
// models/rims/paint takes the colour from the player entity; these have it built in.

models/rims/paint_1c1d20
{
	qer_editorimage models/rims/metal.tga
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/metal.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.110 0.114 0.125 )
	}
}

models/rims/paint_2c2d30
{
	qer_editorimage models/rims/metal.tga
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/metal.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.173 0.176 0.188 )
	}
}

models/rims/paint_c0c2c6
{
	qer_editorimage models/rims/metal.tga
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/metal.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.753 0.761 0.776 )
	}
}

models/rims/paint_e9e7e1
{
	qer_editorimage models/rims/metal.tga
	{
		map $dynamicreflection
		tcGen environment
		rgbGen lightingDiffuse
	}
	{
		map models/rims/metal.tga
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.914 0.906 0.882 )
	}
}

models/mapobjects/parked/rimface/aero5_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/aero5_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/aero5_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/blade5_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/blade5_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/blade5_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/cap10_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/cap10_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/cap10_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/concave6_1c1d20_lit
{
	qer_editorimage models/mapobjects/parked/rimface/concave6_1c1d20.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/concave6_1c1d20.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/curve5_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/curve5_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/curve5_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/mesh10_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/mesh10_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/mesh10_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/mini8_e9e7e1_lit
{
	qer_editorimage models/mapobjects/parked/rimface/mini8_e9e7e1.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/mini8_e9e7e1.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/project25_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/project25_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/project25_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/rally8_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/rally8_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/rally8_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/rally8_e9e7e1_lit
{
	qer_editorimage models/mapobjects/parked/rimface/rally8_e9e7e1.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/rally8_e9e7e1.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/snow5_1c1d20_lit
{
	qer_editorimage models/mapobjects/parked/rimface/snow5_1c1d20.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/snow5_1c1d20.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/split5_1c1d20_lit
{
	qer_editorimage models/mapobjects/parked/rimface/split5_1c1d20.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/split5_1c1d20.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/spoke10_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/spoke10_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/spoke10_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/steel_1c1d20_lit
{
	qer_editorimage models/mapobjects/parked/rimface/steel_1c1d20.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/steel_1c1d20.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/steel_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/steel_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/steel_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/tear5_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/tear5_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/tear5_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/turbine_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/turbine_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/turbine_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/turbine_e9e7e1_lit
{
	qer_editorimage models/mapobjects/parked/rimface/turbine_e9e7e1.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/turbine_e9e7e1.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/twist5_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/twist5_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/twist5_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/wire_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/wire_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/wire_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}

models/mapobjects/parked/rimface/y5_c0c2c6_lit
{
	qer_editorimage models/mapobjects/parked/rimface/y5_c0c2c6.tga
	cull disable
	{
		map models/mapobjects/parked/rimface/y5_c0c2c6.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}
