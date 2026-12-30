# 25 Years Circuit (q3r_25years)

Rundkurs zum 25. Geburtstag von Q3Rally (2002 – 2027): eine Runde durch alle
Landschaften der Mod, bei Sonnenuntergang. Erzeugt von `tools/maptools/make_25years.py`.

**Stand: Stufe 2.** Strecke, Gelände, Bauwerke, Checkpoints, Startaufstellung, Bot-Route
und AAS (Stufe 1), dazu Bäume und Felsen (Stufe 2). Fassadentexturen der Stadt, das
Festgelände am Ziel und das Feuerwerk folgen in den nächsten Stufen.

![Layout](25years_layout.png)

## Strecke

Rund 120.600 Units (etwa 5 km) pro Runde, Bots fahren sie in etwa 2:13, 3 Runden.
Größte Steigung 12,9 %, engster Radius 397 Units (Mittellinie).

| Abschnitt | Was passiert |
|---|---|
| Start | Start-/Zielgerade am See, Startaufstellung mit 8 Plätzen, Banner „25 YEARS OF Q3RALLY · 2002 – 2027“ |
| Wald | Mischwald aus Fichten, Buchen und Eichen |
| Canyon | rote Felswände, die Straße liegt im Einschnitt eines Tafelbergs; rote Felsbrocken, ein paar Kakteen |
| Tunnel | durch einen Bergrücken, Betonwände, Deckenlampen |
| Staumauer | über die Krone eines Staudamms, links der Stausee, rechts der Abhang ins Tal |
| Abfahrt | durch einen Einschnitt hinunter ins Tal |
| Stadt | die Straßen bilden von oben eine „25“: 228 Häuser mit 4 bis 14 Stockwerken, Straßenlaternen |
| Brücke | über den Fluss, der vom Staudamm zum See läuft |
| Allee | zurück zur Start-/Zielgeraden |

`rally_startfinish` mit 3 Runden, dazwischen 42 Checkpoints (`rally_checkpoint`,
spawnflags 4), gesetzt nach der Bot-Route wie bei Riviera Run (siehe
[riviera/README.md](../riviera/README.md)).

## Bäume und Felsen (Stufe 2)

`make_25years_models.py` erzeugt die Modelle in `models/mapobjects/q3r_25years/`:

- Felsbrocken als verformte Ikosaeder (320 Dreiecke): 5 aus rotem Sandstein für den Canyon,
  4 aus grauem Granit für Wald und Wiesen. Texturiert mit den Fels-Texturen des Geländes,
  eingefärbt (`rock_red.jpg`, `rock_grey.jpg`), weil das Vertexlicht der Modelle heller ist.
- Die Baummodelle aus `GR_trees` und `oak` und die gekreuzten Flächen von Timber Run, mit
  eigenen Shadernamen. Die Blätter sind die Texturen von Timber Run, im Farbton auf
  Sommergrün verschoben (Timber Run spielt im Herbst).

`make_25years.py` verteilt sie: Echte Baummodelle stehen bis 520 Units hinter dem
Seitenstreifen, weiter draußen bis 3200 Units gekreuzte Flächen. Im Waldabschnitt ist es dicht,
auf den Wiesen stehen Baumgruppen (Rauschfunktion), oben am Stausee Fichten. Alles steht
hinter den unsichtbaren Wänden, kein Auto kommt an einen Stamm. Frei bleiben Stadt,
Wasser, Flussufer, Tunnelportale, Staumauer, Brücke und das Land neben der
Start-/Zielgeraden (dort kommt in Stufe 3 das Festgelände hin). Im Canyon sitzen die
Felsbrocken halb versenkt in den Wänden neben der Straße, oben auf dem Plateau nur wenige,
dazu ein paar Kakteen.

Blätter werfen keine Schatten (kein `alphashadow`), Stämme und Felsen schon. Mit Blattschatten
wurde der Lichtlauf bei der tiefen Sonne und dem Himmelslicht viel langsamer. Der volle
Lichtlauf dauert in der Cloud (2 Kerne) jetzt etwa 70 Minuten.

## Bauen

```
python tools/maptools/make_25years_models.py
python tools/maptools/make_25years.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_25years.map
q3map2 ... -vis -saveprt -fast baseq3r/maps/q3r_25years.map
q3map2 ... -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_25years.map
```

Das AAS entsteht über die Proxy-Karte (siehe [aas_proxy.md](../aas_proxy.md)), hier mit
gröberer Toleranz; das AAS hat 21 MB. Im Spiel belegen die Routing-Tabellen der Bots damit
etwa 43 MB der Zone (Riviera Run: 26 MB). Neben der UI-QVM passte das nicht mehr in die alten
48 MB, deshalb ist `com_zoneMegs` jetzt standardmäßig 128. bspc braucht in der Cloud knapp
30 Minuten:

```
python tools/maptools/make_aas_proxy.py --above 32 --below 96 baseq3r/maps/q3r_25years.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -bsp -custinfoparms baseq3r/maps/q3r_25years_aasproxy.map
bspc -forcesidesvisible -optimize -bsp2aas baseq3r/maps/q3r_25years_aasproxy.bsp
python tools/maptools/make_aas_proxy.py --checksum baseq3r/maps/q3r_25years_aasproxy.aas baseq3r/maps/q3r_25years.bsp
```

Die Proxy-Karte hat über 230.000 Brush-Seiten, mehr als `Q3_MAX_MAP_BRUSHSIDES`
(0x40000) im bspc von TTimo (github.com/TTimo/bspc). Damit läuft ein Array über und
bspc stürzt in `Q3_FindVisibleBrushSides` ab. Gebaut wurde mit höheren Grenzen:
`Q3_MAX_MAP_BRUSHSIDES 0x100000` in `q3files.h`, `MAX_MAPFILE_PLANES 1048576` und
`MAX_MAPFILE_BRUSHES 131072` in `qbsp.h`.

`AAS_MAX_REACHABILITYSIZE` (262144, in `aas_store.h` und `be_aas_reach.c`) war bei einem
feineren Versuch ebenfalls zu klein; gebaut wurde mit 4194304.

## Bot-Test

4 Bots, 7 Minuten (`tools/bot_racing_benchmark.py --map q3r_25years --bots 4 --duration 420
--bot-thinktime 50 --skip-intro`): alle Bots fahren alle 42 Checkpoints und schließen
Runden ab, Rundenzeit etwa 2:13 (erste Runde mit dem Gedränge am Start etwa 2:20).
