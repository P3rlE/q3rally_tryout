# Rückspiegel, Minimap und Spiegelungen: Kosten auf der Grafikkarte

Stand: Januar 2027. Gilt für den OpenGL2-Renderer (`renderergl2`).

## 1. Befund: Pers Messung mit `gputimer`

Lauf `shadowbench_gpu` (make_shadowbench.py `--gpu`) auf Pers Rechner (GeForce RTX 5050
Laptop, 1280 × 800, seine Einstellungen, ein Auto). Der Befehl `gputimer` misst mit
Zeitstempeln auf der Grafikkarte, was jeder Teil eines Frames kostet. Werte in ms pro
Frame:

| Stelle | Autoreflexion | Wasser | Tiefen-Vorpass | Hauptansicht | Rückspiegel | Minimap | Post | gesamt |
|---|---|---|---|---|---|---|---|---|
| Night City | 1,36 | – | 0,43 | 2,31 | 0,60 | 0,78 | 1,12 | 6,72 |
| 25 Years, Stadt | 5,06 | 5,30 | 3,26 | 4,22 | 4,83 | 3,77 | 0,98 | 27,73 |
| 25 Years, Start | 2,15 | 2,90 | 0,96 | 2,11 | 7,86 | 1,71 | 0,98 | 18,95 |
| Floodlight | 1,78 | – | 3,32 | 5,55 | 0,73 | 0,87 | 1,04 | 13,49 |
| Riviera | 1,64 | 1,89 | 1,43 | 3,64 | 0,91 | 0,77 | 1,04 | 11,60 |

- Die Summe auf der Grafikkarte ist fast die ganze Frame-Zeit: Die Grafikkarte bremst.
- Halbe Auflösung spart auf den schweren Maps fast nichts, `r_drawworld 0` fast alles.
  Es bremst also die Geometrie der Map, nicht die Zahl der Pixel.
- In 25 Years kosten die Nebenansichten (Rückspiegel, Minimap, Wasser- und
  Autoreflexion) etwa 19 der 27,7 ms. Hauptansicht und Vorpass zusammen nur 7,5 ms.
- Am Start von 25 Years ist der Rückspiegel mit 7,9 ms der teuerste Teil: Er zeigt die
  ganze Stadt hinter dem Auto.

## 2. Ursache

Rückspiegel und Minimap sind eigene Szenen (`trap_R_RenderScene` im cgame, HUD). Der
Renderer zeichnete sie wie die Hauptansicht, nur in einem kleinen Fenster:

- mit **Tiefen-Vorpass**, also die ganze sichtbare Geometrie zweimal;
- mit **eigenen Sonnenschattenkarten** (Kaskaden);
- mit **eigener Wasserspiegelung**, wenn Wasser im Bild war. Sie überschrieb dabei die
  Spiegelung der Hauptansicht;
- mit dem **LOD**, das ein Modell in einer bildschirmgroßen Ansicht hätte;
- mit **jeder kleinen Fläche**, auch wenn sie im Spiegel kein Pixel groß ist.

Die Autoreflexion (Würfel) hatte ebenfalls einen Tiefen-Vorpass, obwohl dort nichts die
Tiefe liest.

## 3. Änderung

Eine Szene, die schmaler als die halbe Bildschirmbreite ist (Rückspiegel, Minimap),
bekommt das Flag `VPF_SMALLVIEW`. Für sie gilt jetzt:

- kein Tiefen-Vorpass, keine Sonnenschattenkarten, keine Wasserspiegelung. Das Wasser
  zeigt dort seine Farbe. Die kleinen Ansichten hatten schon vorher keinen Sonnenschatten
  auf Autos und keine Nässe-Spiegelung (beides kam aus den Bildern der Hauptansicht);
- Modelle nehmen das LOD ihrer Größe auf dem Bildschirm (`R_ComputeLOD`);
- Flächen und Modelle, die kleiner als `r_smallViewMinSize` Pixel sind (Vorgabe 4),
  fallen weg. Straßenmarkierungen bleiben;
- `r_smallViewDistance` (Vorgabe 0 = alles) kann die Sichtweite begrenzen.

Außerdem:

- Die Wasserspiegelung lässt Flächen und Modelle unter `r_waterReflectMinSize` Pixeln
  weg (Vorgabe 2). Das Wasser verzerrt die Spiegelung ohnehin.
- Die Autoreflexion hat keinen Tiefen-Vorpass mehr.
- `gputimer stop` gibt eine zweite Zeile aus: die Dreiecke jedes Teils in Tausend
  (`GPU k triangles per frame`). `parse_shadowbench.py` zeigt sie mit an.
- `make_shadowbench.py --gpu` hat zwei neue Tests: `noviews` (ohne Rückspiegel und
  Minimap) und `allsizes` (`r_smallViewMinSize 0`, `r_waterReflectMinSize 0`).

## 4. Lokale Zählung

Software-Renderer (llvmpipe), 1280 × 800, Pers Einstellungen, gleiche Stellen wie oben.
Die Zeiten von llvmpipe sagen nichts über eine echte Grafikkarte. Die Zahl der Dreiecke
pro Frame aber schon (in Tausend, alle Durchgänge).

| Stelle | Rückspiegel | Minimap | Wasser | Autoreflexion | gesamt |
|---|---|---|---|---|---|
| 25 Years, Stadt | 184 → 80 | 153 → 40 | 137 → 69 | 127 → 64 | 1641 → 1288 (−22 %) |
| 25 Years, Start | 421 → 111 | 90 → 11 | 95 → 30 | 47 → 23 | 1171 → 695 (−41 %) |
| Riviera | 26 → 13 | 91 → 12 | 92 → 53 | 59 → 30 | 1006 → 844 (−16 %) |
| Night City | 6 → 3 | 77 → 5 | – | 5 → 3 | 277 → 199 (−28 %) |
| Floodlight | 20 → 10 | 76 → 5 | – | 50 → 25 | 915 → 834 (−9 %) |

Vorher: Stand von master vor dieser Änderung (mit der Dreieckszählung nachgerüstet).
Nachher: die neuen Vorgaben. Hauptansicht und Vorpass der Hauptansicht bleiben gleich.

- Der Rückspiegel zeichnet am Start von 25 Years ein Viertel der Dreiecke, die Minimap
  auf allen Maps ein Fünftel bis ein Fünfzehntel.
- Die Wasserspiegelung halbiert sich: Vorher rechnete der Rückspiegel seine eigene
  Spiegelung dazu.
- Die Autoreflexion halbiert sich durch den fehlenden Vorpass.
- Ohne die Mindestgröße (Test `allsizes`) bleibt am Start von 25 Years der Rückspiegel
  bei 213 000 Dreiecken statt 111 000; der Rest der Ersparnis kommt vom fehlenden
  Vorpass, den Schattenkarten und der Wasserspiegelung.
- Spiegel und Minimap sehen vorher und nachher gleich aus (Bildvergleich an beiden
  Stellen in 25 Years).
- Wie viel Zeit das auf Pers Grafikkarte spart, zeigt erst ein neuer Lauf von
  `shadowbench_gpu`. Die Schattenpässe zeigen, dass Dreiecke allein nicht die Kosten
  bestimmen: In der Stadt sind es 371 000 Dreiecke für 0,17 ms.

## 5. Vorgaben und Bild

- `r_smallViewMinSize`: Am Start von 25 Years sieht der Spiegel mit 0, 2, 4 und 8
  gleich aus (Bäume und Stadt bleiben). Die Vorgabe 4 ist vorsichtig gewählt.
- `r_smallViewDistance 3000` spart im Spiegel am Start fast alles (10 000 statt
  170 000 Dreiecke), aber dann fehlt die ganze Stadt im Spiegel. Deshalb bleibt die
  Vorgabe 0.
- Wer wissen will, was Spiegel und Minimap noch kosten, vergleicht den Test `noviews`
  mit `all`.

## 6. Ergebnis auf Pers Rechner (nach #1758)

Gleicher Lauf `shadowbench_gpu` wie in Abschnitt 1 (RTX 5050 Laptop, 1280 × 800, Pers
Einstellungen), jetzt mit den neuen Vorgaben.

Frame-Zeit (Test `all`):

| Stelle | vorher | nachher |
|---|---|---|
| Night City | 6,3 ms (158 FPS) | 5,5 ms (183 FPS) |
| 25 Years, Stadt | 29,2 ms (34 FPS) | 19,5 ms (51 FPS) |
| 25 Years, Start | 19,7 ms (51 FPS) | 9,4 ms (107 FPS) |
| Floodlight | 14,4 ms (70 FPS) | 12,7 ms (79 FPS) |
| Riviera | 12,2 ms (82 FPS) | 9,7 ms (103 FPS) |

Grafikkarte, ms pro Frame, vorher → nachher:

| Stelle | Autoreflexion | Wasser | Rückspiegel | Minimap | gesamt |
|---|---|---|---|---|---|
| Night City | 1,36 → 0,90 | – | 0,60 → 0,36 | 0,78 → 0,46 | 6,72 → 5,91 |
| 25 Years, Stadt | 5,06 → 2,76 | 5,30 → 2,30 | 4,83 → 2,28 | 3,77 → 2,20 | 27,73 → 18,45 |
| 25 Years, Start | 2,15 → 1,02 | 2,90 → 1,01 | 7,86 → 1,76 | 1,71 → 0,61 | 18,95 → 8,60 |
| Floodlight | 1,78 → 1,11 | – | 0,73 → 0,48 | 0,87 → 0,37 | 13,49 → 11,62 |
| Riviera | 1,64 → 1,16 | 1,89 → 0,98 | 0,91 → 0,59 | 0,77 → 0,44 | 11,60 → 9,88 |

- Vorpass und Hauptansicht kosten so viel wie vorher (Stadt 3,4 und 4,2 ms). Die
  Ersparnis kommt ganz aus den Nebenansichten.
- `allsizes` (ohne Mindestgrößen) kostet am Start von 25 Years 2,3 ms mehr, sonst liegt
  der Test im Rauschen. Die Mindestgröße lohnt sich also dort, wo der Spiegel weit
  schaut.
- `noviews` spart in der Stadt noch 6,0 ms, am Start 3,1 ms. Rückspiegel und Minimap
  sind dort also weiter die größten Posten neben der Hauptansicht.
- In der Stadt zeichnet der Rückspiegel 87 000 Dreiecke in 2,3 ms, die Minimap 40 000
  in 2,2 ms. Die Hauptansicht schafft 322 000 in 4,2 ms. Pro Dreieck sind die kleinen
  Ansichten also drei- bis sechsmal teurer. Sie sind nicht mehr durch Dreiecke
  begrenzt, sondern durch feste Kosten pro Ansicht und Draw-Call. Weniger Flächen
  helfen dort kaum noch; helfen würde, sie seltener zu zeichnen (z. B. die Minimap
  mit 20 Bildern pro Sekunde in eine Textur).

## 7. Rückspiegel und Minimap seltener zeichnen

Nach Abschnitt 6 sind Rückspiegel und Minimap durch feste Kosten pro Ansicht begrenzt,
nicht durch Dreiecke. Deshalb werden sie jetzt nicht mehr in jedem Frame gezeichnet:

- Der Rückspiegel höchstens `r_rearViewRate` Mal pro Sekunde (Vorgabe 40), die Minimap
  höchstens `r_minimapRate` Mal (Vorgabe 20). Die Minimap erkennt der Renderer daran,
  dass sie senkrecht nach unten schaut. 0 zeichnet wie bisher in jedem Frame.
- In den Frames dazwischen kopiert der Renderer das letzte Bild der Ansicht zurück an
  seine Stelle (`RB_SmallViewCache`). Die Bilder liegen in einer Textur von
  Bildschirmgröße, jedes an seiner Stelle; eine Ansicht erkennt der Renderer an ihrem
  Ausschnitt auf dem Bildschirm.
- Müssten beide Ansichten im selben Frame neu gezeichnet werden, wartet eine davon
  einen Frame, solange sie nicht zu alt ist. So verteilen sich die Kosten.
- Eine Ansicht, die im letzten Frame nicht zu sehen war (abgeschaltet, neue Map,
  Menü), wird sofort neu gezeichnet.
- Mit Multisampling (`r_ext_framebuffer_multisample`) löst das Kopieren in den Cache das
  Multisampling gleich mit auf.

Bei 100 FPS zeichnet der Rückspiegel damit in etwa 4 von 10 Frames, die Minimap in 2
von 10. Lokal (llvmpipe, 25 Years Start, Raten stark gesenkt) fällt der Rückspiegel von
111 000 auf 45 000 Dreiecke pro Frame, das Bild aus dem Cache sieht aus wie das
gezeichnete. Der Test `everyframe` in `make_shadowbench.py --gpu` zeigt, was das auf
der Grafikkarte spart.

## 8. Ergebnis auf Pers Rechner (nach #1760)

Gleicher Lauf wie in Abschnitt 6, jetzt mit `r_rearViewRate 40` und `r_minimapRate 20`.

Frame-Zeit (Test `all`):

| Stelle | vor #1758 | nach #1758 | nach #1760 |
|---|---|---|---|
| Night City | 6,3 ms (158 FPS) | 5,5 ms (183 FPS) | 4,8 ms (208 FPS) |
| 25 Years, Stadt | 29,2 ms (34 FPS) | 19,5 ms (51 FPS) | 16,2 ms (62 FPS) |
| 25 Years, Start | 19,7 ms (51 FPS) | 9,4 ms (107 FPS) | 7,1 ms (141 FPS) |
| Floodlight | 14,4 ms (70 FPS) | 12,7 ms (79 FPS) | 11,6 ms (86 FPS) |
| Riviera | 12,2 ms (82 FPS) | 9,7 ms (103 FPS) | 8,2 ms (122 FPS) |

- Der Test `everyframe` (beide Ansichten in jedem Frame) kostet in 25 Years 2,2 und
  2,1 ms mehr, in Riviera 1,0 ms, in Night City 0,9 ms, in Floodlight 0,4 ms.
- Grafikkarte in der Stadt: Rückspiegel 2,28 → 1,46 ms, Minimap 2,20 → 0,48 ms. Der
  Rückspiegel wird bei 62 FPS und der Rate 40 noch in etwa zwei von drei Frames
  gezeichnet, die Minimap in einem von drei.
- `noviews` spart in der Stadt nur noch 1,0 ms, am Start 0,8 ms. Rückspiegel und Minimap
  sind damit kein großer Posten mehr.
- Was in der Stadt bleibt (Grafikkarte, 15,5 ms): Hauptansicht 4,2, Vorpass 3,2,
  Autoreflexion 2,7, Wasserspiegelung 2,2, Rückspiegel 1,5, Post 1,0 ms.
