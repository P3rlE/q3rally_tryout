# Floodlight Speedway

Speedway unter Flutlicht, die drei Karten in einer ist: 4-Team-CTF auf dem Oval,
dazu Racing, Team Racing, Racing DM, Team Racing DM und Elimination auf drei
Streckenlängen, alle auch rückwärts. Nachfolger der Blockout-Box „Flag Frenzy
Speedway" (`q3r_ctf4_01`). Erzeugt von `tools/maptools/make_floodlight.py`
(Python 3 + Pillow, nutzt `tools/maptools/q3r_mapgen`).

**Stand: Stufe 1, spielbarer Blockout.** Geometrie und alle Entities, schlichte
Texturen (`q3r_layout`, Asphalt, Beton). Flutlichtmasten, Tribünen, Fahrerlager,
Parkplatz, Tankstelle und Details kommen in Stufe 2 und 3.

![Übersicht](floodlight_layout.png)

## Anlage

- **Oval:** abgerundetes Quadrat, Geraden 4.800 Units, Kurvenradius 1.400 (Mittellinie),
  Fahrbahn 1.024 breit, auf einem Damm 256 über dem Gelände. Vier Steilkurven mit
  16 Grad; die Überhöhung baut sich von 400 Units vor der Kurve bis 900 Units in die
  Kurve weich auf. Die Fahrbahn besteht aus Dreiecks-Prismen (auf dem Oval sechs
  Streifen quer, sonst zwei), deren Ecken die Nachbarn exakt teilen: keine Stufen,
  auch wo sich die Querneigung ändert. Außen eine Mauer mit Clip
  darüber, innen eine niedrige Mauer zum Infield.
- **Basen** außen an den Kurven (Blau NO, Rot NW, Grün SW, Gelb SO): Hof auf
  Streckenhöhe mit L-Halle, Flagge unter einem Dach in Teamfarbe. Je eine Boxengasse
  auf beide benachbarten Geraden (kurz vor der Kurve) und ein Tunnel unter der
  eigenen Kurve ins Infield (216 Units lichte Höhe).
- **Infield:** die Kranhalle aus dem alten Blockout, größer (1.792 im Quadrat), Tore
  zu allen vier Seiten, Brückenkran, Container als Deckung. Von der Mitte jeder Geraden
  führt eine Rampe ins Infield.
- **Außenring:** auf Geländehöhe um die ganze Anlage, Fahrbahn 768 breit, Mauern auf
  beiden Seiten. Ausfahrt von der Ostgeraden, Schikane im Nordosten (Fahrerlager),
  Wechselkurven im Westen (Parkplatz), Bogen im Südwesten (Servicebereich), Einfädeln
  auf die Südgerade. Im Norden zweigt die Verbindung der mittleren Länge ab und
  kommt auf der Nordgeraden zurück.

## Streckenlängen

Start/Ziel auf der Südgeraden (x = 900), gefahren gegen den Uhrzeigersinn.

| Länge | `g_trackLength` | Route | Runde | Checkpoints |
|---|---|---|---|---|
| Kurz | 0 | das Oval | 27.996 Units | 13 |
| Mittel | 1 | Ostgerade → Außenring Nordost → Verbindung → Nordgerade → Oval | 41.904 Units | 22 |
| Lang | 2 | Ostgerade → ganzer Außenring → Südgerade | 59.992 Units | 30 |

Die Rundenzeiten sind noch im Spiel zu messen. Checkpoints 1–3 (vor Kurve 1, in
Kurve 1, vor der Ausfahrt) teilen sich alle Längen; danach hat jede Länge ihre
eigenen (`onlyTrackLength`). Einer vor jeder Kurve, auf langen Abschnitten weitere,
mindestens 850 auseinander, alle still (spawnflag 4). Liste in `validation.json`.

`reversable 1`: alle drei Längen auch rückwärts. Die Startaufstellung (8 Plätze,
nummeriert) dreht das Spiel dafür selbst um.

**Bot-Routen:** `maps/q3r_floodlight_tl0.bpd`, `_tl1.bpd`, `_tl2.bpd` sind Entwürfe aus
dem Generator (Bezier-Griffe an die Mittellinie angepasst, größte Abweichung 60 / 62
/ 97 Units). Zum Verfeinern im RallyRoute-Editor.

## Modi und Längen über Keys

| Was | Keys | Wirkung |
|---|---|---|
| Sperren an Ausfahrt, Verbindung, Einfädeln | `gametype "ctf4"` | Außenring im CTF zu |
| Sperre Ausfahrt Ost | Racing-Modi, `onlyTrackLength "0"` | nur kurz zu |
| Sperre Verbindung an der Nordgeraden | Racing-Modi, `onlyTrackLength "02"` | nur mittel offen |
| Sperre Einfädeln Südgerade | Racing-Modi, `onlyTrackLength "01"` | nur lang offen |
| Quer über die Ostgerade (y = 700) | Racing-Modi, `onlyTrackLength "12"` | mittel und lang verlassen das Oval |
| Quer über die Nordgerade (x = 400) | Racing-Modi, `onlyTrackLength "1"` | mittel biegt nach Westen ab |
| Quer über die Südgerade (x = −1300) | Racing-Modi, `onlyTrackLength "2"` | lang biegt nach Osten ab |
| Ring an der Verbindung / quer über den Ring (x = 600) | `"2"` / `"1"` | trennt mittel und lang im Norden |
| Boxengassen, Infield-Rampen | Racing-Modi | Basen und Infield nur im CTF |
| Checkpoints, Start/Ziel, Startplätze | Racing-Modi | nicht im CTF |

Racing-Modi heißt `gametype "racing racing_dm team_racing team_racing_dm elimination"`.
Der Filter prüft mit `strstr`, ob der Name des laufenden Modus im Wert steht; Ghost Race
läuft als `racing` mit. Alle Sperren sind `func_static` (81 Brushes).

## Pickups

- **CTF4** (`gametype "ctf4"`): pro Basis Raketenwerfer, Granatwerfer, Munition, große
  Gesundheit, Treibstoff, NOS; im Tunnel Schrotflinte; im Infield Plasma, Gesundheit;
  in der Halle Quad (Mitte), Railgun und gelbe Rüstung; NOS mitten auf jeder Geraden.
- **Rennen:** 24 Pickups entlang der Strecken. Waffen nur in Racing DM, Team Racing DM
  und Elimination; NOS, Treibstoff, Gesundheit und Rüstung in allen Rennmodi.

## Bauen

```text
python tools/maptools/make_floodlight.py
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -meta -custinfoparms -keeplights baseq3r/maps/q3r_floodlight.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -vis -saveprt baseq3r/maps/q3r_floodlight.map
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -light -custinfoparms -fast -shade -filter -super 2 -bounce 1 baseq3r/maps/q3r_floodlight.map
python tools/maptools/make_floodlight.py --aasproxy
q3map2 -game quake3 -fs_basegame baseq3r -fs_basepath <repo> -bsp -custinfoparms baseq3r/maps/q3r_floodlight_aasproxy.map
bspc -forcesidesvisible -optimize -bsp2aas baseq3r/maps/q3r_floodlight_aasproxy.bsp
python tools/maptools/make_aas_proxy.py --checksum baseq3r/maps/q3r_floodlight_aasproxy.aas baseq3r/maps/q3r_floodlight.bsp
```

Der Generator schreibt die Map, `scripts/q3r_floodlight.shader` (und den Eintrag in
`shaderlist.txt`), `scripts/q3r_floodlight.arena`, die drei Entwurfs-BPDs,
`floodlight_layout.png` und `validation.json`.

Gebaut mit q3map2 aus NetRadiant Custom 20241217 und bspc von TTimo.

## Geprüft

- **Kompilieren:** kein Leak; BSP 13,5 MB, 11.354 Brushes, 141 Lichter (Platzhalter für
  die Flutlichter).
- **Fahrbahn:** auf allen Straßen in 7 Spuren alle 4 Units abgetastet: keine Lücke, an
  keiner Blockgrenze ein Sprung über 1 Unit. Ecken näher als 2 Units an einer
  1024er-Blockgrenze (`_blocksize`) liegen genau darauf, sonst fällt ein Splitter des
  Brushes aus dem Blatt und lässt einen Spalt.
- **AAS:** über die Ersatzkarte (`make_floodlight.py --aasproxy`, siehe
  `docs/maps/aas_proxy.md`), weil bspc die Dreiecks-Fahrbahn nicht schafft (zu viele
  Brush-Seiten): 16.942 Areas, 4 Cluster.
- **BSP-Prüfung:** kein Startpunkt, keine Flagge und kein Pickup in einem Brush. Alle
  drei Routen auf Fahrhöhe frei (Mitte und beide Ränder), ebenso Boxengassen, Tunnel
  und Infield-Rampen.

## Offen

- Im Spiel testen: Steilkurven (nach dem Umbau auf 16 Grad), Übergänge Boxengasse/Oval, Sperren je Modus und Länge,
  Rückwärts-Rennen, Rundenzeiten.
- CTF-Bots: Ob bspc die `func_static`-Sperren in die AAS übernimmt, ist offen. Wenn
  nicht, planen Bots im CTF über den gesperrten Ring; der Umweg ist aber nie kürzer.
- BPDs verfeinern, danach in die Racing-Rotationen aufnehmen.
- Stufe 2: Flutlichtmasten, Tribünen, Fahrerlager, Parkplatz, Tankstelle, Brücke im
  Norden. Stufe 3: Texturen, Anzeigeturm mit Live-Score, Banner, Levelshot.
