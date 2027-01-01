# Project 25 Reveal (q3r_p25reveal)

Deathmatch, Team Deathmatch, Derby und Hot Potato in der Halle, in der Project 25
zum ersten Mal gezeigt wird. Erzeugt von `tools/maptools/make_p25reveal.py`
(Python 3 + numpy + scipy + Pillow).

Stand: **Stufe 1** (spielbare Halle) und **Detailrunde 1** (Garage und Designstudio). Eigener Shader `scripts/q3r_p25reveal.shader`,
erzeugte Texturen in `textures/q3r_p25reveal/` (LED-Wände, Bühne, Skizzen, Banner)
und vier Modelle von Project 25 in `models/mapobjects/q3r_p25reveal/`.

Die Halle ist offen und schnell: Es gibt wenige Hindernisse. Alles, was erhöht ist,
kann man befahren, und man kann überall wieder herunterfallen.

![Grundriss](p25reveal_layout.png)

![Halle](p25reveal_hall.jpg)

![Garage](p25reveal_garage.jpg)

![Designstudio](p25reveal_studio.jpg)

## Aufbau

- **Halle:** 4.864 × 3.584, 1.280 hoch. Dunkle Akustikwände, Fachwerkträger unter dem
  Dach mit 12 Strahlern. Warmes Licht von unten an den Wänden.
- **Bühne** (Mitte, bei 0/−128): rund, Radius 640 am Fuß, 560 oben, 24 hoch. Die
  gelb leuchtende Kante (17°) kann man überfahren. Auf der Drehscheibe (Radius 240,
  40 hoch) dreht sich Project 25 in Gelb, 16°/s (`func_rotating` mit `model2`). Eine
  unsichtbare Säule (Radius 72) um das Auto macht es fest.
- **LED-Würfel** über der Bühne, 768 × 768 × 384, hängt an vier Seilen.
- **Galerien** an der Ost- und Westwand: 512 breit, y ±896, 224 hoch. Zwei Rampen je
  Seite führen vom Hallenboden hinauf (800 lang, 15,6°). Zwischen den Rampen ist die
  Innenkante offen: Man kann herunterfallen oder darunter durchfahren (200 frei, zwei
  Stützen). Auf jeder Galerie eine LED-Wand mit dem Auto in Linien.
- **Eckbanden:** In den vier Hallenecken liegen schräge Keile (520 groß, 96 hoch,
  14,6°, gelbe Winkel), damit Autos dort ohne Halt wenden.
- **Tribüne** (Süden): Sponsorbande (76 hoch, acht Banner), darüber eine unsichtbare
  Sperre bis zum Dach. Dahinter sieben Reihen mit Zuschauern (Texturen aus
  `q3r_people`).
- **Nordwand:** die große LED-Wand (1.920 × 480) mit Laufband darüber. Links und
  rechts je ein Tor (640 breit, 256 hoch) nach hinten. Hinten ist die Decke 320 hoch.
- **Garage** (hinten West), alles im Maßstab des Autos (26 Einheiten je Meter):
  - fünf Hebebühnen (`carlift.md3`, gedreht) an der Rückwand, die Autos mit der Nase
    zur Wand: Bühne 1 oben mit Rot, 2 halb hoch mit Grün, 3 unten und leer (die Räder
    gestapelt daneben, Ölauffangwagen und Rangierwagenheber darunter), 4 oben mit
    Blau, 5 unten mit Gelb. Gelbe Stellplatzlinien, Schilder BAY 1 bis 5. Die Säulen
    sind fest, unter den hochgefahrenen Autos kann man durchfahren;
  - an der Westwand: Werkbank mit Schraubstock und Lochwand voller Werkzeug,
    Reifenregal (drei Böden mit Reifenstapeln), zwei rote Werkzeugwagen,
    Auswuchtmaschine mit einem Rad von Project 25, Montiermaschine mit liegendem Rad;
  - an der Hallenwand: Kompressor, zwei Regale mit Teilekartons; ein Werkzeugwagen
    frei neben Bühne 2;
  - vier lose Reifen (`rally_scripted_object`), die man wegschieben kann;
  - Lichtleisten an Seilen unter der Decke, Sockelleiste mit gelber Linie.
- **Designstudio** (hinten Ost):
  - das Tonmodell 1:1 auf einer Messplatte mit Schienen; darüber eine Messbrücke aus
    Aluminium mit gelbem Schlitten und Taster; daneben Tonofen (60 °C) und
    Werkzeugwagen für die Modellierer;
  - die Felge mit 25 Speichen dreifach groß, drehend auf einem Sockel an der Öffnung
    zur Garage;
  - sechs Arbeitsplätze an der Hallenwand mit je zwei Monitoren (CAD-Ansichten) und
    Stuhl;
  - Drucke mit Rahmen und Spots: Skizzen (Seite, Draufsicht, Front), ein
    Farbrendering, groß das Rendering an der Ostwand, darunter die Tape-Zeichnung
    1:1 mit Raster; an der Trennwand die Farb- und Materialwand (die vier Lacke mit
    ihrem Verlauf, Carbon, Leder, Alu); der Schriftzug PROJECT 25 · DESIGN STUDIO;
  - Lichtdecke aus zehn Leuchtflächen, heller Harzboden.
- Garage und Studio sind an der Hallenwand durch eine 448 breite Öffnung verbunden. So
  entsteht eine kurze Runde: Tor West, Garage, Studio, Tor Ost.

## Modelle

Alle Autos sind Entity-Modelle (`func_static` bzw. `func_rotating` mit `model2`). Sie
werden wie Autos beleuchtet und nicht in die BSP gebacken. Jedes Modell hat die
Detailstufen `name_1.md3` und `name_2.md3`, die der Renderer selbst lädt.

| Modell | Dreiecke (voll / _1 / _2) |
|---|---|
| `project25_show` (Drehscheibe) | 46.600 / 26.194 / 3.056 |
| `project25_<lack>_lift` (Rot, Grün, Blau, Gelb; um 90° gedreht) | 26.194 / 6.861 / 3.056 |
| `project25_clay` (Tonmodell) | 26.194 / 6.861 / 3.056 |
| `p25_wheel`, `p25_wheel_flat`, `p25_rim_display` (3-fach) | 3.168 |
| `p25_wheelstack` (vier Räder gestapelt) | 12.672 |

Die Modelle baut `show_model()` in `tools/maptools/make_parked_cars.py`: Karosserie
mit Rädern auf den Tags, Lackierung aus dem Skin, auf Wunsch gedreht (`yaw`). Das
Tonmodell bekommt für alle Flächen den Shader `models/mapobjects/q3r_p25reveal/clay`.
Einzelne Räder kommen aus `wheel_model()`.

**Räder wie im Spiel:** Autos und Räder tragen die 3D-Räder des Spiels
(`wheel3d()`, nach `rally_wheels.h`): den Reifen in der Größe des Autos
(Project 25: 20 Zoll) und die eigene Felge `project25` in Teilen (Felge, Lack, Horn,
Bremssattel). Die kanonischen Modelle werden wie in `Rally_ScaleWheelEntity` auf die
Maße von `wheel.md3` skaliert. Die Felge auf der Drehscheibe hat volle Details, die
anderen eine Stufe weniger. In den Detailstufen `_1` und `_2` werden die Räder
leichter; `_2` nimmt Reifen und ein Bild der echten Felge (wie die geparkten Autos).
Den Felgenlack (im Spiel `rgbGen entity`) liefern die Shader `models/rims/paint_<rrggbb>`
in `scripts/q3r_maprims.shader` mit fest eingebauter Farbe.

Drucke (Skizzen, Tape-Zeichnung, Lochwand, Banner, Schilder) haben Shader ohne
Lightmap mit fester Helligkeit. Sonst erzeugt der Renderer mit `r_genNormalMaps`
aus dem Bild Beulen, und die Linien sehen geprägt aus.

`func_static` mit Origin-Brush braucht den Fix in `g_mover.c` (diese PR): Vorher wurde
die Entity nur am Weltursprung verlinkt und nie gezeichnet.

## Schatten

Die Autos werfen Schatten der Lampen der Map (`r_lampShadows`, die Lampen bleiben mit
`-keeplights` in der BSP). `light()` im Generator steuert das:
- `shadow=False` setzt `"_q3r_shadowrange" "1"`: keine Schatten von dieser Lampe.
  Das gilt für Wandfluter, Bühnenring, Tribüne, Tore, Spots über Drucken und die
  Lampen unter den Autos. Tiefe Lampen werfen sonst lange, grobe Schatten, und
  viele Lampen machen mehrere Schatten übereinander;
- `cone=900` für die zwölf Hallenstrahler setzt `_q3r_spotorigin` (senkrecht darunter)
  und `radius`: Die Schattenkarte schaut als Kegel nach unten (etwa 81° statt 120°),
  also feinere Schatten darunter.

- `size` setzt `_q3r_lampsize`, wie breit das Licht ist: Lichtleisten der Garage 160,
  Lichtflächen im Studio 130, Bühnenlicht 80, Hallenstrahler 60 (sonst 32).

q3map2 ignoriert diese Schlüssel, das gebackene Licht bleibt gleich.

Im Renderer (`lampshadow_fp.glsl`) sind die Schatten weich wie von einer Lampe mit
Fläche (PCSS). Der Shader sucht erst die Autos zwischen Lampe und Punkt (12 Abtastungen)
und filtert dann so breit, wie der Halbschatten dieser Lampe dort ist (24 Abtastungen
auf einer gedrehten Vogel-Spirale). Direkt am Auto bleibt die Kante scharf, weiter weg
wird sie weich. Zum Rand des Lampenblicks blenden die Schatten aus, statt an einer
geraden Linie abzubrechen.

## Waffen und Items

| Was | Wo |
|---|---|
| Railgun, 2 × Slugs | Galerie Ost |
| Raketenwerfer, 2 × Raketen | Galerie West |
| Shotgun, 2 × Shells | Nordost |
| Plasmagun, 2 × Cells | Südwest |
| Flammenwerfer, 2 × Flame | Südost |
| Quad | Designstudio, vor dem Tonmodell |
| Mega Health | Garage |
| gelbe Rüstung | auf der Bühne |
| 2 × grüne Rüstung | unter den Galerien |
| Minen, Rauch, Öl | vor der LED-Wand, vor der Tribüne |
| 2 × Turbo | vor den südlichen Rampen |
| 2 × große Health, 4 × Health | Nordhälfte, rund um die Bühne |
| 2 × Treibstoff | Garage, Studio |

12 Startpunkte: vier in den Hallenecken, je einer auf den Galerien, vor Tribüne und
LED-Wand, in Garage und Studio, zwei nahe der Bühne. Mindestabstand 825.

## Bauen

```text
python tools/maptools/make_p25reveal.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_p25reveal.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -vis -saveprt -fast baseq3r/maps/q3r_p25reveal.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_p25reveal.map
bspc -forcesidesvisible -optimize -bsp2aas baseq3r/maps/q3r_p25reveal.bsp
```

Das Skript trägt `q3r_p25reveal` und `q3r_parked` in `scripts/shaderlist.txt` ein
(q3map2 liest nur gelistete Shaderdateien).

`validation.json` prüft: kein Startpunkt und kein Pickup in einem Brush, Startpunkte
mindestens 500 auseinander, und auf Fahrhöhe frei sind die Runde durch die Halle, die
Bühne, beide Galerien, der Weg unter den Galerien, alle vier Rampen, die Tore und die
Runde hinten.

## Geprüft

- **Kompilieren:** kein Leak. BSP 1,1 MB, Licht in 30 Sekunden.
- **AAS:** 1.316 Areas, lädt ohne Fehler.
- **Bots** (`dedicated 1`, `g_gametype 6`, 6 Bots, 5 Minuten): 78 Frags, 118 Items.
  Die Bots holen die Railgun und die Slugs von der Galerie, die Mega Health aus der
  Garage und das Quad aus dem Studio. Nach der Detailrunde (3 Minuten): 75 Frags,
  96 Items, Mega Health aus der Garage.
- **Derby** (3), **Hot Potato** (10) und **Team DM** (16) starten mit Bots ohne
  Fehler; in Hot Potato wird die Bombe verteilt.
