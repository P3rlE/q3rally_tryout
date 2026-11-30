# Canyon Cruise (q3r_sk1)

Rundkurs durch einen Canyon für Racing, Team Racing und Elimination, von SystemKrash und
insellium. Überarbeitung der Felsen: Strecke, Breiten, Checkpoints, Startplätze, beide
Streckenlängen und die Bot-Pfade bleiben, die flachen Holzwände werden zu zerklüftetem,
kantigem Fels. Erzeugt von `tools/maptools/make_canyoncruise.py` (Python 3 + numpy +
scipy + shapely + Pillow) aus der alten Map `tools/maptools/src/q3r_sk1_orig.map`.

![Grundriss](overview.png)

## Vorher

Der Canyon bestand aus rund 185 senkrechten Platten (450 bis 600 hoch) mit einer
holzartigen Textur, dahinter Himmel. Die zwei inneren Blöcke waren hohle Kästen mit
einem Himmelsloch unter der Fußgängerbrücke.

## Was bleibt

- Boden, Straße, die Wassergrube mit ihren zwei Holzrampen, die Holzbarrieren und
  niedrigen Holzblöcke auf der Strecke, die Fußgängerbrücke, die Schilder, Regen,
  Musik und Himmel.
- Alle Entities der alten Map unverändert (Checkpoints, Startplätze, `func_static` mit
  `onlyTrackLength`).
- Die hohen Wände bleiben als unsichtbarer `common/clip`, die Kollision ist also
  dieselbe wie vorher (Rundenzeit um 34 s). Die AAS der alten Map passt deshalb weiter;
  sie bekommt nur die Prüfsumme der neuen BSP.

## Der Fels

Entlang jedes Rings der alten Wandlinie ein Netz aus Reihen (Fuß bis Kante) und Spalten
(etwa alle 140 Units). Jeder Punkt sitzt um ein eigenes Maß hinter der Wandlinie:

- zwei Reihen springen als Simse zurück (eigene Textur, Geröll),
- Risse schneiden alle paar Spalten 35 bis 80 tief ein,
- oberhalb des Clip-Deckels (291) lehnt der Fels stellenweise hinaus, in der Schlucht
  nach dem Start (Slot Canyon) fast überall,
- an der Kante läuft eine Abdeckung zurück aufs Plateau,
- in Abschnitten steht der Fuß 46 bis 120 zurück, davor liegt Geröll.

Jedes Dreieck des Netzes ist ein dünnes Prisma (Vorderseite texturiert, sonst caulk).
Nachbarn teilen ihre Eckpunkte; mit `q3map_nonplanar` und `q3map_shadeAngle 40`
verschmilzt q3map2 sie zu wenigen Flächen, Knicke über 40 Grad bleiben hart. Unterhalb
291 kommt kein Fels vor die alte Wandlinie (`validation.json`: `intrusion_count`).

Dahinter: ein Plateau als Höhenfeld (128 nah am Canyon, 256 und 512 weiter weg), die
inneren Blöcke als gestufte Mesas, zwölf Tafelberge ringsum im Regendunst. Nichts davon
ist befahrbar.

## Höhepunkte

| | Ort |
|---|---|
| Felsüberhang über dem Startgrid | Start |
| Slot Canyon: die Wände neigen sich oben zusammen | Passage nach dem Start |
| Felsnadel | Insel im Kreisverkehr |
| Schlucht unter der Fußgängerbrücke zwischen zwei Felsnasen | statt des Himmelslochs |
| Felsbogen | über der langen oberen Geraden |
| Geröllkegel | Ecken der Schleife oben rechts |
| Wasserfall in die Wassergrube (mit Sound) | Südwand über der Grube |
| Geröll, Felsbrocken und mehr Kakteen | langes Tal (Streckenlänge 1) |

## Texturen

`textures/q3r_canyoncruise/rock.jpg`, `rock_wet.jpg` (dunkler, am Fuß) und `ledge.jpg`
erzeugt der Generator selbst (kachelbare Voronoi-Platten, breiter als hoch, mit Rissen
und Körnung). `scripts/q3r_canyoncruise.shader` schreibt er auch; der Hintergrund
(`rock_far`, `ledge_far`) bekommt gröbere Lightmaps (64). Der Wasserfall nutzt die Bilder
von `q3r_liquids/q3r_waterfall`, gedimmt für das Gewitterlicht.

## Bauen

```text
python tools/maptools/make_canyoncruise.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_sk1.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -vis -saveprt baseq3r/maps/q3r_sk1.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_sk1.map
python tools/maptools/make_aas_proxy.py --checksum baseq3r/maps/q3r_sk1.aas baseq3r/maps/q3r_sk1.bsp
```

Der letzte Schritt gibt der AAS (Inhalt von der alten Map) die Prüfsumme der neuen BSP. Gebaut mit q3map2 aus
NetRadiant Custom; rund 8.400 Draw-Surfaces, 83 Lightmaps.

`tests/test_canyoncruise_map.py` baut die Map im Speicher nach und prüft: kein Fels vor
der Wandlinie, keine Lücke im Felsnetz, alle Entities und alle übrigen Brushes der alten
Map unverändert, die Höhepunkte, die Shader.
