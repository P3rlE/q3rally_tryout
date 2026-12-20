# Canyon Cruise (q3r_sk1)

Rundkurs durch einen Canyon für Racing, Team Racing und Elimination, von SystemKrash und
insellium. Neubau der Umgebung als Sandstein-Canyon: Strecke, Breiten, Checkpoints, Startplätze,
beide Streckenlängen, alle Entities und die BPDs bleiben. Erzeugt von
`tools/maptools/make_canyoncruise.py` (Python 3 + numpy + scipy + shapely + Pillow) aus der
alten Map `tools/maptools/src/q3r_sk1_orig.map`.

![Grundriss](overview.png)

## Stand: Probe (Stufe 1)

Der neue Fels steht rundum. Die Abschnitte 1 (Start) und 2 (Klamm nach dem Start) haben ihre
Besonderheiten schon: Felsdach über dem Startgrid, Klamm mit glatt ausgewaschenen Rillen und
Wänden, die sich oben zusammenneigen. Fluss, Bahnlinie, Hoodoo, Felsbogen, Mine, Trockental und
die Tafelberge im Hintergrund folgen in den nächsten Stufen.

## Was bleibt, was geht

- Bleibt: Boden, Straße, Checkpoints, Startplätze, Schilder, `func_static` mit
  `onlyTrackLength`, Regen, Musik, Himmel, der Clip-Deckel bei 291.
- Die niedrigen Holzklötze auf der Strecke stehen an derselben Stelle: Kollision als Clip-Brush wie
  vorher, darüber eine raue Sandsteinhaut (Modell, ein paar Units Spiel nach außen).
- Ton: Der Dauer-Regen (21 Lautsprecher und `music`) ist raus, den Regen spielt das Wettersystem nur,
  wenn es regnet. Sieben der Lautsprecher spielen leisen Wind (`sound/world/wind1`, `wind2`).
- Weg: die alten Holzwände samt Deckeln, die hohlen Himmelskästen, die Clip-Kästen über den
  Blöcken, die Sprungrampe nach dem Kreisverkehr, die Leiter und der Durchbruch (die Abkürzung
  konnten Bots nicht fahren) und die Lampe darin.

## Bauweise

- **Wandfuß:** die Wandlinie der alten Map (Boden minus alte Wände, Lücken geschlossen),
  kleine Schlaufen herausgeschnitten (die alte Linie berührte sich an der Inselspitze selbst und faltete dort den Fels), vereinfacht, mit Chaikin geglättet, alle 56 Units ein Punkt.
- **Kollision:** unsichtbare Clip-Prismen genau entlang dieses Fußes, 48 tief in den Fels, bis
  über den Deckel. Was man sieht, ist was man trifft: Unter 291 steht der Fels nie vor dem Fuß
  und höchstens 12 (unten) bis 48 (oben) Units dahinter.
- **Fels:** OBJ-Modelle (`models/mapobjects/q3r_canyoncruise/rock_*.obj`, je ein
  `misc_model`), von q3map2 als Meta-Flächen mit Lightmap ins BSP gebacken. Waagerechte
  Schichten, die im ganzen Canyon gleich liegen: harte als fast senkrechte Wand, weiche als
  Rücksprung, die Wand tritt nach oben treppenartig zurück, dazwischen Simse. Senkrechte Klüfte,
  große Buchten und Pfeiler weiter oben. Oben eine Kappe zurück aufs Plateau.
- **Plateau:** grobes Höhenfeld hinter der Kante. **Vis:** strukturelles Caulk in den
  Felsmassen. **Himmel:** neuer Kasten um alles.
- Hinweis: q3map2 liest OBJ als Y-oben und dreht nach Z-oben; der Generator schreibt deshalb
  `(x, z, -y)`.

## Texturen

- `sandstone.jpg`: Foto ambientCG **Rock029** (CC0) mit darübergelegter waagerechter Schichtung.
- `ledge.jpg`, `plateau.jpg`: Foto ambientCG **Ground088** (CC0).
- `strata.jpg`: Farbbänder der Schichten nach Höhe mit Wüstenlack-Streifen, als zweite Stufe
  (`GL_DST_COLOR GL_SRC_COLOR`, Mittelgrau neutral).
- Die Originalfotos liegen in `tools/maptools/src/ambientcg/`.

## Bauen

```text
python tools/maptools/make_canyoncruise.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_sk1.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -vis -saveprt baseq3r/maps/q3r_sk1.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_sk1.map
python tools/maptools/make_aas_proxy.py --checksum baseq3r/maps/q3r_sk1.aas baseq3r/maps/q3r_sk1.bsp
```

bsp etwa 2 s, vis etwa 1 min, light etwa 1 min (2 Threads). Rund 95.000 Felsdreiecke, BSP etwa
13 MB, 46 Lightmaps. Die AAS ist für die Probe die alte mit neuer Prüfsumme; die Fahrfläche ist
fast gleich. Für die fertige Map wird sie neu gebaut.
