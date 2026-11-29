---
name: auto-druckmodell
description: Vom Autofoto zum druckbaren 1:10-Modell fuer Bambu Lab - Meshy-Mesh, Studio-Renderings (Eevee), Vereinfachen, Aufteilen in Teile mit Duebeln/Raedern, Pruefung, Slicing, Explosionszeichnung und Dokumentation. Nutzen, wenn der Nutzer Bilder eines neuen Autos hat und denselben Ablauf wie beim Defender D130 will.
---
# Auto → druckbares Modell (Rezept)

Lies zuerst `environment_studio/PROZESS.md` (Ablauf, Checkliste, Lehren) und `environment_studio/auto_config.example.json` (autospezifische Werte). Richte bei Bedarf die Umgebung mit `environment_studio/setup_umgebung.sh` ein.

## Vorgehen
1. **Klaeren** (Abschnitt 0 der PROZESS.md): Maßstab, Drucker/Bett, Filamente/AMS, zu behaltende Details, Infill, Teilezahl, Raeder drehbar. Fotos und Referenzbilder entgegennehmen.
2. Config `auto_<name>.json` anlegen; **Werte aus Schnitten bestimmen, nicht raten** (Radmitten per Kreisfit, Kabine/Boden aus Laengs- und Querschnitten, Dübelpunkte per Suche).
3. Schritte aus PROZESS.md in der Reihenfolge abarbeiten, nach jedem Schritt ein Bild (Schnitt/Render) zeigen und Freigabe holen.
4. Skripte sind noch Defender-spezifisch (feste Zahlen): beim ersten neuen Auto die Zahlen in die Config ziehen und die Skripte darauf umstellen (`stl_a2_vereinfachen.py`, `stl_b6_teile.py`, `explosion.py`, `shots.py`, `pruefung_final.py`).

## Regeln (aus echten Fehlern)
- Nach jeder Boolean-Operation pruefen, dass Bohrungen wirklich leer sind (`pruefung_final.py` §4); Bohrungen muessen ausserhalb der Schnittflaeche beginnen.
- Behauptungen/Masse (Spiel, Durchmesser) gegen den Code gegenpruefen, bevor sie dem Nutzer genannt werden.
- Slicer-Werte (PrusaSlicer-Proxy) immer als Richtwerte ±30 % kennzeichnen; Bambu-Studio-Vorschau vom Nutzer pruefen lassen.
- Teile ≤ 250 mm; Standflaeche = ebene Trennflaeche; Hohlraeume nur mit 45°-Dach.
- Nutzer bevorzugt aktuelle Quellen und Kennzeichnung veralteter Angaben (Preise, Software-Funktionen immer neu recherchieren).
- Ergebnis immer als ZIP + Stückliste + Bilder ausliefern und committen/pushen (ohne grosse STL im Git).
