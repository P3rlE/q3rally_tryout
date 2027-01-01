# CPU-Zeit der Kollision (Januar 2027)

Anlass: Im LOD-Lauf auf Pers Rechner (RTX 5050, 8 Autos) brauchte 25 Years Circuit
viel CPU-Zeit. Das cgame brauchte etwa 4,5 ms pro Frame, in Night City 2,5 ms. Das Spielmodul
brauchte 7–10 ms pro Serverframe, in Night City 2–3 ms.

## Ursache 1: Blätter mit Hunderten von Brushes

Fast alle Aufrufe im Spielmodul kamen aus der Autophysik (`PM_DriveMove` →
`PM_Trace_Points` → Traces und Punkttests). Die Zeit ging in `CM_TraceThroughLeaf`
und `CM_PointContents`: Beide gehen jeden Brush des BSP-Blatts durch und prüfen
seine Grenzen.

Die generierten Maps bestehen fast ganz aus Detail-Brushes. Die teilen den
BSP-Baum nicht, also landen sie in wenigen großen Blättern:

| Map | Brushes | Blätter | Brushes pro Blatt (Mittel / max) |
|---|---|---|---|
| 25 Years Circuit | 98 779 | 644 | 297 / 1 972 |
| Cooling Tower | 2 747 | 9 | 322 / 1 922 |
| Fahrschule (school_01–08) | 1 200–1 900 | 9–26 | bis 1 825 |
| Crossroads | 44 925 | 2 049 | 65 / 517 |
| Timber Run | 36 407 | 405 | 91 / 540 |
| Riviera Run | 29 033 | 4 574 | 13 / 564 |
| Night City (zum Vergleich) | 1 341 | 2 225 | 1,3 / 14 |

Die Engine baut jetzt beim Laden für jedes Blatt mit 32 Brushes oder mehr einen
kleinen Hüllkörperbaum (`CM_BuildLeafBrushTrees` in `cm_load.c`). Traces,
Lagetests, Punkttests und `CM_BoxBrushes` holen die Kandidaten aus dem Baum
(`CM_LeafBrushCandidates` in `cm_test.c`) und prüfen sie in der alten Reihenfolge.
Das Ergebnis ist Bit für Bit gleich. Das wurde mit einem Prüf-Build getestet, der
jede Abfrage zweimal rechnete (mit und ohne Baum) und die Ergebnisse verglich: mehr
als 4 Millionen Traces und Punkttests auf 25 Years, Cooling Tower und der
Fahrschule, ohne Abweichung. Der Baum kostet auf 25 Years etwa 4 MB Hunk.

Ein kleinerer `_blocksize` (512 statt 2048) in 25 Years bringt für die Kollision
dasselbe (3,0 statt 13,4 ms). Dafür müssten die Map und das Licht neu kompiliert
und die Fahrbahn an den Blockgrenzen neu geprüft werden. Der Baum in der Engine
hilft allen Maps ohne Neukompilieren.

## Ursache 2: Checkpoints in der Vorhersage

Das cgame sagt die eigene Fahrt vorher. Dabei prüft es jeden Trace und jeden Punkttest
gegen alle festen Entities im Snapshot. Checkpoints, Start und Ziel werden an alle
Clients gesendet (`SVF_BROADCAST`) und zählten als feste Brush-Modelle. Auf
25 Years liefen so pro Trace 43 Modell-Traces, die nie etwas treffen konnten,
denn kein Checkpoint-Brush ist fest. `CG_BuildSolidList` lässt sie jetzt weg.
`tests/test_checkpoint_brushes.py` prüft, dass keine Map einen festen
Checkpoint-Brush hat.

## Messung

Dedizierter Server in der Cloud (2 Kerne, langsamer als Pers Rechner), 7 Bots
angehalten auf der Startaufstellung wie im LOD-Lauf, Spielzeit pro Serverframe in ms
(`com_speeds`):

| Map | vorher | nachher |
|---|---|---|
| 25 Years Circuit | 12,2 | 3,4 |
| Cooling Tower (Autoball) | 14,0 | 2,8 |
| Fahrschule Lektion 8 | 15,7 | 4,1 |
| Crossroads (CTF4) | 8,3 | 3,2 |
| Rooftop Arena (Autoball) | 7,1 | 5,2 |
| Riviera Run | 5,0 | 2,2 |
| Timber Run | 4,7 | 2,5 |
| David5 | 4,0 | 1,8 |
| Funland | 2,6 | 1,9 |
| Canyon Rush | 2,2 | 1,4 |
| Floodlight Speedway | 2,2 | 1,5 |
| Dominate the City | 2,3 | 1,8 |
| Mesa King | 2,4 | 2,4 |
| David4, Figure of 8, Canyon Cruise, P25 Arena, Ridge Pass, Trophy Square, Industrial Crossfire | 1,2–2,1 | 1,1–2,1 |
| Night City, Downtown (Vergleich) | 0,7 / 1,0 | 0,6 / 0,9 |

Einzelwerte schwanken um etwa 0,5 ms, je nachdem, wo die Bots stehen.

Client (llvmpipe, 320x180, 7 Bots, Stelle in der Stadt von 25 Years), cgame-Anteil
`cl` pro Frame: 25 Years 24,0 → 4,9 ms, Night City 5,4 → 3,1 ms.

Pers Rechner (RTX 5050 Laptop, 1920x1080, `shadowbench_lod`, 8 Autos, Mittel aller
Läufe) vor und nach #1755:

| | Night City vorher | nachher | 25 Years vorher | nachher |
|---|---|---|---|---|
| cgame (`cl`) pro Frame | 2,4 ms | 2,0 ms | 4,4 ms | 2,4 ms |
| Spielmodul pro Serverframe | 2,4 ms | 2,3 ms | 7,7 ms | 4,1 ms |
| CPU-Zeit pro Frame | 3,8 ms | 3,3 ms | 9,5 ms | 6,0 ms |
| Frame gesamt | 10,8 ms | 10,9 ms | 21,2 ms | 20,6 ms |

Die CPU spart in 25 Years 3,5 ms pro Frame, das Bild wird aber nur 0,7 ms schneller
(47 → 49 FPS). Die GPU begrenzt dort; die gesparte Zeit wartet die CPU jetzt auf sie
(`bk` 11,7 → 14,6 ms).

## Was bleibt

- Rooftop Arena: Die Autos stehen dicht zwischen vielen kleinen Brushes.
  Die Zeit geht dort in echte Brush-Tests, nicht mehr in die Suche.
- 25 Years bleibt auf der GPU die teuerste Map (die Stadt selbst, siehe
  `docs/renderer/licht_und_schatten.md` Abschnitt 7.1).
