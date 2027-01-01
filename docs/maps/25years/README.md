# 25 Years Circuit (q3r_25years)

Rundkurs zum 25. Geburtstag von Q3Rally (2002 – 2027): eine Runde durch alle
Landschaften der Mod, bei Sonnenuntergang. Erzeugt von `tools/maptools/make_25years.py`.

**Stand: Stufe 5.** Strecke, Gelände, Bauwerke, Checkpoints, Startaufstellung, Bot-Route
und AAS (Stufe 1), Bäume und Felsen (Stufe 2), die Stadt mit Fotofassaden, Läden und
Gehwegen (Stufe 3), das Festgelände an der Start-/Zielgeraden und das Feuerwerk beim
Zieleinlauf (Stufe 4), Ladebild, Server-Rotationen und Test der Intro-Kamera (Stufe 5).

![Layout](25years_layout.png)

## Strecke

Rund 120.600 Units (etwa 5 km) pro Runde, Bots fahren sie in etwa 2:13, 3 Runden.
Größte Steigung 12,9 %, engster Radius 397 Units (Mittellinie).

| Abschnitt | Was passiert |
|---|---|
| Start | Start-/Zielgerade am See, Startaufstellung mit 8 Plätzen, Banner „25 YEARS OF Q3RALLY · 2002 – 2027“; daneben das Festgelände mit dem Feuerwerk |
| Wald | Mischwald aus Fichten, Buchen und Eichen |
| Canyon | rote Felswände, die Straße liegt im Einschnitt eines Tafelbergs; rote Felsbrocken, ein paar Kakteen |
| Tunnel | durch einen Bergrücken, Betonwände, Deckenlampen |
| Staumauer | über die Krone eines Staudamms, links der Stausee, rechts der Abhang ins Tal |
| Abfahrt | durch einen Einschnitt hinunter ins Tal |
| Stadt | die Straßen bilden von oben eine „25“: 228 Häuser mit 4 bis 14 Stockwerken, Fotofassaden, Läden im Erdgeschoss, Gehwege, Laternen |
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

## Stadt (Stufe 3)

Die Häuser sind dieselben Blöcke wie in Stufe 1 (gleiche Grundrisse und Höhen, das AAS bleibt
gültig). Neu ist, wie sie aussehen:

- **Fassaden:** Fototexturen von ambientCG (CC0), nach Höhe: bis 6 Stockwerke Backstein
  (Facade018, Facade020), 7–8 Beton und Glas (Facade019, Facade006), darüber Hochhäuser
  (Facade021, 022, 024, 025). Die B-Varianten haben beleuchtete Fenster. Ein Stockwerk ist
  3,2 m (77 Units). Die Kacheln beginnen über dem Erdgeschoss, die Fensterreihen sitzen also
  auf jedem Haus gleich. Spiegelverkehrte Seiten bekommen eine negative Skalierung.
- **Erdgeschoss:** Läden als dünne, nicht feste Haut vor der Wand (110 Units hoch), eigene
  Texturen mit erfundenen Namen (PIT STOP CAFE, APEX BOOKS, TURBO BAKERY, LAP 25,
  DRIFT DINER, CHEQUERED PIZZA, SPOILER & SONS, 2002 RECORDS). Die Schaufenster leuchten
  leicht von innen. Darüber ein Gesims.
- **Dach:** Kies, Brüstung, ein bis drei Aufbauten (Treppenhaus, Lüftung).
- **Gehwege:** Pflaster mit Bordstein vom Asphaltrand bis unter die Häuser, 3 Units hoch und
  nicht fest, damit Fahrbahn und AAS gleich bleiben.
- **Laternen:** Mast am Bordstein, Ausleger über die Fahrbahn, leuchtender Lampenkopf.

Quellen und Lizenzen: `baseq3r/textures/q3r_25years/CREDITS.txt`. Die Texturen erzeugt
`make_25years_models.py` (lädt die ambientCG-Pakete einmal in einen Cache; die fertigen Texturen
liegen im Repo).

## Festgelände und Feuerwerk (Stufe 4)

Auf der Landseite der Start-/Zielgeraden (dort stehen keine Bäume):

- **Tribünen:** vier Blöcke mit je zehn Sitzreihen voller Zuschauer (eigene Textur), Rückwand,
  Dach auf Stützen, vorn am Dach das Jubiläumsbanner. Über der mittleren Tribüne eine große
  leuchtende „25“.
- **Zelte:** eine Reihe gestreifter Festzelte hinter den Tribünen (rot, blau, grün, gelb).
- **Fahnen:** auf beiden Seiten der Geraden, in den vier Farben von Project 25 mit einer „25“,
  sie wehen (`deformVertexes wave`).
- Alles ist nicht fest und steht hinter den unsichtbaren Wänden.

**Feuerwerk:** drei `rally_fireworks` hinter dem Festgelände, im Nordosten, wo der Abendhimmel
dunkler ist als über dem See (die Sonne geht im Westen unter). Fährt ein Auto über die
Ziellinie (das Rennen ist zu Ende), steigen von dort Raketen auf und zerplatzen 2000 Units hoch
in bunte Sterne, mit Blitz, Knall und manchmal Glitzer. Wer über die Linie fährt, sieht sie
voraus über den Tribünen. Das erste Auto im Ziel startet 16 Sekunden
Feuerwerk, jedes weitere verlängert es. Das Feuerwerk ist ein neuer allgemeiner Karteneffekt
in `cgame/cg_rally_fx.c` (Schlüssel dort beschrieben) und kann auf jeder Karte stehen.
`cg_fireworksPreview 1` (Cheat) lässt es dauerhaft laufen. Die Geräusche sind synthetisch
(`tools/soundbuild/build_sounds.py`, `sound/rally/firework_*.ogg`).

**Licht:** Das Himmelslicht (`q3map_skylight`) ist von 80 auf 135 erhöht. Damit sind der
Canyonboden und die Straßen der Stadt im Schatten der tiefen Sonne heller.

## Ladebild, Menü, Intro (Stufe 5)

- **Ladebild:** `levelshots/q3r_25years.jpg` (1280 × 720), Blick über die Startlinie auf die
  Tribünen mit Feuerwerk (aufgenommen mit `cg_fireworksPreview 1`).
- **Menü:** Die Karte steht über `scripts/q3r_25years.arena` (Racing, Team Racing, 3 Runden) im
  Kartenmenü. Die Server-Rotationen sind mit `tools/servercfg/build_server_configs.py` neu
  geschrieben: `q3r_racing.cfg`, `q3r_team_racing.cfg`, `q3r_ghost.cfg`,
  `server_racing_modes_rotation.cfg` haben die Karte jetzt mit drin.
- **Intro:** Die Kamerafahrt (`intro_routes/q3r_25years_tl1_rev0.route`, 30 Sekunden) zeigt die
  Stadt; geprüft im Spiel.
- **Start:** Der letzte Checkpoint liegt direkt vor der Linie zwischen den Startplätzen. Ein Auto
  am Start berührte ihn vor Checkpoint 1 und bekam „CHECKPOINT MISSED“. Das Spiel behandelt den
  letzten Checkpoint vor einer gemeinsamen Start-/Ziellinie jetzt wie die Linie selbst: Solange
  in der Runde noch kein Checkpoint geschafft ist, gibt es keine Warnung
  (`G_RallyWarnMissedCheckpoint`, `g_rally_mapents.c`).
- `tests/test_mapgen.py` prüft jetzt auch `make_25years.py`: gleiche Ausgabe bei jedem Lauf.
- **Speicher:** Mit QVMs reichten 256 MB Hunk nicht mehr (`Hunk_Alloc failed`, unter Windows mit
  dem OpenGL2-Renderer). `com_hunkMegs` ist jetzt standardmäßig 512, kleinere Werte aus alten
  Konfigurationen werden angehoben. Dazu braucht die Karte 128 MB Zone (siehe oben).

## Detailrunde 1

- **Brücke und Staumauer:** Die Fahrbahn besteht aus Dreiecks-Blöcken (`deck_tris`). Vier Ecken aus
  zwei Querschnitten einer gekrümmten, leicht geneigten Straße liegen nicht in einer Ebene; die
  Oberseite eines Blocks daraus ließ Haarrisse, durch die man das Wasser sah.
- **Tunnel:** Das Gelände ist ein Höhenfeld und kann im Tunnel nur der Boden sein. Neben dem Tunnel
  hebt `tunnel_hill` den Boden jetzt auf die Berghöhe (mindestens 620 Units über der Fahrbahn an
  den Portalen, 820 innen), und eine Kappe aus Geländedreiecken (`tunnel_cap`, dieselben
  Gras-/Fels-Shader) schließt den Berg über dem Gewölbe; ihr Rand taucht unter den Boden. Oben
  stehen Bäume. Vor den Portalen ein steilerer Felseinschnitt, um die Öffnung ein Betonrahmen.
- **Laternen:** das Model `q3r_lanterns/streetlamp.md3` (wie in Industrial Crossfire) mit
  unsichtbarem Mast, in der Stadt und auf der Staumauer.
- **Läden:** 16 Läden, je sechs verschiedene in einer Textur (2048 × 256); jede Hausseite bekommt
  ihre eigene Reihe mit zufälligem Anfang.
- **Benzin:** je zwei `item_fuelcan` an fünf Stellen der Runde (Wald, Canyon, Hochland, Stadt,
  Allee).
- **Feuerwerk:** endet beim Start jedes Rennens und wenn die Spieluhr zurückspringt (Map Restart).

## Detailrunde 2

- **Tunnelportale:** Statt Felsblock und steiler Geländekeile eine Portal-Stirnwand aus Beton mit
  Abdeckung und Rahmen um die Öffnung (`portal`). Entlang der Zufahrt (14 Samples) halten
  Stützmauern den Hang zurück; ihre Krone folgt schräg dem Gelände dahinter (`sloped_wall`).
  `tunnel_hill` lässt den Berg über die Zufahrt hinweg auslaufen, `road_bounds` erlaubt hinter den
  Mauern senkrechtes Gelände.
- **Stadtgelände:** Die Zufahrt von Norden kommt erhöht in die Stadt; ihre Böschung lag über den
  ersten Häusern. Im Stadtraster ist der Boden jetzt flach (`in_city`), die Rampe läuft zwischen
  Betonmauern (`find_ramp`, `ramp_walls`). Häuser entstehen nie auf angehobenem Boden.
- **Erdgeschosse:** Statt einer durchlaufenden Ladenzeile Einzel-Einheiten zwischen Pfeilern
  (`ground_floor`), je ein Bild, auf die Breite der Einheit gestreckt: 16 Läden, Hauseingänge,
  geschlossene Läden mit Rollladen, Mauer mit Plakat, Garagen; Markisen über manchen Läden. Nur
  die Straßenseiten bekommen sie, nichts ragt mehr in das Nachbarhaus.
- **Seitenstraßen:** fünf Querstraßen auf dem Häuserraster (`SIDE_STREETS_M`): Asphalt im
  Gelände, Gehwege mit Bordstein, an der Kreuzung für das Rennen mit Wasserbarrieren gesperrt
  (die unsichtbare Wand an der Bordsteinkante gab es schon), parkende Autos, drei Ladesäulen,
  Laternen, Müllcontainer an der Sackgasse.
- **Start/Ziel:** zwei Startampeln (`startlight.md3` mit `rally_startlight`, wie in Timber Run):
  eine unter dem Brückenträger, eine am linken Pfosten auf Augenhöhe.

## Detailrunde 3

- **Einmündungen:** Die Gehwege der Seitenstraßen lagen auf derselben Höhe wie die der Hauptstraße
  (Flimmern, wo sie sich überdecken). Jetzt Hauptstraße 3, Sackgassen-Pflaster 2,5, Seitenstraßen 2
  bzw. 1,5 (abwechselnd, wo zwei sich kreuzen).
- **Parkende Autos:** alle Spielerautos (`tools/maptools/make_parked_cars.py`): Karosserie in der
  niedrigsten Detailstufe, Räder an den Tags, Lack aus zwei Farb-Skins; detaillierte Reifen der neuen
  Autos durch das einfache Rad ersetzt. Die großen neuen Autos kommen je einmal vor.
- **Banner:** Der Text war breiter als die Textur (512×64) und wurde abgeschnitten; jetzt 1024×128,
  Text eingepasst. Über den Tribünen eine ganze Zahl von Bannern, keines angeschnitten.
- **Zuschauer:** die Q3Rally-Personentexturen (`q3r_people`, wie Floodlight Speedway): `crowd01` auf
  den Sitzreihen, je Reihe eine Reihe Ausschnitte (`peeprow01`–`04`).
- **Flaggen:** beide Seiten mit `fitted` eingepasst (die Rückseite war verschoben).

## FPS

Per hatte in der Stadt auf Ultra (1920x1080) bis zu 25 FPS. Gemessen mit `r_speeds` an sieben
Stellen (Stadt und Start): 1,1–1,7 Mio. gezeichnete Dreiecke je Bild, die BSP hatte 800 000.
Die Modelle, die `misc_model` in die BSP backt, werden alle gezeichnet und für die
Sonnenschatten noch einmal:

| | vorher | nachher |
|---|---|---|
| geparkte Autos | 284 000 (74, bis 33 000 je Auto) | 37 000 Modelle, je ≤ 1 100 (`make_parked_cars.py`, `md3_lod.py`), 48 Autos |
| Straßenlaternen | 123 000 (160 × 770) | 10 000 (119 × 88, `make_lamp_lite.py`), in der Stadt versetzt alle 16 Samples |
| Felsbrocken | 108 000 (337 × 320) | 27 000 (80 Facetten) |
| Müllcontainer | 25 000 (5 Modelle) | Brushes |
| BSP gesamt | 800 000 | 330 000 |

In der Stadt danach 0,45–0,8 Mio. Dreiecke je Bild (etwa −55 %). Unsichtbare Flächen der
Erdgeschoss-Einheiten (Oberseiten unter dem Gesims, Enden zwischen den Pfeilern, Rückseiten)
sind `nonsolidcaulk`. Vis hilft in dieser offenen Landschaft nicht: Auch mit Verdecker-Brushes
in den Häuserblöcken und vollem Vis blieben 98 % der Cluster sichtbar, deshalb weiter `-fast`
(`_blocksize` jetzt 2048).

## Canyonfelsen

Die runden Brocken saßen einzeln auf den glatten Canyonwänden und wirkten wie Pickel; flache
Felsplatten an ihrer Stelle standen wie Pilzhüte heraus. An steilen Wänden (Neigung > 0,5) steht
jetzt nichts mehr, die Wand zeigt ihre Gesteinsschichten. Heruntergefallene Brocken liegen am
Wandfuß (dichter bis 150–900 Einheiten neben der Straße) und auf dem Land oben.

## Racing DM

Die Strecke läuft jetzt auch in **Racing DM**, **Team Racing DM** und **Elimination**
(`.arena`: `q3r_racing q3r_team_racing q3r_racing_dm q3r_team_racing_dm q3r_elimination`).
Ghost bietet das Menü für jede Rundstrecke von selbst an.

24 Pickups auf der Fahrbahn (`PICKUPS` in `make_25years.py`). Waffen liegen auf einer
Seite, ihre Munition auf der anderen (je 35 % der halben Fahrbahnbreite), Items auf
der Mitte:

- Raketenwerfer: Start und Stadt
- Shotgun: Wald
- Plasmagun: Canyon
- Granatwerfer: Abfahrt
- Flammenwerfer: Stadt
- Minen, Öl, Rauch und Bio verteilt
- zwei Turbos, gelbe und grüne Rüstung, Health

Nie im Tunnel, auf dem Damm, auf der Brücke oder neben den Treibstoffkanistern.

Bot-Test Racing DM (4 Bots, 5 Minuten): 27 Pickups, auch Plasmagun und Granatwerfer.

Nur Entities geändert: Die BSP wurde mit `q3map2 -onlyents -keeplights` aktualisiert.
Die AAS bekam mit `make_aas_proxy.py --checksum` die neue Prüfsumme.

## 3D-Felgen der geparkten Autos

Die geparkten Autos (`make_parked_cars.py`) tragen jetzt die Räder des Spiels statt
des alten flachen Rads:
- den Reifen in der Größe des Autos (`rally_wheels.h`, 17 bis 20 Zoll), vereinfacht
  und ohne die Flächen zum Auto hin;
- die Felge als Bild der echten 3D-Felge, gerendert aus ihren Teilen
  (`models/mapobjects/parked/rimface/`), auf einer Scheibe im Reifen, dahinter eine
  dunkle Scheibe.

Jedes Auto hat eine passende Felge (`PARKED_RIMS`), Project 25 seine eigene.

Etwa 150 Dreiecke je Rad statt 1.800 bei einer echten 3D-Felge. Ein Auto hat jetzt
höchstens etwa 1.700 Dreiecke (vorher 1.100).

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
