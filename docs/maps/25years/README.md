# 25 Years Circuit (q3r_25years)

Rundkurs zum 25. Geburtstag von Q3Rally (2002 – 2027): eine Runde durch alle
Landschaften der Mod, bei Sonnenuntergang. Erzeugt von `tools/maptools/make_25years.py`.

**Stand: Stufe 1.** Strecke, Gelände, Bauwerke, Checkpoints, Startaufstellung, Bot-Route
und AAS sind fertig. Bäume im Wald, Dekor im Canyon, Fassadentexturen der Stadt, das
Festgelände am Ziel und das Feuerwerk folgen in den nächsten Stufen.

![Layout](25years_layout.png)

## Strecke

Rund 120.600 Units (etwa 5 km) pro Runde, geschätzt gut drei Minuten Fahrzeit, 3 Runden.
Größte Steigung 12,9 %, engster Radius 397 Units (Mittellinie).

| Abschnitt | Was passiert |
|---|---|
| Start | Start-/Zielgerade am See, Startaufstellung mit 8 Plätzen, Banner „25 YEARS OF Q3RALLY · 2002 – 2027“ |
| Wald | Wiesen und Hügel nach Norden (Bäume folgen in Stufe 2) |
| Canyon | rote Felswände, die Straße liegt im Einschnitt eines Tafelbergs |
| Tunnel | durch einen Bergrücken, Betonwände, Deckenlampen |
| Staumauer | über die Krone eines Staudamms, links der Stausee, rechts der Abhang ins Tal |
| Abfahrt | durch einen Einschnitt hinunter ins Tal |
| Stadt | die Straßen bilden von oben eine „25“: 228 Häuser mit 4 bis 14 Stockwerken, Straßenlaternen |
| Brücke | über den Fluss, der vom Staudamm zum See läuft |
| Allee | zurück zur Start-/Zielgeraden |

`rally_startfinish` mit 3 Runden, dazwischen 42 Checkpoints (`rally_checkpoint`,
spawnflags 4), gesetzt nach der Bot-Route wie bei Riviera Run (siehe
[riviera/README.md](../riviera/README.md)).

## Bauen

```
python tools/maptools/make_25years.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_25years.map
q3map2 ... -vis -saveprt -fast baseq3r/maps/q3r_25years.map
q3map2 ... -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_25years.map
```

Das AAS entsteht über die Proxy-Karte (siehe [aas_proxy.md](../aas_proxy.md)), hier mit
gröberer Toleranz und ohne CSG, sonst braucht bspc Stunden:

```
python tools/maptools/make_aas_proxy.py --above 12 --below 40 baseq3r/maps/q3r_25years.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -bsp -custinfoparms baseq3r/maps/q3r_25years_aasproxy.map
bspc -nocsg -forcesidesvisible -optimize -bsp2aas baseq3r/maps/q3r_25years_aasproxy.bsp
python tools/maptools/make_aas_proxy.py --checksum baseq3r/maps/q3r_25years_aasproxy.aas baseq3r/maps/q3r_25years.bsp
```

Die Proxy-Karte hat über 270.000 Brush-Seiten, mehr als `Q3_MAX_MAP_BRUSHSIDES`
(0x40000) im bspc von TTimo (github.com/TTimo/bspc). Damit läuft ein Array über und
bspc stürzt in `Q3_FindVisibleBrushSides` ab. Gebaut wurde mit höheren Grenzen:
`Q3_MAX_MAP_BRUSHSIDES 0x100000` in `q3files.h`, `MAX_MAPFILE_PLANES 1048576` und
`MAX_MAPFILE_BRUSHES 131072` in `qbsp.h`.
