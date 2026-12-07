# Funland (q3r_funland)

Deathmatch und Team Deathmatch in einem verlassenen Freizeitpark bei Sonnenuntergang.
Erzeugt von `tools/maptools/make_funland.py` (Python 3 + numpy + scipy + Pillow).

Stand: **Stufe 1**, der spielbare Grundriss. Alles ist Brushwork mit dem eigenen Shader
`scripts/q3r_funland.shader` und eigenen Texturen (`textures/q3r_funland/`:
rot-weiße und blau-gelbe Streifen, Zielscheiben, helles Pflaster, Rinne, Becken). Props, Schilder und Lichterketten
folgen in Stufe 2.

![Grundriss](funland_layout.png)

## Aufbau

- **Park:** 4.352 × 4.352 (innere Hälfte 2.176), Pflaster mit Asphaltwegen, Kopfstein
  auf dem Platz und Grasbeeten (4 hoch, überfahrbar).
- **Wildwasser-Rinne:** 352 breit rund um den Park, außen die Parkmauer (320 hoch,
  darüber eine unsichtbare Sperre bis 1.400). An jeder Seite taucht die Rinne ab:
  flach bis 1.700 von der Mitte, dann eine Rampe über 600 (12°) auf −128, die Senke
  ist 2.200 lang. Die Ecken liegen auf Bodenhöhe, dort fährt man ein und aus. Gelbe
  Kante, wo es hinuntergeht.
- **Karussell** (Mitte): fester Sockel (Radius 280, 40 hoch) mit Messingsäule. Stangen,
  Pferde und Dach drehen sich (`func_rotating`, 14°/s) und liegen über dem Sockel bzw.
  über Fahrhöhe.
- **Hauptallee** (Süden): Asphalt 512 breit vom Eingangstor (Pfosten, Bogen auf 400) zum
  Platz, je drei Buden mit Streifendach an beiden Seiten.
- **Riesenrad** (Norden): Achse (0, 1500, 820), Radius 560, 16 Gondeln, dreht sich um
  y (`func_rotating`, spawnflags 8, 5°/s). Die tiefste Gondel ist bei z 160. Die
  A-Böcke stehen bei x ±400, dazwischen fährt die Nordspur unter dem Rad durch.
  Die Gondeln sitzen fest am Kranz (sie hängen nicht).
- **Autoscooter-Halle** (Westen): x −1.900…−860, y −576…576. Blechboden, rote Pfosten,
  Dach auf 320 mit Leuchtbändern. Eine Gummibande (40 hoch) mit drei Einfahrten:
  Osten zum Platz (400 breit), Norden und Süden (350). In der Mitte das Kassenhäuschen.
- **Achterbahn-Station** (Osten): Hochbahn x 1.800…2.152 direkt an der Rinne. Deck auf
  256, 900 lang, Rampen über 900 (16°), bis 120 Höhe massiv, darüber auf Stützen. Zur
  Rinne ein Geländer, zur Parkseite offen (man kann herunterspringen). Unter dem Deck
  232 frei, Stützen alle 300. Dach über dem Deck. Ein Looping steht als Wahrzeichen
  draußen hinter der Ostmauer.
- **Splash-Becken** (Nordwesten): trockener Bowl, außen 920 × 920, Boden 320 × 320 auf
  −160, Wände 28°.
- **Geisterbahn** (Nordosten): x 720…1.500, y 960…1.760, 288 hoch, zwei Türme. Innen ein
  U: rein durch die linke Einfahrt, hinten um die Trennwand, raus durch die rechte
  (Gänge je etwa 300 breit, hinterer Saal 296 tief). Dunkel mit roten, grünen und
  violetten Lampen.
- **Schießbude** (Südwesten) mit Zielscheibenwand, daneben ein Kassenhäuschen am Tor.
- **Imbissmeile** (Südosten): drei Buden, niedrige Tische (28 hoch), ein Sonnenschirm.
- **Licht:** Sonne von Westsüdwest (Yaw 200, 22° hoch), warmer Dunst, LUT `dusk`.
  Pflaster, Rinne und Becken haben eigene, aufgehellte Texturen (aus `q3r_road`).
  Lampen am Platz, in den Buden, in Halle, Station und Geisterbahn. Regen zu 20 %.

## Items

| Item | Ort |
|---|---|
| Railgun, 2 × Slugs | Achterbahn-Deck |
| gelbe Rüstung | unter dem Deck |
| Raketenwerfer | Boden des Splash-Beckens; 2 × Raketen am Rand |
| Shotgun, 2 × Schrot | Autoscooter-Halle |
| Plasma, 2 × Zellen | Schießbude |
| Flammenwerfer, 2 × Flammenmunition | Imbissmeile |
| Quad | hinterer Saal der Geisterbahn |
| Mega Health | unter dem Riesenrad |
| Minen | Imbissmeile |
| Smoke | Hauptallee |
| Öl | Senke Nord |
| 2 × Turbo | Senken West und Ost |
| grüne Rüstung | Senke Süd |
| 3 × große Health | Rinne West und Ost (flacher Teil), Nordspur |
| 4 × Health | Rand des Platzes |
| 2 × Treibstoff | am Tor, bei der Geisterbahn |

12 Startpunkte: vier in den Ecken der Rinne, die übrigen am Rand der Zonen, alle entlang
der Wege. Mindestabstand 732.

## Bauen

```text
python tools/maptools/make_funland.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_funland.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -vis -saveprt baseq3r/maps/q3r_funland.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_funland.map
bspc -forcesidesvisible -optimize -bsp2aas baseq3r/maps/q3r_funland.bsp
```

`validation.json` prüft: kein Startpunkt und kein Pickup in einem Brush, Startpunkte
mindestens 500 auseinander, und auf Fahrhöhe frei sind die Rinne rundum, die Allee, die
Spur unter dem Riesenrad, der Weg unter dem Deck, das Deck mit beiden Rampen, der
Beckenboden, das U der Geisterbahn und die Einfahrt in die Halle. Die drehenden Teile
(Karussell, Riesenrad) zählt die Prüfung nicht mit, ihre Höhen stehen oben.

Gebaut mit q3map2 aus NetRadiant Custom 20241217 und bspc von TTimo.

## Geprüft

- **Kompilieren:** kein Leak, keine überlappenden Flächen; BSP 2,7 MB.
- **AAS:** 1.479 Areas, lädt ohne Fehler. Alle 12 Startpunkte und alle 33 Pickups
  liegen in Areas, die von den Startpunkten aus erreichbar sind (Railgun auf dem
  Deck, Raketenwerfer im Becken, Quad in der Geisterbahn, Items in den Senken).
- **Bots ohne Bildschirm** (`dedicated 1`, `g_gametype 6`, 6 Bots, Stufe 4): Die Bots
  fahren, kämpfen und sammeln ein, auch in der Rinne und im Becken. Nach etwa einer
  Minute lässt die Aktivität stark nach. Das passiert genauso auf Figure of 8
  (`q3r_dd_02`), mit und ohne Treibstoff; es liegt also nicht an dieser Map.
- **Levelshot:** `levelshots/q3r_funland.jpg`, mit der Linux-Engine unter Xvfb
  aufgenommen. Das ist auch der Blick in der Intermission: aus dem Südwesten über die
  Schießbude und die Allee auf Karussell, Riesenrad, Geisterbahn und Achterbahn.
