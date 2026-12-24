// Hot Potato: the bomb cgame floats over the carrier (cg_hotpotato.c).
// Model and textures: tools/hotpotato/make_hotpotato_assets.py.

models/hotpotato/bomb_body
{
	qer_editorimage models/hotpotato/bomb_body.tga
	{
		map models/hotpotato/bomb_body.tga
		rgbGen lightingDiffuse
	}
	{
		map models/mapobjects/koth/crown_env.tga
		tcGen environment
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.22 0.22 0.24 )
	}
}

models/hotpotato/bomb_cap
{
	qer_editorimage models/hotpotato/bomb_cap.tga
	{
		map models/hotpotato/bomb_cap.tga
		rgbGen lightingDiffuse
	}
	{
		map models/mapobjects/koth/crown_env.tga
		tcGen environment
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.5 0.38 0.16 )
	}
}

models/hotpotato/bomb_fuse
{
	qer_editorimage models/hotpotato/bomb_fuse.tga
	cull none
	{
		map models/hotpotato/bomb_fuse.tga
		rgbGen lightingDiffuse
	}
}
