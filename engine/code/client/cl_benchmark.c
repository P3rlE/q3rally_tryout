/*
===========================================================================
Copyright (C) 2026 Q3Rally Team (Per Thormann - q3rally@gmail.com)

This file is part of q3rally source code.

q3rally source code is free software; you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2 of the License,
or (at your option) any later version.

q3rally source code is distributed in the hope that it will be
useful, but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with q3rally; if not, write to the Free Software
Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA  02110-1301  USA
===========================================================================
*/
/*
The benchmark: "benchmark [demo]" plays a recorded race (demos/benchmark by
default) as a timedemo, as fast as the machine renders it, and measures every
frame in microseconds. Unlike a plain timedemo it steps the demo at 60 Hz
(cgame interpolates between the 20 Hz snapshots, like in a race), leaves
out the first second (textures and shaders still loading) and reports the
average, the 1% low and the 0.1% low (the frame rate over the slowest 1% and
0.1% of the frames), plus the GPU time per part of the frame where the
renderer can measure it (re.GpuTimers).

Results: printed, appended to benchmark.log in the home folder, and set in
cl_benchmarkResult ("avg low1 low01 frames vsync", or "aborted") and
cl_benchmarkGpu for the settings page; cl_benchmarkRuns counts finished
runs, so the page notices a new result. cl_benchmarkLabel (the preset, set
by the page) goes into the log.
*/

#include "client.h"

#define BENCH_MAX_FRAMES	65536
#define BENCH_WARMUP_FRAMES	60		// one second of demo time
#define BENCH_STEP_NUM		50		// 50/3 ms per frame: 60 Hz of demo time
#define BENCH_STEP_DEN		3

static struct {
	qboolean	active;
	int			frames;			// frames seen, warm-up included
	int			measured;		// durations stored
	long long	last;
	char		demo[MAX_QPATH];
	int			durations[BENCH_MAX_FRAMES];	// microseconds
} bench;

static cvar_t *cl_benchmarkDemo;
static cvar_t *cl_benchmarkLabel;

typedef struct {
	int		frames;
	double	seconds;
	double	average;		// frames per second
	double	low1;			// fps over the slowest 1% of the frames
	double	low01;			// fps over the slowest 0.1%
	double	worstMsec;
} benchStats_t;

static int Bench_CompareDescending( const void *a, const void *b ) {
	int x = *(const int *)a, y = *(const int *)b;

	return x < y ? 1 : x > y ? -1 : 0;
}

/*
==================
CL_BenchmarkStats

Statistics over frame durations in microseconds; sorts usec (slowest
first). The lows average the slowest frames (at least one) rather than
taking a single percentile, so one hitch counts but does not decide alone.
==================
*/
void CL_BenchmarkStats( int *usec, int count, benchStats_t *out ) {
	double total = 0.0, slow;
	int i, n;

	memset( out, 0, sizeof( *out ) );
	if ( count <= 0 ) {
		return;
	}
	for ( i = 0; i < count; i++ ) {
		total += usec[i];
	}
	qsort( usec, count, sizeof( usec[0] ), Bench_CompareDescending );

	out->frames = count;
	out->seconds = total / 1000000.0;
	out->average = total > 0 ? count * 1000000.0 / total : 0.0;
	out->worstMsec = usec[0] / 1000.0;

	n = ( count + 99 ) / 100;
	for ( slow = 0.0, i = 0; i < n; i++ ) {
		slow += usec[i];
	}
	out->low1 = slow > 0 ? n * 1000000.0 / slow : 0.0;

	n = ( count + 999 ) / 1000;
	for ( slow = 0.0, i = 0; i < n; i++ ) {
		slow += usec[i];
	}
	out->low01 = slow > 0 ? n * 1000000.0 / slow : 0.0;
}

qboolean CL_BenchmarkActive( void ) {
	return bench.active;
}

/*
==================
CL_BenchmarkDemoTime

Demo time of a timedemo frame: 50 ms per frame for a plain timedemo (one
snapshot each), 60 Hz for the benchmark.
==================
*/
int CL_BenchmarkDemoTime( int frames ) {
	if ( bench.active ) {
		return (int)( (long long)frames * BENCH_STEP_NUM / BENCH_STEP_DEN );
	}
	return frames * 50;
}

/*
==================
CL_BenchmarkFrame

Called once per rendered timedemo frame, before it is drawn.
==================
*/
void CL_BenchmarkFrame( void ) {
	long long now;

	if ( !bench.active ) {
		return;
	}
	now = Sys_Microseconds();
	if ( bench.frames == BENCH_WARMUP_FRAMES ) {
		re.GpuTimers( qtrue, NULL, 0 );
	} else if ( bench.frames > BENCH_WARMUP_FRAMES && bench.measured < BENCH_MAX_FRAMES ) {
		long long duration = now - bench.last;

		bench.durations[bench.measured++] = duration > 0x7fffffff ? 0x7fffffff : (int)duration;
	}
	bench.last = now;
	bench.frames++;
}

static void Bench_Stop( void ) {
	bench.active = qfalse;
	Cvar_Set( "timedemo", "0" );
}

/*
==================
CL_BenchmarkAbort

The run ended before the demo did (disconnect, error, a new map).
==================
*/
void CL_BenchmarkAbort( void ) {
	char gpu[2];

	if ( !bench.active ) {
		return;
	}
	re.GpuTimers( qfalse, gpu, sizeof( gpu ) );
	Bench_Stop();
	Cvar_Set( "cl_benchmarkResult", "aborted" );
	Cvar_Set( "cl_benchmarkGpu", "" );
	Cvar_SetValue( "cl_benchmarkRuns", Cvar_VariableIntegerValue( "cl_benchmarkRuns" ) + 1 );
	Com_Printf( "Benchmark aborted.\n" );
}

/*
==================
CL_BenchmarkCompleted

The demo ran through: report and log.
==================
*/
void CL_BenchmarkCompleted( void ) {
	benchStats_t stats;
	char gpu[MAX_CVAR_VALUE_STRING], line[MAX_STRING_CHARS], *s;
	qtime_t now;
	fileHandle_t f;
	int vsync;

	if ( !bench.active ) {
		return;
	}
	re.GpuTimers( qfalse, gpu, sizeof( gpu ) );
	Bench_Stop();

	if ( bench.measured < 10 ) {
		Cvar_Set( "cl_benchmarkResult", "aborted" );
		Cvar_Set( "cl_benchmarkGpu", "" );
		Cvar_SetValue( "cl_benchmarkRuns", Cvar_VariableIntegerValue( "cl_benchmarkRuns" ) + 1 );
		Com_Printf( "Benchmark: the demo %s is too short.\n", bench.demo );
		return;
	}
	CL_BenchmarkStats( bench.durations, bench.measured, &stats );
	vsync = Cvar_VariableIntegerValue( "r_swapInterval" ) ? 1 : 0;

	Cvar_Set( "cl_benchmarkResult", va( "%.1f %.1f %.1f %i %i", stats.average, stats.low1, stats.low01,
		stats.frames, vsync ) );
	Cvar_Set( "cl_benchmarkGpu", gpu );
	Cvar_SetValue( "cl_benchmarkRuns", Cvar_VariableIntegerValue( "cl_benchmarkRuns" ) + 1 );

	Com_Printf( "^3Benchmark^7 (%s, %i frames in %.1f s):\n", bench.demo, stats.frames, stats.seconds );
	Com_Printf( "  average %.1f fps, 1%% low %.1f fps, 0.1%% low %.1f fps, slowest frame %.1f ms\n",
		stats.average, stats.low1, stats.low01, stats.worstMsec );
	if ( gpu[0] ) {
		char list[MAX_CVAR_VALUE_STRING];

		Q_strncpyz( list, gpu, sizeof( list ) );
		for ( s = list; *s; s++ ) {
			if ( *s == ';' ) *s = ',';
		}
		Com_Printf( "  GPU ms per frame: %s\n", list );
	}
	if ( vsync ) {
		Com_Printf( "  VSync is on: the frame rate cannot rise above the display's refresh rate.\n" );
	}

	Com_RealTime( &now );
	Com_sprintf( line, sizeof( line ),
		"%04i-%02i-%02i %02i:%02i\t%s\t%s\t%s\t%ix%i\t%s\tvsync %i\tavg %.1f\t1%% low %.1f\t0.1%% low %.1f\tframes %i\tgpu %s\n",
		1900 + now.tm_year, 1 + now.tm_mon, now.tm_mday, now.tm_hour, now.tm_min,
		Cvar_VariableString( "version" ), cl_benchmarkLabel->string[0] ? cl_benchmarkLabel->string : "current",
		Cvar_VariableString( "cl_renderer" ), cls.glconfig.vidWidth, cls.glconfig.vidHeight,
		cls.glconfig.renderer_string, vsync, stats.average, stats.low1, stats.low01, stats.frames,
		gpu[0] ? gpu : "-" );
	f = FS_FOpenFileAppend( "benchmark.log" );
	if ( f ) {
		FS_Write( line, strlen( line ), f );
		FS_FCloseFile( f );
	}
}

/*
==================
CL_Benchmark_f

benchmark [demo]
==================
*/
static void CL_Benchmark_f( void ) {
	const char *name = Cmd_Argc() > 1 ? Cmd_Argv( 1 ) : cl_benchmarkDemo->string;
	char path[MAX_QPATH];

	Com_sprintf( path, sizeof( path ), "demos/%s.%s%d", name, DEMOEXT, com_protocol->integer );
	if ( FS_ReadFile( path, NULL ) <= 0 ) {
		Com_Printf( "Benchmark: %s not found.\n", path );
		Cvar_Set( "cl_benchmarkResult", "missing" );
		Cvar_SetValue( "cl_benchmarkRuns", Cvar_VariableIntegerValue( "cl_benchmarkRuns" ) + 1 );
		return;
	}

	CL_BenchmarkAbort();
	memset( &bench, 0, sizeof( bench ) );
	Q_strncpyz( bench.demo, name, sizeof( bench.demo ) );

	// "demo" disconnects first, which would abort this run: start
	// measuring when the demo is loaded (CL_BenchmarkStart)
	Cvar_Set( "cl_benchmarkPending", name );
	Cbuf_ExecuteText( EXEC_APPEND, va( "demo %s\n", name ) );
}

/*
==================
CL_BenchmarkStart

From CL_PlayDemo_f once the demo file is open: the pending run begins.
==================
*/
void CL_BenchmarkStart( const char *name ) {
	char pending[MAX_QPATH];

	Cvar_VariableStringBuffer( "cl_benchmarkPending", pending, sizeof( pending ) );
	if ( !pending[0] ) {
		return;
	}
	Cvar_Set( "cl_benchmarkPending", "" );
	if ( Q_stricmpn( name, pending, strlen( pending ) ) ) {
		return;		// a different demo was started meanwhile
	}
	memset( &bench, 0, sizeof( bench ) );
	Q_strncpyz( bench.demo, pending, sizeof( bench.demo ) );
	bench.active = qtrue;
	Cvar_Set( "timedemo", "1" );
}

void CL_BenchmarkInit( void ) {
	cl_benchmarkDemo = Cvar_Get( "cl_benchmarkDemo", "benchmark", 0 );
	Cvar_SetDescription( cl_benchmarkDemo, "Q3Rally: the demo the benchmark plays (demos/<name>)" );
	cl_benchmarkLabel = Cvar_Get( "cl_benchmarkLabel", "", CVAR_TEMP );
	Cvar_Get( "cl_benchmarkPending", "", CVAR_TEMP | CVAR_ROM );
	Cvar_Get( "cl_benchmarkResult", "", CVAR_TEMP | CVAR_ROM );
	Cvar_Get( "cl_benchmarkGpu", "", CVAR_TEMP | CVAR_ROM );
	Cvar_Get( "cl_benchmarkRuns", "0", CVAR_TEMP | CVAR_ROM );
	Cmd_AddCommand( "benchmark", CL_Benchmark_f );
}
