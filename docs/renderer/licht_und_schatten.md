# Licht und Schatten: Bestandsaufnahme (Stufe 1)

Stand: Januar 2027, Renderer `renderergl2` (OpenGL2) nach #1748. Diese Stufe
ändert nichts am Spiel. Sie beschreibt, welche Licht- und Schattenwege es gibt,
wie sie zusammenspielen, was dabei schiefgeht und wie es weitergehen kann.

Grundlage:
- der Code (`engine/code/renderergl2`, `engine/code/cgame/cg_players.c`,
  `engine/code/q3_ui/ui_advanced_graphics.c`);
- alle 50 BSPs in `baseq3r/maps`;
- Vergleichsbilder aus vier Testszenen (Abschnitt 6);
- das Messskript für echte Bildraten (Abschnitt 7).

Bildraten lassen sich in der Testumgebung nicht messen, sie rechnet ohne Grafikkarte
(llvmpipe). Die Kosten in Abschnitt 3 sind deshalb gezählt (Pässe, Abtastungen) und
nicht gemessen.

OpenGL1 (`renderergl1`) kennt keinen dieser Wege außer dem eingebrannten Licht, den
klassischen Dlights und dem Schattenfleck. Scheinwerfer sind dort runde Punktlichter.

## 1. Überblick

Diese Wege gibt es, in der Reihenfolge eines Frames (`RE_RenderScene`, `tr_scene.c`):

| # | Weg | wann gerechnet | Ergebnis |
|---|---|---|---|
| 1 | Dlight-Würfelschatten | `r_dlightMode 2` | ungenutzt (Vorgabe 0) |
| 2 | pshadow (projizierte Modellschatten) | `cg_shadows 4` | Altlast aus ioquake3, Vorgabe 1 |
| 3 | **Sonnenschatten**, drei Kaskaden | jeder Frame, Map mit `q3gl2_sun` | Tiefenkarten |
| 3b | Sonnenschatten, Kaskade 4 (ganze Map) | nur wenn sich die Sonne ändert | Tiefenkarte |
| 4 | **Scheinwerferschatten** | jeder Frame, die 2 nächsten | Tiefenkarten (Map und Modelle) |
| 5 | Autoreflexion (Würfelkarte) | 1 bis 6 Seiten pro Frame | `$dynamicreflection` |
| 6 | **Lampenschatten** | bis 4 Lampen, Modelle jeden Frame | Tiefenkarten (Map zwischengespeichert) |
| 7 | Hauptansicht, Tiefen-Vorpass | immer | Tiefe |
| 8 | Schattenmaske | Vollbild-Pass | Rot: Sonne; Grün: Lampen |
| 9 | SSAO | Vollbild-Pass | Verdeckung |
| 10 | Flächen mit **eingebranntem Licht** | immer | Lightmap × Maske |
| 11 | Dlights (klassisch, projiziert) | pro Licht und Fläche | additiv |
| 12 | **Scheinwerfer, Rück-, Brems-, Rückfahrlicht** | pro Licht und Fläche | additiv |
| 13 | Schattenfleck unter dem Auto | cgame, `cg_shadows 1` | Decal |
| 14 | HDR, Tonemapping, Auto-Belichtung | Nachbearbeitung | |

Fett: die Wege, die man im Spiel als Licht oder Schatten sieht. Dazu kommen rund 30
Cvars (Abschnitt 4).

## 2. Die Wege einzeln

### 2.1 Eingebranntes Licht

- **Wände und Boden:** Lightmaps von q3map2, mit `r_deluxeMapping` für die
  Lichtrichtung (Normal Maps, Glanz). Das ist das meiste Licht jeder Map.
- **Modelle (Autos, Props):** Sie holen ihr Licht aus dem Lightgrid.
- **`r_sunlightMode 1` (Vorgabe):** Die Sonne steckt schon in der Lightmap. Der
  Sonnenschatten dunkelt dann die *ganze* Lightmap ab
  (`lightColor *= shadow * (1 - ambient) + ambient`, `lightall_fp.glsl`). Darin
  steckt auch das Licht aller Lampen.
- **`r_sunShadowCasters 1` (Vorgabe):** Echtzeit-Sonnenschatten kommen nur von
  Modellen; die Schatten der Map selbst sind in der Lightmap. Damit die Map nicht
  doppelt dunkel wird, wird ein Modellschatten nur dort gezeichnet, wo die Map in
  der Sonne liegt (Kaskade 4).

### 2.2 Sonnenschatten

- `R_RenderSunShadowMaps` (`tr_main.c`), `shadowmask_fp.glsl`. Nur auf Maps, deren
  Himmels-Shader `q3gl2_sun` hat (oder mit `r_forceSun`).
- **Kaskaden:** 3 Kaskaden bis `r_shadowCascadeZFar` (Vorgabe 1024, also etwa neun
  Autolängen), jeder Frame, nur Modelle. Dazu Kaskade 4 über die ganze Map, nur die
  Map, einmal pro Level (neu, wenn sich die Sonne ändert).
- **Filter:** fest 2 Texel, Stärke über `r_shadowFilter`:
  - 0: 1 Abtastung, hart und treppig;
  - 1: 3 gedrehte Abtastungen;
  - 2: 9 gedrehte Abtastungen.

  Der Drehwinkel kommt aus einer Zufallsfunktion, die `mod(123456789., …)` statt
  `fract(…)` nimmt. Sie liefert große Werte statt 0 bis 1. Als Winkel funktioniert
  das, aber das Rauschen ist vermutlich ungleichmäßig (nicht getestet).
- **Übergänge:** Von einer Kaskade zur nächsten wird hart umgeschaltet, nicht
  überblendet. Hinter der letzten Modell-Kaskade (ab etwa 1024 Einheiten) enden
  Autoschatten abrupt.
- **Sonne auf der Map:** Ob die Map an einer Stelle in der Sonne liegt (Kaskade 4),
  wird großzügig entschieden: Es reicht, wenn die Hälfte der Abtastungen in der Sonne
  liegt (`* 2.0`). Das gibt harte Ränder an Kanten von Map-Schatten.
- Modelle *empfangen* Sonnenschatten (Autos im Schatten eines anderen Autos).

### 2.3 Lampenschatten

- `R_LoadLamps` (`tr_bsp.c`), `R_SelectLampShadows` und `R_RenderLampShadowMaps`
  (`tr_main.c`), `lampshadow_fp.glsl`.
- **Quelle:** die `light`-Entities der Map. Sie müssen mit `q3map2 -keeplights` in
  der BSP bleiben.
- **Auswahl:** Jede Lampe bekommt pro Frame eine Wertung, wie viele Modelle sie wie
  hell beleuchtet. Die besten 4 (`r_lampShadows`) bekommen einen Platz, mit
  Hysterese und 300 ms Einblenden.
- **Schattenkarten:** pro Lampe zwei: Modelle jeden Frame, die Map nur, wenn die
  Lampe neu dazukommt. Punktlichter schauen mit 120° nach unten, Spots auf ihr Ziel.
- **Schlüssel an Lampen:** `_q3r_shadowrange`, `_q3r_spotorigin` mit `radius`, und
  seit #1748 `_q3r_lampsize`.
- **Filter seit #1748:** Halbschatten nach Lampengröße (PCSS), 12 + 24
  Abtastungen. Ausblenden am Sichtrand der Lampe und bei schwachen Lampen.
- **Wie dunkel:** `1 - Stärke × Anteil × (1 - Modellschatten)`. Der Anteil der Lampe
  ist geschätzt: `sqrt(Licht × 117 / Abstand²)`. Er stammt nicht aus der Lightmap.
  Der Wert wird mit der *ganzen* Lightmap multipliziert, also auch mit dem Licht
  anderer Lampen und der Sonne, und ohne Farbe.
- Nur Map-Flächen empfangen Lampenschatten, Autos und Props nicht.
- Wo die Lampe selbst die Map nicht erreicht (ihre Map-Schattenkarte), wird der
  Autoschatten weggenommen, ebenfalls großzügig mit `* 2.0`. Das gibt die hellen
  Streifen an den Säulen der Hebebühnen in Project 25.

### 2.4 Scheinwerfer und Rücklichter

- `cg_players.c` (`trap_R_AddSpotLightToScene`), `R_RenderSpotShadowMaps` (`tr_main.c`),
  `ForwardSpotLights` (`tr_shade.c`), `spotlight_fp.glsl`.
- **Lichter pro Auto:** ein Scheinwerferkegel (Radius 1600) bei eingeschaltetem Licht
  (`headlights`). Dazu Rück-, Brems- und Rückfahrlicht, die nie Schatten werfen.
- **Kosten:** Jeder Kegel ist ein eigener additiver Pass über jede Fläche in seiner
  Reichweite. Mit acht Autos sind das bis zu vier Kegel × acht Autos auf denselben
  Flächen.
- **Schatten:** nur für die 2 Scheinwerfer, die der Kamera am nächsten sind
  (`r_headlightShadows`). Nach Entfernung sortiert, ohne Einblenden: Wechselt die
  Reihenfolge, springt der Schatten an und aus.
- **Schattenkarte:** Map *und* Modelle, jeden Frame, bis 2048² (`Ultra`). Die Lampen
  speichern ihre Map-Karte zwischen, die Scheinwerfer nicht.
- **Filter:** 4 feste Abtastungen im Abstand von 1 Texel, also harte, treppige
  Kanten.
- **Kegel ohne Schattenkarte** (alle außer den zwei nächsten, alle Rücklichter)
  werden durch nichts verdeckt. Sie leuchten durch Wände und Autos.
- **Textur:** Der Pass nimmt die erste Texturstufe mit `tcGen texture`. Flächen mit
  `tcGen vector` (welt-gekachelte Texturen) oder `tcGen environment` haben keine
  solche Stufe und werden mit weißer Textur beleuchtet, also zu hell und ohne Muster.
  Das betrifft rund 470 Shader, vor allem die generierten Maps: 25 Years, Riviera,
  Quarry, Crossroads, Timber Run, Ridge Pass, Canyon Rush, Funland, Project 25.

### 2.5 Dlights (klassisch)

- Alles, was `trap_R_AddLightToScene` nutzt: Mündungsfeuer, Explosionen, Items.
- `r_dlightMode 0` (Vorgabe) projiziert eine Lichttextur (`ProjectDlightTexture`),
  pro Licht und Fläche ein Pass. Keine Schatten.
- `r_dlightMode 1` (pro Pixel) und `2` (mit Würfelschatten) gibt es, sie sind aber
  ungenutzt und ungetestet.

### 2.6 Schattenfleck und alte Schattenarten (cgame)

- **`cg_shadows 1`:** ein Decal unter dem Auto (`CG_PlayerShadow`, fest 64 groß),
  ausgerichtet nach der Fahrtrichtung. Mit Echtzeit-*Sonnen*schatten wird er auf
  halbe Stärke gesetzt (`cgs.sunShadows`). Bei Lampen- oder Scheinwerferschatten
  bleibt er voll, dann liegen zwei Schatten übereinander.
- **`cg_shadows 2/3/4`:** Stencil, planare Projektion und pshadow aus ioquake3.
  Der Renderer liest dafür direkt `cg_shadows` (`r_shadows = Cvar_Get("cg_shadows")`).
  Diese Arten sind nicht für Autos abgestimmt und tauchen im Grafikmenü nicht auf.

### 2.7 SSAO, Autoreflexion, HDR

- **SSAO:** `r_ssao 1` mit 12, `2` mit 24 Abtastungen; Vollbild; braucht den
  Tiefen-Vorpass. Sie liegt auch über der Verdeckung, die schon in der Lightmap steckt.
- **Autoreflexion:** `r_carReflections 1/2/3` rendert 1, 2 oder 6 Würfelseiten pro
  Frame, ohne Dlights und ohne Lampenschatten. Seit der ersten Optimierung (nach
  7.1) höchstens `r_carReflectionRate` ganze Würfel pro Sekunde (Vorgabe 20), ohne
  Flächen und Modelle unter `r_carReflectionMinSize` Texeln (Vorgabe 2) und mit
  dem niedrigsten LOD der Modelle.
- **HDR:** mit Tonemapping und Auto-Belichtung (`r_hdr`, `r_toneMap`,
  `r_autoExposure`). Kein Schattenthema, aber die Auto-Belichtung ändert, wie dunkel
  ein Schatten wirkt.

## 3. Kosten pro Frame (gezählt)

Mit Pers Einstellungen (`Ultra`).

| Weg | Tiefen-Renderings pro Frame | Vollbild-Abtastungen pro Pixel | Flächen-Pässe |
|---|---|---|---|
| Sonne | 3 × Modelle (2048²) | 9 (eine Kaskade) + 9 (Kaskade 4), wo ein Modellschatten ist | – |
| Lampen | bis 4 × Modelle (1024²), Map nur bei Wechsel | bis 4 × 12, in Halbschatten + 24 und + 4 | – |
| Scheinwerfer | 2 × Map + Modelle (2048²) | – | pro Kegel und Fläche: 1 Pass mit 4 Abtastungen |
| Rücklichter | – | – | pro Kegel und Fläche: 1 Pass |
| SSAO | – | 24 | – |
| Reflexion | 2 Würfelseiten (Map, Sky, ferne Modelle) | – | – |

Nach dieser Zählung wären die **Scheinwerfer** am teuersten. Gemessen ist das mit einem
Auto nicht so: Am meisten kostet die Autoreflexion (7.1). Die Zählung gilt für viele
Autos:
- Die Map wird in zwei Schattenkarten jeden Frame neu gezeichnet.
- Jeder Kegel ist ein zusätzlicher Pass über alle beleuchteten Flächen.

Das wächst mit der Zahl der Autos und lässt sich nur auf einem echten Rechner messen
(Abschnitt 7).

## 4. Cvars und Menü

Das Grafikmenü (`ui_advanced_graphics.c`) hat vier Stufen (niedrig, mittel, hoch,
ultra) und schaltet damit unter anderem:

| Cvar | Stufen | Vorgabe | bei Per |
|---|---|---|---|
| `r_sunShadows` | 0/1/1/1 | 1 | 1 |
| `r_shadowMapSize` | 512/1024/1024/2048 | 1024 | 2048 |
| `r_shadowFilter` | 0/1/1/2 | 1 | 2 |
| `r_lampShadows` | 0/1/2/4 | 2 | 4 |
| `r_lampShadowMapSize` | 256/512/512/1024 | 512 | 1024 |
| `r_headlightShadows` | 0/1/2/2 | 2 | 2 |
| `r_headlightShadowMapSize` | 512/1024/1024/2048 | 1024 | 2048 |
| `r_ssao` | 0/0/1/2 | 1 | 2 |

Nicht im Menü, aber wirksam:
- `r_sunlightMode`, `r_sunShadowCasters`, `r_shadowBlur`, `r_shadowCascadeZNear`,
  `r_shadowCascadeZFar`, `r_shadowCascadeZBias`;
- `r_lampShadowStrength`;
- `r_headlights`, `r_headlightIntensity`;
- `r_dlightMode`, `r_pshadowDist`, `r_forceSun`, `cg_shadows`.

Auffällig:
- **Namen:** drei Namensmuster für die Kartengröße (`r_shadowMapSize`,
  `r_lampShadowMapSize`, `r_headlightShadowMapSize`).
- **Latch:** Sechs der acht Menü-Cvars brauchen `vid_restart`.
- **`cg_shadows`:** regelt zugleich cgame und Renderer.

## 5. Maps

50 BSPs: 47 haben eine Sonne für q3map2 (`q3map_sun`), aber nur **38** schalten
Echtzeit-Sonnenschatten ein (`q3gl2_sun` im Himmels-Shader). Keine haben Night City,
Drag Night, Babel, David 5, Demo Bowl, DM 02, CTF 04, Floodlight, Rooftop,
Project 25 und die zwei Testmaps. 21 behalten
ihre Lampen (`-keeplights`). Nur 6 nutzen die `_q3r_`-Schlüssel (Project 25, Floodlight,
Lava Falls, CTF 1, CTF 4, Demo Bowl). Ohne Lampen in der BSP gibt es keine
Lampenschatten. Ohne Schlüssel werfen alle Lampen Schatten, auch tiefe Wandfluter,
und jede gilt als Punkt mit Größe 32.

In der Tabelle heißt „Sonne“: Sonne für q3map2; mit Echtzeitschatten nur die 38 oben.

| Map | Lampen | Sonne | `_q3r_`-Schlüssel |
|---|---|---|---|
| q3r_25years | 129 | ja | 0 |
| q3r_floodlight | 144 | ja | 56 |
| q3r_ctf_04 | 164 | ja | 4 |
| q3r_p25reveal | 85 | nein | 81 |
| q3r_lavafalls | 77 | ja | 20 |
| q3r_dd_02 | 69 | ja | 0 |
| q3r_ctf_01 | 50 | ja | 32 |
| q3r_ctf4_03 | 49 | ja | 0 |
| q3r_david4, q3r_david5 | 45 | ja / nein | 0 |
| q3r_funland | 43 | ja | 0 |
| q3r_dm02, q3r_sundown | 40 | ja | 0 |
| q3r_demobowl | 34 | ja | 6 |
| q3r_babel | 24 | ja | 0 |
| q3r_ridgepass | 16 | ja | 0 |
| q3r_rooftop, q3r_riviera | 14, 12 | ja | 0 |
| q3r_school_08, q3r_tutorial | 7 | ja | 0 |
| q3r_country01 | 4 | ja | 0 |
| die übrigen 29 | 0 | (meist) ja | 0 |

## 6. Befunde

Nach Wirkung geordnet. **S** = sieht man deutlich, **K** = kostet Leistung,
**P** = Pflege/Bedienung.

| # | Befund | Art | Weg |
|---|---|---|---|
| B1 | Scheinwerfer beleuchten welt-gekachelte Flächen (`tcGen vector`, etwa 470 Shader) mit weißer statt echter Textur | S | 2.4 |
| B2 | Kegel ohne Schattenkarte (alle außer den 2 nächsten Scheinwerfern, alle Rücklichter) leuchten durch Wände und Autos | S | 2.4 |
| B3 | Scheinwerferschatten: 4 Abtastungen, harte Treppen; springen ohne Einblenden, wenn die nächsten zwei wechseln | S | 2.4 |
| B4 | Doppelte Schatten: Der Fleck unter dem Auto bleibt voll bei Lampen- und Scheinwerferschatten (nur bei Sonne halbiert) | S | 2.6 |
| B5 | Sonne: hartes Umschalten zwischen den Kaskaden; Autoschatten enden ab etwa 1024 Einheiten abrupt | S | 2.2 |
| B6 | Sonne und Lampen dunkeln die *ganze* Lightmap ab (auch das Licht anderer Quellen); der Anteil einer Lampe ist geschätzt, nicht aus der Lightmap | S | 2.1, 2.3 |
| B7 | „Map in der Sonne oder von der Lampe erreicht?“ mit `* 2.0`: harte Kanten und helle Streifen (Säulen in Project 25) | S | 2.2, 2.3 |
| B8 | Drei verschiedene Filter: Sonne 1/3/9 Abtastungen, Lampen PCSS, Scheinwerfer 4; jede Schattenart sieht anders aus | S | 2.2–2.4 |
| B9 | Scheinwerfer: Map in zwei Schattenkarten jeden Frame neu (Lampen speichern zwischen), jeder Kegel ein Pass über alle Flächen | K | 2.4 |
| B10 | Autos und Props empfangen keine Lampenschatten, wohl aber Sonnenschatten | S | 2.3 |
| B11 | Nur 21 von 50 Maps behalten ihre Lampen, nur 6 nutzen die Lampenschlüssel | S | 5 |
| B12 | Rund 30 Cvars, drei Namensmuster, die meisten mit `vid_restart`; `cg_shadows` regelt auch den Renderer; Altlasten (`cg_shadows` 2–4, `r_dlightMode` 1–2) | P | 4 |
| B13 | Drehrauschen im Sonnenfilter aus einer fehlerhaften Zufallsfunktion (`mod` statt `fract`), Wirkung ungetestet | S? | 2.2 |

B2 ist nur aus dem Code abgeleitet, auf Bildern noch nicht belegt.

### Bilder

**Doppelter Schatten (B4):** Project 25, Garage, Lampenschatten an. Links liegen der
Fleck und der Lampenschatten übereinander, in der Mitte nur der Fleck, rechts nur der
Lampenschatten.

![Garage](bilder/garage_doppelschatten.jpg)

**Scheinwerfer auf welt-gekacheltem Boden (B1):** Project 25, Hallenboden
(`tcGen vector`). Links die alten runden Lichter, rechts der Kegel: Im Lichtkegel
verschwindet die Bodentextur, der Kegel ist eine glatte grau-weiße Fläche.

![Scheinwerfer](bilder/scheinwerfer_tcgen.jpg)

**Nacht:** oben Night City mit und ohne Scheinwerferschatten, unten Floodlight mit und
ohne Lampenschatten. Dabei fiel auf: Der Scheinwerfer überstrahlt die helle Wand in
der Tunneleinfahrt von Floodlight zu Weiß. Das gehört zu B1/B6 und wird in Stufe 3
geprüft.

![Nacht](bilder/nacht.jpg)

**Lampenschatten #1747 und #1748** (Garage, gleiche Stelle): erst nur gefiltert,
dann mit Halbschatten.

![Lampenschatten](bilder/lampenschatten_vorher_nachher.jpg)

In 25 Years zeigen die Testbilder keinen Unterschied zwischen Sonnenschatten an und
aus. Das Auto stand an beiden Stellen im eingebrannten Schatten, und dort werden
Modellschatten absichtlich nicht gezeichnet (2.1). Für Stufe 2 braucht es sonnige
Stellen.

## 7. Messen auf dem eigenen Rechner

`tools/render_bench/make_shadowbench.py` schreibt `baseq3r/shadowbench.cfg`. Im Spiel:

```text
exec shadowbench
```

Das Skript fährt vier Maps an (Project 25, 25 Years, Night City, Floodlight), je zwei
feste Stellen mit dem Auto. Es misst jeweils 300 Frames mit `com_speeds 1`:
- mit allen Einstellungen;
- ohne Lampenschatten, ohne Scheinwerferschatten, ohne Fleck, ohne Reflexion;
- am Ende jeder Map mit `vid_restart` ohne Sonnenschatten und ohne SSAO.

Danach stellt es die Werte aus der Konfiguration wieder her, mit der die Datei erzeugt
wurde. Das Ergebnis landet in `qconsole.log`. Auswerten:

```text
python3 tools/render_bench/parse_shadowbench.py qconsole.log
```

`shadowbench.cfg` ist nicht im Repository, weil sie die Werte einer bestimmten
Konfiguration zum Wiederherstellen enthält; erzeugt wird sie mit
`--config q3config.cfg`. Der Lauf dauert bei 100 FPS etwa 10 bis 15 Minuten; dabei
nichts anfassen.

Die Tabelle zeigt pro Stelle die mittlere Frame-Zeit, das 95-%-Perzentil, die FPS und
wie viele Millisekunden jedes abgeschaltete System spart. `com_speeds` misst die Arbeit
eines Frames ohne die Wartezeit von `com_maxfps`; das Skript setzt `com_maxfps 1000`.
In der Testumgebung ist der Ablauf mit Project 25 geprüft (alle 14 Messungen
kommen im Log an und werden ausgewertet); die Zahlen von dort sagen nichts, die
Software-Grafik braucht 150 bis 200 ms pro Frame.

Für Scheinwerfer gibt es einen eigenen Lauf, weil das Licht mit dem Befehl
`headlights` umgeschaltet wird (`--headlights`, schreibt `shadowbench_hl.cfg`): Night
City, Floodlight, die Bühne in Project 25 und der Start in 25 Years, je aus, an und an
ohne Schatten.

Für viele Autos gibt es einen dritten Lauf (`--bots`, schreibt `shadowbench_bots.cfg`):
Night City, Floodlight und der Start von 25 Years, je mit 0, 3 und 7 Bots. Die Bots
stehen auf der Startaufstellung (`bot_pause 1`), das eigene Auto steht dahinter und hat
das Licht aus. Das Licht der Bots schaltet die neue Cheat-Cvar `bot_headlights`
(1 an, 2 aus, 0 lässt es, wie es ist). Gemessen wird je Bot-Anzahl: Licht aus, an und
an ohne Schatten; die Bot-Anzahl steht in der Spalte „spot“. `bot_pause` hält auch den
Aufbau der Bot-Navigation an, deshalb schaltet das Skript es erst nach dem Laden der
Map ein.

### 7.1 Ergebnisse (Januar 2027)

Rechner: GeForce RTX 5050 Laptop, 1920 × 1080, Pers Einstellungen (`r_carReflections 2`,
`r_ssao 2`, `r_lampShadows 4`, Sonne und Schatten an), ein Auto, 150 Frames pro Messung.
Der Backend-Anteil (`bk`) ist fast die ganze Frame-Zeit: Die Grafikkarte bremst.

| Stelle | alles an | Reflexion | SSAO | Sonne | Lampen | Fleck |
|---|---|---|---|---|---|---|
| P25 Garage | 9,2 ms (108 FPS) | 1,9 | 0,7 | – | 0,4 | – |
| P25 Bühne | 7,5 ms (133) | 1,7 | – | – | – | – |
| 25 Years, Stelle 0 | 28,5 ms (35) | 5,3 | 2,7 | 1,4 | 0,5 | 0,4 |
| 25 Years, Start | 19,0 ms (53) | 2,2 | 0,5 | – | – | – |
| Night City 0 / 1 | 6,8 / 7,4 ms | 1,6 / 1,7 | 0,5 / 0,4 | – | – | – |
| Floodlight 0 / 1 | 14,4 / 15,4 ms | 1,4 / 2,5 | – | 0,2 / 0,9 | 0,5 / 0,7 | – / 0,8 |

Ersparnis in ms beim Abschalten; „–“ heißt: unter der Messunsicherheit.

- **Messunsicherheit:** Der Scheinwerferschatten war in diesem Lauf wirkungslos, weil
  das Licht aus war. Seine Spalte zeigt deshalb nur das Rauschen: etwa ±0,6 ms, in
  25 Years bis 2 ms.
- **Autoreflexion** ist überall der größte Posten: 1,4 bis 5,3 ms, also 10 bis 25 %
  der Frame-Zeit, schon mit einem einzigen Auto.
- **SSAO** kostet nur in 25 Years spürbar (bis 2,7 ms).
- **Sonne, Lampen, Fleck** kosten je unter 1 ms, außer der Sonne an der ersten Stelle
  in 25 Years (1,4 ms). Die Lampenschatten sind seit #1748 also nicht teuer.
- **Scheinwerfer** (eigener Lauf, ein Auto mit Licht an): Das Licht selbst kostet in
  Night City und Project 25 etwa 0,5 bis 0,6 ms, der Schatten davon etwa 0,25 ms. In
  Floodlight und 25 Years liegt der Unterschied im Rauschen. Mit einem Auto sind die
  Scheinwerfer also günstig; wie es mit acht Autos aussieht, ist noch nicht gemessen
  (die Kosten wachsen pro Kegel und Fläche, Abschnitt 3).
- **Mehr Autos** (Bot-Lauf, Startaufstellung, eigenes Auto dahinter):

  | Map | 1 Auto | 4 Autos, Licht aus / an | 8 Autos, Licht aus / an | Schatten (8 Autos) |
  |---|---|---|---|---|
  | Night City | 6,5 ms | 7,5 / 8,7 ms | 8,7 / 10,2 ms | 1,2 ms |
  | Floodlight | 14,9 ms | 15,1 / 16,7 ms | 18,9 / 20,5 ms | – |
  | 25 Years, Start | 13,3 ms | 15,1 / 17,6 ms | 17,8 / 20,5 ms | 0,3 ms |

  - Jedes Auto kostet schon ohne Licht 0,3 bis 0,6 ms. Es wird nicht nur einmal
    gezeichnet, sondern auch in die Sonnenkaskaden, die Lampen- und
    Scheinwerfer-Schattenkarten und die Reflexion.
  - Das Licht von 3 Bots kostet 1,2 bis 2,6 ms, das von 7 Bots kaum mehr (1,5 bis
    2,7 ms): Die Kegel der hinteren Autos treffen wenig Fläche im Bild.
  - Der Scheinwerferschatten kostet höchstens 1,2 ms (Night City, 8 Autos).
  - Die Startaufstellung von 25 Years hat eine andere Kamera als im ersten Lauf,
    deshalb 13,3 statt 19 ms.
- **Autoreflexion nach #1751** (Lauf `--reflect`, gleiche Stellen wie oben; Kosten =
  Zeit mit minus ohne Reflexion):

  | Stelle | vorher | nachher |
  |---|---|---|
  | P25 Garage / Bühne | 2,2 / 2,0 ms | 1,1 / 0,7 ms |
  | Night City 0 / 1 | 1,6 / 1,6 ms | 0,6 / 0,8 ms |
  | Floodlight 0 / 1 | 2,1 / 1,9 ms | 1,7 / 1,3 ms |
  | 25 Years 0 / 1 | 5,5 / 1,7 ms | 3,9 / 2,8 ms |

  Wo die Map mit über 100 FPS läuft, halbiert die Obergrenze von 20 Würfeln pro
  Sekunde die Kosten. Bei 35 bis 70 FPS (25 Years, Floodlight) greift sie kaum, dort
  zählen die Kosten pro Seite. Die Stelle 1 in 25 Years liegt im Rauschen dieser Map
  (bis 2 ms). `--reflect-tune` hat weitere Werte gemessen (Rate 10,
  Reichweite 2000, Mindestgröße 4 und alle drei zusammen). Keiner spart verlässlich
  mehr als das Rauschen, nur alle drei zusammen in 25 Years an Stelle 1 etwa 1 ms.
  Die Vorgaben bleiben (20, 4000, 2); die Reflexion sieht damit auch in 25 Years
  gut aus. In 25 Years an Stelle 0 bleiben 4 ms, die nicht mit der Zahl der Seiten
  sinken. Das gehört zur Map-Optimierung von 25 Years.
- **Modell-LOD in Schattenkarten nach #1753** (Lauf `--lod`, 8 Autos mit
  Scheinwerfern, zwei Runden; Mittel beider Runden in ms pro Frame):

  | Test | Night City | 25 Years |
  |---|---|---|
  | `all` (neu: LOD der Hauptansicht, keine Felgen in der Ferne) | 10,9 | 21,6 |
  | `oldlod` (`r_shadowLod 0`) | 10,9 | 21,3 |
  | `bias1` (`r_shadowLodBias 1`) | 10,5 | 21,0 |
  | `bias2` (`r_shadowLodBias 2`) | 11,0 | 21,1 |

  Derselbe Test schwankt zwischen den Runden um 0,4 ms (Night City) und bis 1,6 ms
  (25 Years). Kein Test ist verlässlich schneller. `bias1` liegt in allen vier
  Läufen vorn, `bias2` aber nicht; das passt nicht zu gesparter Geometrie und ist
  eher Zufall. Die RTX 5050 ist in den Schattenpässen nicht durch Dreiecke
  begrenzt. Die Vorgaben bleiben `r_shadowLod 1` und `r_shadowLodBias 0`: es gibt
  keinen sichtbaren Unterschied, gezählt sind es 3–9 % weniger Batches und 5–6 %
  weniger Dreiecke, was auf schwächeren Karten helfen kann.
- **25 Years** ist die einzige Map unter 60 FPS. Ohne alle gemessenen Systeme blieben
  an Stelle 0 noch etwa 19 ms. Der größte Teil ist die Map selbst (Flächen,
  Modelle, Draw-Calls), nicht Licht und Schatten. Der LOD-Lauf zeigt dazu viel
  CPU-Zeit: cgame etwa 4,5 ms pro Frame (Night City 2,5 ms) und das Spielmodul
  7–10 ms pro Serverframe (Night City 2–3 ms). Ursache war die Kollision (große
  BSP-Blätter, Checkpoints in der Vorhersage), siehe `docs/collision-cpu-time.md`.

## 8. Vorschlag für die nächsten Stufen

**Stufe 2: gemeinsamer Filter (S, etwa B3, B5, B8, B13)**
- Ein Filterbaustein für Sonne, Lampen und Scheinwerfer: PCSS mit Lichtgröße, gleiche
  Korrektur gegen Selbstschatten, gleiches Rauschen.
- Die Sonne bekommt eine Winkelgröße.
- Kaskaden werden überblendet. Die letzte Modell-Kaskade blendet aus, statt abzubrechen.
- Scheinwerferschatten blenden ein und aus wie die Lampen.

**Stufe 3: Zusammenspiel (S, K, etwa B1, B2, B4, B6, B7, B9, B10)**
- **Scheinwerfer:**
  - die richtige Textur auch bei `tcGen vector` (Texturmatrix wie im Hauptpass);
  - Kegel ohne Schatten gegen die Map prüfen (grob: Lichtreichweite durch die
    Lampen-Map-Karte oder ein Tiefenvergleich);
  - die Map-Karte zwischenspeichern wie bei den Lampen;
  - alle Kegel eines Autos in einem Pass.
- **Schattenfleck:** wird schwächer, sobald irgendein echter Schatten das Auto trifft,
  nicht nur die Sonne.
- **Stärke:**
  - Sonnenschatten dunkeln nur den Sonnenanteil ab (`r_sunlightMode 2` prüfen oder
    den Anteil aus der Deluxe-Map schätzen);
  - Lampenschatten dunkeln mit der Farbe der Lampe ab.
- **Helle Streifen:** statt `* 2.0` ein weicher Übergang.
- **Lampenschatten auf Autos:** erst nach der Messung entscheiden, ob sich das lohnt.

**Stufe 4: Maps und Bedienung (P, etwa B11, B12)**
- **Generatoren:** Alle Map-Generatoren setzen `-keeplights` und die Lampenschlüssel
  nach denselben Regeln wie Project 25:
  - tiefe Fluter und Akzentlichter ohne Schatten;
  - Größe nach Leuchte;
  - hohe Strahler mit Kegel.
- **Handgebaute Maps:** bekommen die Schlüssel über ein Werkzeug nach
  `inject_lights.py`.
- **Cvars:**
  - einheitliche Namen (alte bleiben als Alias);
  - eine Stufe `r_shadowQuality`, die die Einzelwerte setzt;
  - `cg_shadows` und `r_shadows` trennen;
  - Altlasten abschalten oder entfernen.

Nach den Messungen (7.1) kommen zwei Punkte dazu:
- **Autoreflexion günstiger machen** (vor Stufe 2, weil sie am meisten kostet):
  kleinere Würfelkarte, seltener aktualisieren, ferne Autos ohne eigene Reflexion.
- **25 Years** ist eine eigene Aufgabe (Map-Optimierung), nicht Teil dieser Revision.
- **Kosten pro Auto senken:** Autos in den Schattenkarten und der Reflexion mit
  niedrigerem LOD zeichnen. Das spart mit jedem Auto mehr als die Scheinwerfer.
- **Scheinwerfer:** Mit 8 Autos kosten sie 1,5 bis 2,7 ms, das ist kein vorrangiges
  Leistungsproblem. Die Fehler aus B1 betreffen das Aussehen und bleiben in Stufe 3.

## 9. Stufe 2: gemeinsamer Filter (umgesetzt)

Betrifft B3, B5, B8 und B13.

**Ein Filter für alle Lichter.** `glsl/shadowfilter_fp.glsl` steht vor `shadowmask`,
`lampshadow` und `spotlight` (`GLSL_InitGPUShader` setzt ihn hinter den Kopf). Er
macht weiche Schatten nach der Größe des Lichts (PCSS):
- Erst sucht er die Verdecker zwischen Licht und Punkt und nimmt ihre mittlere Tiefe.
- Dann filtert er so breit wie der Halbschatten an dieser Stelle.
- Unter dem Auto, wo es den Boden berührt, bleibt die Kante scharf, mit dem Abstand
  wird sie weicher.
- Die Abtastungen liegen auf einer Vogel-Scheibe, pro Pixel mit demselben Rauschen
  gedreht (interleaved gradient noise). Die kaputte Zufallsfunktion (B13) ist weg.
- Anzahl nach `r_shadowFilter`: 0 = 6 + 10, 1 = 12 + 24, 2 = 16 + 32 Abtastungen
  (Suche + Filter). Die Lampen hatten fest 12 + 24.
- Die Karten lesen dafür die Tiefe direkt (kein Hardware-Vergleich): die
  Modell-Kaskaden der Sonne (bei `r_sunShadowCasters 1`) und die
  Scheinwerferkarten. Die Map-Karten (Sonnen-Kaskade 4, Lampen-Map) vergleichen
  weiter in Hardware.
- Die Korrektur gegen Selbstschatten bleibt je Licht, wie sie war: Sonne, Lampen und
  Scheinwerfer haben verschiedene Karten und Abstände.

**Sonne (B5):**
- Neue Cvar `r_sunSize`: wie groß die Sonne aussieht, in Grad (Vorgabe 1, 0 = so
  scharf wie die Karte; braucht `vid_restart`).
- Die Modell-Kaskaden werden über ihr äußeres Zehntel in die nächste überblendet. Die
  letzte blendet dort aus. Es gibt keine harte Linie mehr, wo eine Kaskade endet oder
  Autoschatten aufhören.

**Scheinwerfer (B3):**
- Gleicher Filter mit einer Scheinwerferbreite von 8 Einheiten statt 4 fester
  Abtastungen.
- Die Schatten blenden über 300 ms ein und aus wie bei den Lampen.
- Ein Scheinwerfer mit Schatten behält ihn, bis ein anderer deutlich näher ist
  (15 %). So springt der Schatten nicht zwischen zwei gleich weit entfernten
  Scheinwerfern hin und her.
- Dafür gibt es eine dritte Scheinwerferkarte für den Schatten, der gerade ausblendet.
  Einen Scheinwerfer erkennt der Renderer von Frame zu Frame an seiner Lage.

**Neues Werkzeug:** `r_showShadowMask 1` (Cheat) zeigt statt des Bildes die
Schattenmaske der Hauptansicht: Rot = Sonne, Grün = Lampen, Weiß = beleuchtet. Ein
Sonnenschatten erscheint dort türkis.

![Sonnenschatten Stufe 2](bilder/stufe2_sonnenschatten.jpg)

Oben Crossroads: der Schatten einer Itembox. Vorher und nachher im Bild, rechts die
Maske nachher: Die Kante wird mit dem Abstand zur Box weicher. Unten der lange
Abendschatten des Autos am Start von 25 Years in der Maske, mit `r_sunSize` 0, 1 und 3.

Lokal geprüft (llvmpipe, Pers Einstellungen):
- Alle Shader übersetzen.
- Die Lampenschatten in der Garage von Project 25 sehen aus wie vorher.
- Scheinwerfer in Night City ohne Fehler im Bild.

Nicht geprüft: das Ein- und Ausblenden der Scheinwerferschatten mit mehreren Autos.
Das braucht einen Test im Spiel.

## 10. Stufe 3, Teil 1: Scheinwerfertextur, Fleck, Map-Test (umgesetzt)

Betrifft B1, B4 und B7.

**Scheinwerfer auf welt-gekachelten Flächen (B1):**
- Die Scheinwerferpasse nehmen jetzt auch Stufen mit `tcGen vector` (etwa 470
  Shader, z. B. Hallenböden).
- Die Texturkoordinaten rechnen sie wie der Hauptpass aus der Lage.
- Vorher beleuchtete der Kegel diese Flächen, als wären sie weiß. Am deutlichsten
  war das bei dunklen Böden und beim roten Schein der Rücklichter.

**Kein doppelter Schatten unter dem Auto (B4):**
- `R_SoftenBlobShadows` sucht einmal pro Szene die Flecken unter den Autos (Shader
  `markShadow`).
- Erreicht eine Lampe mit Schatten oder ein Scheinwerfer mit Schattenkarte das Auto,
  wird der Fleck bis zur Hälfte heller, je nachdem wie stark das Licht dort ist.
  Für die Sonne halbiert cgame ihn schon.

**Map-Test weich (B7):**
- Ein Autoschatten zählt nur, wo die Map selbst im Licht liegt. Das prüfen Sonne und
  Lampen jetzt mit einem gemeinsamen Baustein (`SF_MapLit`).
- Er nimmt mehr Abtastungen auf der Vogel-Scheibe und eine weiche Rampe
  (`smoothstep`) statt `* 2.0` und Abschneiden.
- Die groben Map-Karten machen damit keine harten hellen Streifen mehr neben Säulen
  und Wänden.

![Scheinwerfer und Fleck](bilder/stufe3_scheinwerfer_fleck.jpg)

Project 25, Garage (llvmpipe, Pers Einstellungen). Oben die Scheinwerfer an: Der rote
Schein der Rücklichter und der Kegel auf dem Boden tragen jetzt die Bodentextur.
Unten der Fleck unter dem Auto: Vorher lag ein hartes graues Rechteck unter dem
Lampenschatten, jetzt ist er unter dem Lampenschatten kaum noch zu sehen.

Offen aus Stufe 3:
- **B2:** Kegel ohne Schattenkarte leuchten durch Wände.
- **B6:** Sonnen- und Lampenschatten dunkeln die ganze Lightmap ab.
- **B9:** Die Map wird jeden Frame neu in die Scheinwerferkarten gezeichnet.
- **B10:** Autos empfangen keine Lampenschatten.
