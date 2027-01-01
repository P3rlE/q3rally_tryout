# Project 25 Reveal (q3r_p25reveal)

Deathmatch, Team Deathmatch, Derby und Hot Potato in der Halle, in der Project 25
zum ersten Mal gezeigt wird. Erzeugt von `tools/maptools/make_p25reveal.py`
(Python 3 + numpy + scipy + Pillow).

Stand: **Stufe 1** (spielbare Halle). Eigener Shader `scripts/q3r_p25reveal.shader`,
erzeugte Texturen in `textures/q3r_p25reveal/` (LED-Wände, Bühne, Skizzen, Banner)
und vier Modelle von Project 25 in `models/mapobjects/q3r_p25reveal/`.

Die Halle ist offen und schnell: Es gibt wenige Hindernisse. Alles, was erhöht ist,
kann man befahren, und man kann überall wieder herunterfallen.

![Grundriss](p25reveal_layout.png)

![Halle](p25reveal_hall.jpg)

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
  rechts je ein Tor (640 breit, 352 hoch) nach hinten.
- **Garage** (hinten West): zwei Hebebühnen mit Project 25 in Rot und Blau (man kann
  zwischen den Säulen unter den Autos durchfahren), Werkzeugschränke, Reifenstapel.
- **Designstudio** (hinten Ost): das Tonmodell unter einer Messbrücke, Skizzen
  (Seite, Draufsicht, Front) und eine Tape-Zeichnung an den Wänden, Tische.
- Garage und Studio sind an der Hallenwand durch eine 448 breite Öffnung verbunden. So
  entsteht eine kurze Runde: Tor West, Garage, Studio, Tor Ost.

## Modelle

Alle Autos sind Entity-Modelle (`func_static` bzw. `func_rotating` mit `model2`). Sie
werden wie Autos beleuchtet und nicht in die BSP gebacken. Jedes Modell hat die
Detailstufen `name_1.md3` und `name_2.md3`, die der Renderer selbst lädt.

| Modell | Dreiecke (voll / _1 / _2) |
|---|---|
| `project25_show` (Drehscheibe) | 46.600 / 26.194 / 3.056 |
| `project25_red`, `project25_blue` (Hebebühnen) | 26.194 / 6.861 / 3.056 |
| `project25_clay` (Tonmodell) | 26.194 / 6.861 / 3.056 |

Die Modelle baut `show_model()` in `tools/maptools/make_parked_cars.py`: Karosserie
mit Rädern auf den Tags, Lackierung aus dem Skin. Das Tonmodell bekommt für alle
Flächen den Shader `models/mapobjects/q3r_p25reveal/clay`.

`func_static` mit Origin-Brush braucht den Fix in `g_mover.c` (diese PR): Vorher wurde
die Entity nur am Weltursprung verlinkt und nie gezeichnet.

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
- **AAS:** 949 Areas, lädt ohne Fehler.
- **Bots** (`dedicated 1`, `g_gametype 6`, 6 Bots, 5 Minuten): 78 Frags, 118 Items.
  Die Bots holen die Railgun und die Slugs von der Galerie, die Mega Health aus der
  Garage und das Quad aus dem Studio.
- **Derby** (3), **Hot Potato** (10) und **Team DM** (16) starten mit Bots ohne
  Fehler; in Hot Potato wird die Bombe verteilt.
