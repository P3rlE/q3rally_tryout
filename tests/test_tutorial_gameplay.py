"""Check the tutorial's checkpoint and NOS rules without starting the game."""

from test_plate_and_menu_regressions import CODE, compile_run
from test_race_feedback import function


def test_tutorial_checkpoints_and_nos():
    source = (CODE / "game/g_rally_tutorial.c").read_text()
    mapents = (CODE / "game/g_rally_mapents.c").read_text()
    harness = r'''
#include "game/g_local.h"
#include <assert.h>

level_locals_t level;
vmCvar_t g_developer;
gentity_t g_entities[MAX_GENTITIES];
float CP_M_2_QU = CP_FT_2_QU / CP_FT_2_M;
static int successes, retries;

void Touch_Checkpoint(gentity_t *gate, gentity_t *car, trace_t *trace);
void QDECL G_Printf(const char *format, ...) {}
char *QDECL va(char *format, ...) { return ""; }
int G_SoundIndex(char *name) { return 0; }
void trap_SendServerCommand(int client, const char *text) {}
void Rally_PlayerAnnouncerSound(gentity_t *gate, gentity_t *car, int sound) {}
static void G_RallyCompleteCleanSegment(gentity_t *car) {}
static void G_RallyRecordSplitTime(gentity_t *car, int time) {}
static void G_RallyWarnMissedCheckpoint(gentity_t *gate, gentity_t *car) {}
static void G_Lesson_Measure(gentity_t *trigger, gentity_t *car, float kmh) {}
void G_UseTargets(gentity_t *ent, gentity_t *car) { ++successes; }
void G_UseTargets2(gentity_t *ent, gentity_t *car) {
    if (ent->touch == Touch_Checkpoint) {
        assert(car->number == ent->number + 1);
        ++successes;
    } else {
        ++retries;
    }
}
'''
    harness += "\n".join(
        line for line in (source + "\n" + mapents).splitlines()
        if line.startswith(("#define TUT_SF_STOP", "#define TUT_SF_LIGHTS",
                            "#define TUT_SF_TURBO", "#define TUT_SF_REAR", "#define CHECKPOINT_"))
    ) + "\n"
    for filename, marker in (
        (mapents, "void Touch_Checkpoint ("),
        (source, "static float G_Tutorial_Kmh("),
        (source, "static void G_Tutorial_Fail("),
        (source, "static void Touch_TriggerTutorial("),
    ):
        harness += function(filename, marker) + "\n"
    harness += r'''
int main(void) {
    static gclient_t client;
    static gentity_t checkpoint, nosGate;
    gentity_t *car = &g_entities[0];
    car->client = &client;
    client.ps.stats[STAT_HEALTH] = 100;
    checkpoint.number = 9;
    checkpoint.touch = Touch_Checkpoint;
    checkpoint.spawnflags = CHECKPOINT_SILENT;
    level.tutorial = qtrue;
    level.time = 1000;

    car->number = 8;
    Touch_Checkpoint(&checkpoint, car, NULL);
    assert(successes == 0 && car->number == 8);
    car->number = 9;
    Touch_Checkpoint(&checkpoint, car, NULL);
    assert(successes == 1 && car->number == 10);
    level.time += 1000;
    Touch_Checkpoint(&checkpoint, car, NULL);
    assert(successes == 1);

    level.tutorial = qfalse;
    car->number = 9;
    Touch_Checkpoint(&checkpoint, car, NULL);
    assert(successes == 1 && car->number == 10);

    level.tutorial = qtrue;
    nosGate.spawnflags = TUT_SF_TURBO;
    nosGate.tutorialMin = 90.0f;
    nosGate.touch = Touch_TriggerTutorial;
    client.ps.velocity[0] = 95.0f * CP_M_2_QU / 3.6f;
    Touch_TriggerTutorial(&nosGate, car, NULL);
    assert(successes == 1 && retries == 1 && nosGate.touch);
    level.time += 1000;
    client.ps.powerups[PW_TURBO] = level.time + 2500;
    client.ps.velocity[0] = 85.0f * CP_M_2_QU / 3.6f;
    Touch_TriggerTutorial(&nosGate, car, NULL);
    assert(successes == 1 && retries == 2 && nosGate.touch);
    level.time += 1000;
    client.ps.velocity[0] = 95.0f * CP_M_2_QU / 3.6f;
    Touch_TriggerTutorial(&nosGate, car, NULL);
    assert(successes == 2 && retries == 2 && !nosGate.touch);

    /* a REAR gate does not fire on touch */
    nosGate.spawnflags = TUT_SF_REAR;
    nosGate.touch = Touch_TriggerTutorial;
    Touch_TriggerTutorial(&nosGate, car, NULL);
    assert(successes == 2 && retries == 2 && nosGate.touch);
    return 0;
}
'''
    compile_run(harness)


def test_rear_weapon_gate_fires_once_where_the_car_stands():
    source = (CODE / "game/g_rally_tutorial.c").read_text()
    harness = r'''
#include "game/g_local.h"
#include <assert.h>

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static int fired;
int Q_stricmp(const char *a, const char *b) { return strcmp(a, b); }
void G_UseTargets(gentity_t *ent, gentity_t *car) { ++fired; }
static void Touch(gentity_t *self, gentity_t *other, trace_t *trace) {}
'''
    harness += "\n".join(line for line in source.splitlines() if line.startswith("#define TUT_SF_REAR")) + "\n"
    harness += function(source, "void G_Tutorial_RearFire(") + "\n"
    harness += r'''
int main(void) {
    static gclient_t client;
    gentity_t *car = &g_entities[0], *gate = &g_entities[MAX_CLIENTS], *other = &g_entities[MAX_CLIENTS + 1];
    car->client = &client;
    level.tutorial = qtrue;
    level.num_entities = MAX_CLIENTS + 2;
    gate->inuse = other->inuse = qtrue;
    gate->classname = other->classname = "trigger_tutorial";
    gate->spawnflags = TUT_SF_REAR;
    other->spawnflags = 0;
    gate->touch = other->touch = Touch;
    VectorSet(gate->r.absmin, 0, 0, 0);
    VectorSet(gate->r.absmax, 100, 100, 100);
    VectorSet(other->r.absmin, 0, 0, 0);
    VectorSet(other->r.absmax, 100, 100, 100);

    VectorSet(client.ps.origin, 200, 50, 50);   /* outside: nothing */
    G_Tutorial_RearFire(car);
    assert(fired == 0 && gate->touch);
    VectorSet(client.ps.origin, 50, 50, 50);    /* inside: once, and only the REAR gate */
    G_Tutorial_RearFire(car);
    assert(fired == 1 && !gate->touch && other->touch);
    G_Tutorial_RearFire(car);
    assert(fired == 1);
    return 0;
}
'''
    compile_run(harness)


def test_continue_uses_input_without_drawing():
    hud = (CODE / "cgame/cg_hud_modern.c").read_text()
    harness = r'''
#include "cgame/cg_local.h"
#include <assert.h>

cgs_t cgs;
cg_t cg;
#define MH_TUT_DONE 1
static struct {
    qboolean valid, leaving, dismissed, fireUp;
    int state, shownAt;
} mhTut;
static int buttons, requests;
static struct { qboolean valid; } mhLesson;     /* the driving school: not a lesson here */
static void MH_LessonFrame(void) {}

int trap_Key_GetCatcher(void) { return 0; }
int trap_GetCurrentCmdNumber(void) { return 0; }
qboolean trap_GetUserCmd(int number, usercmd_t *cmd) {
    cmd->buttons = buttons;
    return qtrue;
}
void trap_SendClientCommand(const char *command) {
    assert(!strcmp(command, "tutnext"));
    ++requests;
}
'''
    harness += function(hud, "void CG_ModernHUD_TutorialFrame(") + "\n"
    harness += r'''
int main(void) {
    cgs.tutorial = mhTut.valid = qtrue;
    mhTut.state = MH_TUT_DONE;
    mhTut.shownAt = 1000;
    cg.time = 2000;
    buttons = BUTTON_ATTACK;
    CG_ModernHUD_TutorialFrame();
    assert(requests == 0);
    buttons = 0;
    CG_ModernHUD_TutorialFrame();
    buttons = BUTTON_ATTACK;
    CG_ModernHUD_TutorialFrame();
    CG_ModernHUD_TutorialFrame();
    assert(requests == 1 && mhTut.dismissed);
    return 0;
}
'''
    compile_run(harness)
