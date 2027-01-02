"""The benchmark (engine/code/client/cl_benchmark.c, ui_rally_benchmark.c).

The statistics run as C on made-up frame times; the rest checks the wiring:
the shipped recording, the demo stepping and the settings page.
"""
import re
import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLIENT = ROOT / "engine/code/client/cl_benchmark.c"


def section(source, start, end):
    return source[source.index(start):source.index(end, source.index(start))]


def run_c(harness):
    with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
        c = pathlib.Path(directory) / "bench.c"
        exe = c.with_suffix(".exe")
        c.write_text(harness)
        subprocess.run([shutil.which("gcc") or "C:/msys64/mingw64/bin/gcc.exe", str(c), "-o", str(exe)], check=True)
        return subprocess.run([str(exe)], check=True, timeout=5, capture_output=True, text=True).stdout


def test_benchmark_statistics_average_and_lows():
    source = CLIENT.read_text()
    code = section(source, "typedef struct {\n\tint\t\tframes;", "qboolean CL_BenchmarkActive(")
    harness = r"""
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
""" + code + r"""
static int close_to(double a, double b) { return fabs(a - b) < 0.01; }
int main(void) {
    static int usec[2000];
    benchStats_t s;
    int i;
    /* 1980 frames of 10 ms, 20 of 40 ms: the slowest 1% are the 40 ms ones */
    for (i = 0; i < 2000; i++) usec[i] = i % 100 == 7 ? 40000 : 10000;
    CL_BenchmarkStats(usec, 2000, &s);
    assert(s.frames == 2000);
    assert(close_to(s.seconds, 20.6));
    assert(close_to(s.average, 2000 / 20.6));
    assert(close_to(s.low1, 25.0));
    assert(close_to(s.low01, 25.0));
    assert(close_to(s.worstMsec, 40.0));
    /* one hitch of 200 ms among 999 frames of 5 ms: it alone is the 0.1% low
       (one frame), and it is diluted in the 1% low (ten frames) */
    for (i = 0; i < 1000; i++) usec[i] = 5000;
    usec[500] = 200000;
    CL_BenchmarkStats(usec, 1000, &s);
    assert(close_to(s.low01, 5.0));
    assert(close_to(s.low1, 10 * 1000000.0 / 245000));
    assert(s.low1 > s.low01);
    /* fewer than 100 frames: the slowest single frame */
    for (i = 0; i < 10; i++) usec[i] = 1000 * (i + 1);
    CL_BenchmarkStats(usec, 10, &s);
    assert(close_to(s.low1, 100.0) && close_to(s.low01, 100.0));
    CL_BenchmarkStats(usec, 0, &s);
    assert(s.frames == 0 && s.average == 0.0);
    puts("ok");
    return 0;
}
"""
    assert run_c(harness).strip() == "ok"


def test_benchmark_steps_the_demo_at_60_hz_and_plain_timedemo_at_50_ms():
    source = CLIENT.read_text()
    assert "#define BENCH_STEP_NUM\t\t50" in source and "#define BENCH_STEP_DEN\t\t3" in source
    assert "return frames * 50;" in source
    cgame = (ROOT / "engine/code/client/cl_cgame.c").read_text()
    assert "cl.serverTime = clc.timeDemoBaseTime + CL_BenchmarkDemoTime( clc.timeDemoFrames );" in cgame


def test_benchmark_recordings_ship_and_are_listed():
    source = CLIENT.read_text()
    assert 'Cvar_Get( "cl_benchmarkDemo", "benchmark benchmark_sun", 0 )' in source
    inventory = (ROOT / "docs/assets/lizenz_dateien.csv").read_text()
    for name in ("benchmark", "benchmark_sun"):
        demo = ROOT / f"baseq3r/demos/{name}.dm_71"
        assert demo.is_file() and demo.stat().st_size > 30000
        assert f"demos/{name}.dm_71,{demo.stat().st_size}," in inventory


def test_benchmark_reports_snapshot_frames_and_writes_every_frame():
    source = CLIENT.read_text()
    assert "bench.snapshot[bench.measured] = message != bench.lastMessage;" in source
    assert 'FS_FOpenFileWrite( "benchmark_frames.csv" )' in source
    assert '"recording,frame,usec,snapshot\\n"' in source


def test_gpu_timers_tell_the_views_apart():
    backend = (ROOT / "engine/code/renderergl2/tr_backend.c").read_text()
    assert '"car reflection", "water", "cube maps", "depth prepass", "main view", "rear view", "minimap", "post"' in backend
    assert "view->or.axis[0][2] < -0.9f ? GT_MINIMAP : GT_REAR" in backend


def test_benchmark_page_is_on_the_graphics_settings():
    graphics = (ROOT / "engine/code/q3_ui/ui_advanced_graphics.c").read_text()
    assert '{ "Benchmark", UI_BenchmarkMenu, qfalse }' in graphics
    setup = (ROOT / "engine/code/q3_ui/ui_setup.c").read_text()
    assert "*page = CONFIG_PAGE_BENCHMARK" in setup
    assert "UI_WebBenchmarkDescription()" in setup
    config = (ROOT / "engine/code/q3_ui/ui_rally_config.c").read_text()
    header = (ROOT / "engine/code/q3_ui/ui_local.h").read_text()
    pages = dict(re.findall(r"^#define\s+(CONFIG_PAGE_\w+)\s+(\d+)", header, re.M))
    last_page = re.search(r"^#define\s+CONFIG_LAST_PAGE\s+(CONFIG_PAGE_\w+)", config, re.M).group(1)
    assert int(pages["CONFIG_PAGE_BENCHMARK"]) <= int(pages[last_page])
    page = (ROOT / "engine/code/q3_ui/ui_rally_benchmark.c").read_text()
    # the presets run with VSync off and the settings come back afterwards
    assert 'trap_Cvar_Set( "r_swapInterval", "0" );' in page
    assert '"writeconfig " BENCH_RESTORE_CFG' in page and '"exec " BENCH_RESTORE_CFG' in page


def test_small_views_are_drawn_cheaper():
    scene = (ROOT / "engine/code/renderergl2/tr_scene.c").read_text(encoding="latin-1")
    assert "tr.refdef.width < glConfig.vidWidth / 2" in scene and "parms.flags |= VPF_SMALLVIEW" in scene
    backend = (ROOT / "engine/code/renderergl2/tr_backend.c").read_text(encoding="latin-1")
    # no depth prepass in the small views and the car reflection
    assert "!(backEnd.viewParms.flags & (VPF_SMALLVIEW | VPF_CARREFLECT))" in backend
    # the GPU timers count the triangles too, after a '#'
    assert 'Q_strcat( report, size, "#" );' in backend
    client = (ROOT / "engine/code/client/cl_benchmark.c").read_text(encoding="latin-1")
    assert "GPU k triangles per frame: " in client
    init = (ROOT / "engine/code/renderergl2/tr_init.c").read_text(encoding="latin-1")
    for cvar, value in (("r_smallViewMinSize", "4"), ("r_smallViewDistance", "0"), ("r_waterReflectMinSize", "2")):
        assert f'ri.Cvar_Get( "{cvar}", "{value}", CVAR_ARCHIVE )' in init


def test_small_views_are_drawn_less_often():
    scene = (ROOT / "engine/code/renderergl2/tr_scene.c").read_text(encoding="latin-1")
    assert "static qboolean R_SmallViewFromCache( const refdef_t *fd, int *save )" in scene
    assert "fd->viewaxis[0][2] < -0.9f ? r_minimapRate->value : r_rearViewRate->value" in scene
    # a view shown from the cache ends the scene at once; a drawn one is saved after post-processing
    assert "R_AddSmallViewCacheCmd( box, 0 );" in scene
    assert scene.index("R_AddPostProcessCmd();") < scene.index("R_AddSmallViewCacheCmd( tr.smallViews[saveSlot].box, 1 );")
    backend = (ROOT / "engine/code/renderergl2/tr_backend.c").read_text(encoding="latin-1")
    assert "case RC_SMALLVIEW_CACHE:" in backend
    init = (ROOT / "engine/code/renderergl2/tr_init.c").read_text(encoding="latin-1")
    assert 'ri.Cvar_Get( "r_rearViewRate", "40", CVAR_ARCHIVE )' in init
    assert 'ri.Cvar_Get( "r_minimapRate", "20", CVAR_ARCHIVE )' in init
    bench = (ROOT / "tools/render_bench/make_shadowbench.py").read_text()
    assert '("everyframe", {"r_rearViewRate": "0", "r_minimapRate": "0"})' in bench


def test_small_view_cache_leaves_2d_drawing_intact():
    backend = (ROOT / "engine/code/renderergl2/tr_backend.c").read_text(encoding="latin-1")
    body = backend[backend.index("static const void *RB_SmallViewCache"):backend.index("RB_PostProcess\n")]
    # a new surface for the next 2D picture, and the full-screen 2D setup again (the blit
    # leaves the scissor on the view); without both the HUD flickered
    assert "tess.shader = NULL;" in body
    assert "backEnd.projection2D = qfalse;" in body


def test_one_shadow_filter_for_all_lights():
    glsl = ROOT / "engine/code/renderergl2/glsl"
    common = (glsl / "shadowfilter_fp.glsl").read_text()
    assert "float SF_Shadow(sampler2D map" in common and "vec4 SF_OrthoProj(mat4 mvp" in common
    # the broken random() (mod instead of fract) is gone
    assert "mod( 123456789." not in (glsl / "shadowmask_fp.glsl").read_text()
    for name in ("shadowmask", "lampshadow", "spotlight"):
        assert "SF_Shadow(" in (glsl / f"{name}_fp.glsl").read_text(), name
    loader = (ROOT / "engine/code/renderergl2/tr_glsl.c").read_text(encoding="latin-1")
    assert '!strcmp(name, "shadowmask") || !strcmp(name, "lampshadow") || !strcmp(name, "spotlight")' in loader
    assert "$(B)/renderergl2/glsl/shadowfilter_fp.o" in (ROOT / "engine/Makefile").read_text()
    main = (ROOT / "engine/code/renderergl2/tr_main.c").read_text(encoding="latin-1")
    assert "#define SPOT_FADE_MSEC\t\t300" in main
    assert "dl->spotShadowFade = tr.spotSlots[s].fade;" in main


def test_light_stage3_part1():
    r = ROOT / "engine/code/renderergl2"
    shade = (r / "tr_shade.c").read_text(encoding="latin-1")
    assert "( st->bundle[0].tcGen == TCGEN_TEXTURE || st->bundle[0].tcGen == TCGEN_VECTOR )" in shade
    assert "u_TCGen0 == TCGEN_VECTOR" in (r / "glsl/spotlight_vp.glsl").read_text()
    main = (r / "tr_main.c").read_text(encoding="latin-1")
    assert "void R_SoftenBlobShadows( void )" in main and 'Q_stricmp( sh->name, "markShadow" )' in main
    assert "R_SoftenBlobShadows();" in (r / "tr_scene.c").read_text(encoding="latin-1")
    assert "float SF_MapLit(sampler2DShadow map" in (r / "glsl/shadowfilter_fp.glsl").read_text()
    for name in ("shadowmask", "lampshadow"):
        text = (r / f"glsl/{name}_fp.glsl").read_text()
        assert "SF_MapLit(" in text and "* 2.0, 0.0, 1.0)" not in text, name
