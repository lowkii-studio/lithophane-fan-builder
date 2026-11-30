# Research: Parametrischer Lithophanie-Faltfächer (`litophaneFan`)

## 1. Ziel & Kontext
Ein wiederverwendbarer Python-Generator, der aus beliebigen Nutzerbildern (z. B. freigestellte Porträts oder Fotos) einen einfarbigen, 3D-gedruckten **Lithophanie-Faltfächer** im Stil des MakerWorld-Modells *Anaxa Folding Fan* (Modell-ID `2527401`) erzeugt.

- **Zielgruppe / Einsatz:** Persönliche Prototypen und Einzelstücke für den Nutzer (verschiedene Motive testen). Keine geplante Veröffentlichung; falls später veröffentlicht wird, greift `playbook/legal-compliance-guide.md`.
- **Drucker & Prozess:** Bambu Lab A1, 0,4 mm Düse, 256 × 256 × 256 mm Bauraum, PEI-Texturplatte.
- **Material:** Einfarbiges PLA (Standard: Anycubic PLA; genaue helle Farbe wie Weiß/Elfenbein wird vor dem ersten Druck vom Nutzer bestätigt).
- **Exportformat:** `.3mf` (direkt druckfertige Bauplatten + Einzelteile; kein STL-Export).

---

## 2. Analyse des Referenzmodells (MakerWorld #2527401)
- **Prinzip:** Starre, überlappende Fächer-Lamellen mit Graustufen-Höhenrelief (Lithophanie) im oberen Bereich, 100 % Infill, einfarbiges helles PLA, kein AMS und kein Papier/Stoff nötig (`belegt` – Inspektion der Modellseite).
- **Aufbau:** 8–9 Fächerblätter + äußere Deckrippe + Drehstift mit Kappe, aufgeteilt auf 3 Bauplatten, flach liegend gedruckt (`belegt`).
- **Original-Druckprofil:** 0,2 mm Schichthöhe, 3 Wände, 100 % Infill, ~182 g PLA, ~5,9 h auf P1S (`belegt`).

---

## 3. Technische Grundlagen & DfAM-Erkenntnisse

### 3.1 Schichtorientierung (Schichtorientierung zuerst)
- **Lamellen & Deckrippen – flach auf dem Druckbett (`Z` = Dicke / Relief):**
  - *Vorteil:* Die dünnen Griffstiele werden beim Auf- und Zuklappen auf Biegung und Torsion belastet. Flach liegend verlaufen die Extrusionsbahnen längs zum Stiel (`X/Y`), was maximale Bruchfestigkeit garantiert (`belegt` – `playbook/dfam-standards.md`).
  - *Kompromiss Auflösung:* Bei flacher Lithophanie bestimmt die **Schichthöhe** die Anzahl der Graustufen. Bei `0,20 mm` und `2,0 mm` Reliefhub ergeben sich nur ~10 Stufen (sichtbare Treppen in Gesichtern). Bei **`0,08 mm`** (Standardprofil „0.08mm Extra Fine“ für 0,4 mm Düse) ergeben sich **25 Graustufen** bei `0,80–2,80 mm` Dicke (`plausibel`, am Test-Coupon zu prüfen).
- **Drehstift (Pivot Pin):**
  - Stehend gedruckte dünne Stifte (`Ø 6 mm`) brechen leicht entlang der Z-Schichten ab.
  - *Lösung:* Stift liegend drucken mit einer kleinen abgeflachten Unterseite (`0,6 mm` Abflachung) für sichere Betthaftung und maximale Scherfestigkeit entlang X/Y (`plausibel`). Optional Parametrisierung für eine M4-Buchschraube als Alternative.

### 3.2 Lichtdurchlässigkeit & Wanddicken (Tuningknöpfe)
- Typischer Bereich für weißes/helles PLA bei Hintergrundbeleuchtung:
  - `min_thickness_mm = 0.80` (hellste Stellen / Hintergrund; 10 Schichten à 0,08 mm, noch stabil genug gegen Verzug) – `Hypothese` (abhängig von der konkreten Filamentfarbe/TD).
  - `max_thickness_mm = 2.80` (dunkelste Stellen / Haare, Schatten; 35 Schichten à 0,08 mm) – `Hypothese`.
- **Kalibrierungs-Coupon (Physisches Tor):** Vor dem Druck eines ganzen Fächers wird ein kleiner Stufenkeil (`0,6` bis `3,2 mm` in `0,2 mm`-Schritten) + ein Gelenk-Passungstest (`Ø 6,2 / 6,3 / 6,4 / 6,5 mm` Bohrungen + Stift) gedruckt (~15 min, ~6 g PLA).

### 3.3 Passungen & Wandstärken-Raster (`playbook/dfam-standards.md`)
- **Extrusionsbreite:** `0,42 mm`. X/Y-Rahmenbreiten und Wandstärken um Bohrungen werden als ganzzahliges Vielfaches gewählt (z. B. `1,68 mm` = 4 Bahnen, `2,52 mm` = 6 Bahnen) (`belegt`).
- **Drehlager-Spiel (Gleitlager / Scharnier):** `0,18–0,22 mm` radial (`+0,35–0,45 mm` im Durchmesser). Bei `Ø 6,0 mm` Stift → `Ø 6,4 mm` Bohrung (`belegt` laut DfAM-Standard, per Coupon zu verifizieren).
- **Elefantenfuß-Kompensation:** Kanten am Drehpunkt erhalten eine `0,4–0,8 mm` 45°-Fase oder nutzen Slicer-Kompensation (`0,15 mm`), damit die Lamellen nicht am Boden zusammenkleben (`belegt`).

### 3.4 Motiv-Platzierung („Personen nicht abschneiden“)
- Ein Faltfächer hat eine **Kreisringsektor-Form** (gebogene Ober- und Unterkante). Naives Zuschneiden schneidet Köpfe oder Schultern ab.
- **Lösung für freigestellte PNGs (wie das vorliegende Testmotiv `Eingesetzt 30. 11. 2026, um 03.58.12.png`):**
  - Exakte Bestimmung der Motiv-Pixel über den Alpha-Kanal (`alpha > 10`).
  - Automatisches Einpassen (`contain`-Modus) so, dass **100 % der Motiv-Pixel** mit einstellbarem Sicherheitsrand innerhalb des gebogenen Fächer-Sektors liegen.
- **Lösung für normale Fotos (JPEG/ohne Alpha):**
  - Optionale Gesichtserkennung (OpenCV Haar/DNN) zur Prüfung, ob Gesichter am Rand oder direkt auf einer Lamellen-Kante liegen, plus explizite Warnung im Prüfbericht.
- **Verpflichtende 2D-Vorschau (`preview.png`):** Vor jedem 3D-Export wird eine Gegenlicht-Simulation mit eingezeichneten Lamellen-Grenzen und Beschnitt-Check erzeugt.

---

## 4. Lokale Software-Umgebung (geprüft)
Bereits installiert unter `python3`:
- `numpy 2.2.6`, `Pillow 12.3.0`, `scipy 1.15.3`, `cv2 5.0.0`, `lxml 6.1.1`.
- Keine externen 3D-Bibliotheken nötig: Wasserdichte Dreiecksnetze und `.3mf`-Archive (ZIP + XML nach 3MF Core Spec) lassen sich direkt mit Python-Standardbibliothek + `numpy` erzeugen und mathematisch verifizieren.

---

## 5. Offene Fragen an den Nutzer
1. **Exakte Filamentfarbe / Hersteller:** Welche genaue PLA-Farbe wird gedruckt (z. B. Anycubic PLA Weiß / Mattweiß / Creme)?
2. **Erstes Testmotiv:** Soll die freigestellte PNG-Datei (`Eingesetzt 30. 11. 2026, um 03.58.12.png`) als erstes Testmotiv verwendet werden?
3. **Wunschgröße des Fächers:** Ist ein kompakter Handfächer mit ca. `210 mm` Radius (aufgeklappt ca. `380 mm` breit, zusammengeklappt `210 × 65 × 24 mm`) passend?
