# Vom Autofoto zum druckbaren 1:10-Modell – Rezept (Stand: Defender D130, Nov. 2026)

Ziel: aus 3–4 Fotos eines Autos ein 3D-Modell erzeugen, als Studio-Bilder darstellen und in **druckbare Teile** für einen Bambu Lab (Bett 256 mm) zerlegen, inklusive Dübel, Prüfung, Stückliste und Dokumentation.
Alle Skripte liegen in `environment_studio/`. Was **autospezifisch** ist, steht in `auto_config.example.json`.

## 0. Vorab klären (mit dem Nutzer)
| Frage | Beim Defender |
|---|---|
| Maßstab / Zielgröße | 1:10, Breite 202 mm |
| Drucker, Bett, max. Bauhöhe | Bambu Lab P2S, 256³ (Studio-Standard 250 mm Höhe) |
| Filamente / AMS | PLA, schwarz + weiß, 2-farbige Räder (AMS) |
| Details, die bleiben müssen | Motorrad, Käfig, Reifenprofil |
| Infill / Qualität | 3 % Gyroid, 2 Wände, 0,24 mm |
| Teilezahl | ≤ 10 (+ Dübel) |
| Räder drehbar oder fest? | drehbar, ⌀ 8-mm-Zapfen, nicht gesichert |
Bilder brauchen: Front, Heck-3/4, Seite/Front-3/4, ggf. Referenzfotos der Studio-Optik (weiße Hohlkehle, Tele).

## 1. Meshy-Mesh erzeugen
- Multi-Image-to-3D (Meshy-API `api.meshy.ai`, Key kommt per Proxy; ~30 Credits mit Textur 2K). Add-on liegt im Branch `claude/lucid-ride-0x59b6` (`meshy_cars/`).
- Das GLB (≈ 165 MB) liegt **nicht** im Git: per `GET /openapi/v1/multi-image-to-3d/<task>` → `model_urls.glb` laden.
- Prüfen: Orientierung (Front −X?), Proportionen, Kopf-Test mit Grau/Textur-Bildern.

## 2. Studio-Szene und Bilder (`build_scene.py`, `post.py`)
1. Referenzbilder vermessen (Weißwert ≈ 240/255, leichter Blaustich, Vignette, Korn).
2. Eevee-Szene: Hohlkehle, Softboxen (Decke, 2 Streifen, Aufheller), 3 Kameras (3/4 vorn 85 mm, 3/4 hinten 75 mm, Front 100 mm). Key-Licht klein und hell für klare Schlagschatten.
3. Material: Kontrast erhöhen, leicht metallisch, Dirt, Windschutzscheibe per Positionsmaske glatt/metallisch.
4. `post.py`: Farbgrading (Blaustich), Glow, Vignette, Korn, Imperfektionen.
- Umgebung: Eevee läuft nur mit `libegl1`, Mesa und `xvfb-run` (Software-GL, ~2 min je Bild bei 5 Mio. Dreiecken).

## 3. Druckmodell
1. **Hülle** (`stl_a_hulle.py` / `stl_a2_vereinfachen.py`): GLB → 1:10 → Decimate → Voxel-Remesh 0,6 mm → Raster → Closing 0,9 / Opening 0,5 → Marching Cubes → Decimate (Blender) ≈ 1 Mio. Dreiecke, wasserdicht.
2. **Struktur erkennen** (Schnitte mit trimesh): Radmitten (Kreisfit, R ≈ 40, Mitte z = R), Kabinenform, Boden, Hohlräume.
3. **Vereinfachen**: Kabine als Prisma, Fenster zu, Hohlraum mit 45°-Dach (keine Innenstützen); Motorraum + Keil unter der Scheibe massiv füllen; Pritschenboden schließen/verdicken.
4. **Aufteilen** (`stl_b6_teile.py`, Manifold-Booleans): Trennebenen so, dass jedes Teil auf einer **ebenen Fläche** steht (wenig Stützen). Dübel in massiven Stellen oder auf eigenen Pfosten/Sockeln. Spiel **0,2 mm je Seite**, Spalt 0,3 mm zwischen Trennflächen.
5. **Räder**: ein einziges, sauberstes Rad (`wheel_pick.py` vergleicht die vier), zweifarbig (Felge r ≤ 24 mm weiß), Nabe ⌀ 16, Zapfen ⌀ 8, Achssockel ⌀ 20 mm, Bohrung ⌀ 8,4 × 20 mm, **Bohrung über die Außenfläche hinaus öffnen**.
6. **Prüfen** (`pruefung_final.py`) – siehe Checkliste unten.
7. **Slicen** (`slice_v2.py`, PrusaSlicer-CLI als Näherung, Profil Bambu-ähnlich): Ausrichtungen vergleichen (Standfläche = Trennfläche war am besten), Gewicht/Zeit je Teil, Stützen/Warnungen. Bambu Studio selbst nicht verfügbar (GitHub-Downloads geblockt) → der Nutzer prüft dort die Stützen-Vorschau.

## 4. Dokumentation (alles im selben Look)
`explosion.py` + `stueckliste3.py` (Explosionszeichnung, 3/4-Ansichten, Legende), `shots.py` + `shots_post.py` (4:3-Detailbilder: Radaufhängung, Dübel, Pins), `gcode_viz.py` + `doku_stuetzen.py` (Stützen/Brücken aus dem G-Code), Tabelle Gewicht/Zeit als JPG, ZIP mit druckfertig ausgerichteten STL + `LIESMICH.txt`.

## 5. Prüf-Checkliste (jede Zeile hat uns einmal einen echten Fehler gezeigt)
- [ ] Jede Druckdatei: wasserdicht, Winding ok, 1 Körper, keine degenerierten/doppelten Flächen (`pruefung_final.py` §1, `prusa-slicer --info` → manifold = yes).
- [ ] Zusammenbau: Kollisionsvolumen aller Teilepaare = 0 (§2).
- [ ] **Jede Bohrung im fertigen Teil wirklich leer** (§4) – im Defender fehlte eine Achsbohrung unbemerkt.
- [ ] Bohrung beginnt **außerhalb** der Schnittfläche (sonst bleibt eine ~1 mm Haut).
- [ ] Wand um Löcher ≥ 1 mm, Boden hinter dem Loch ≥ 1,7 mm (Pin-Löcher brauchten Sockel).
- [ ] Dünnstellen < 0,8 mm quantifizieren (`stl_c_pruefung.py`), nur Details dürfen betroffen sein.
- [ ] Teilegröße ≤ 250 mm in jeder Druckrichtung.
- [ ] Rad-Vorlage: kein Fremdmaterial (Radhaus) im Rad.
- [ ] Slicer-Warnungen lesen (Floating parts, Lost branch, Low bed adhesion).
- [ ] Rechnungen/Behauptungen gegenprüfen (Beispiel: Dübelspiel war 0,2, nicht 0,3 mm).

## 6. Lehren
- Die rohe Meshy-Hülle (5 Mio. Dreiecke, ~3600 cm² Oberfläche je Hälfte) wäre ~3 Tage Druckzeit: **vereinfachen ist Pflicht**. Meine erste Schätzung (27 h) war ~2× zu optimistisch.
- Dünnwandige Schalen: nur Hohlräume mit selbsttragendem 45°-Dach, sonst Stützen im Inneren.
- Bei 3 % Infill spart ein Hohlraum nichts (zusätzliche Wände kosten mehr).
- Mehr Detail ↔ mehr Zeit: Reifenprofil und Motorrad bewusst behalten, Rest glätten.
- Texturen liegen in sRGB: Graustufen-Schwellen in sRGB-Helligkeit setzen (Meshy-Textur: Median 0,30).
- Speicher: Voxel-Verfahren bei 5 Mio. Dreiecken nur schichtweise, nie `voxelized()` auf dem ganzen Mesh (OOM).
- Der Drucker **mischt keine** Grauwerte, Bambu Studio „Color Mixing“ wechselt optisch zwischen Filamenten (Verlauf in Z); Textur-Grau nur über bemalte Flächen/Farbstufen.

## 7. Dauer/Aufwand (Richtwerte aus dem Defender-Projekt)
Mesh 5 min · Studio-Bilder ~1 h Abstimmung · Hülle+Vereinfachung ~15 min Rechnen · Aufteilen+Prüfen ~1 h · Slicing 20–30 min · Dokumentation ~1 h.

## 8. Nächstes Auto: so starten wir
1. Nutzer liefert Fotos (+ Referenzbilder), Maßstab, Drucker, Filamente.
2. Claude lädt den Skill `auto-druckmodell`, kopiert `auto_config.example.json` zu `auto_<name>.json` und füllt ihn **gemeinsam mit dem Nutzer** aus (Radmitten, Trennebenen, Dübelpunkte werden aus Schnitten bestimmt, nicht geraten).
3. Schritte 1–7 nacheinander, nach jedem Schritt Bild/Schnitt zur Freigabe.
