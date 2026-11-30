# Plan: Parametrischer Lithophanie-Faltfächer (`litophaneFan`)

## 1. Ziel
Ein wiederverwendbares Python-CLI-Werkzeug in `projects/litophaneFan/`, das aus beliebigen Bilddateien (PNG mit Transparenz oder JPEG):
1. eine **2D-Vorschau (`preview.png`)** mit Lamellen-Aufteilung, Beschnitt-Prüfung („Personen nicht abgeschnitten“) und Gegenlicht-Simulation erzeugt,
2. einen **Kalibrierungs-Coupon (`calibration_coupon.3mf`)** für Filament-Lichtdurchlässigkeit und Gelenkpassung erzeugt,
3. druckfertige **`.3mf`-Dateien** (einzelne Lamellen, Deckrippen, Drehstift/Kappe sowie automatisch auf 256 × 256 mm Bauplatten angeordnete Drucksets) ausgibt.

## 2. Nicht-Ziele
- Kein Mehrfarbdruck / AMS / HueForge (einfarbige Lithophanie).
- Keine gedruckte Papier-/Stoffbespannung.
- Keine Web-UI oder App (reines, schnelles CLI-Skript mit Konfigurationsdatei/Flags).
- Kein STL-Export (ausschließlich `.3mf`).

---

## 3. Eine Quelle der Wahrheit (Parameter)
Alle Maße, Toleranzen und Tuningknöpfe liegen zentral in `src/params.py` (überschreibbar per JSON/CLI-Flags).

| Parameter | Standardwert | Einheit | Status / Begründung |
| :--- | :---: | :---: | :--- |
| `outer_radius_mm` | `210.0` | mm | Passt diagonal mehrfach auf 256 × 256 mm Bett (`belegt`) |
| `inner_art_radius_mm` | `90.0` | mm | `120 mm` Bildhöhe, `90 mm` Griffstiel (`plausibel`) |
| `total_angle_deg` | `130.0` | ° | Klassischer Öffnungswinkel für Porträts (`plausibel`) |
| `num_blades` | `9` | Stk | Ungerade Anzahl → zentrale Lamelle in der Mitte (`plausibel`) |
| `blade_overlap_deg` | `1.5` | ° | Überlappung je Seite gegen Lichtspalte (`Hypothese`) |
| `min_thickness_mm` | `0.80` | mm | Hellster Punkt / Hintergrund (10 × 0,08 mm) (`Hypothese`, Coupon) |
| `max_thickness_mm` | `2.80` | mm | Dunkelster Punkt (35 × 0,08 mm) (`Hypothese`, Coupon) |
| `handle_thickness_mm` | `1.60` | mm | Griffstiel-Dicke (20 × 0,08 mm), biegesteif (`plausibel`) |
| `border_width_mm` | `1.68` | mm | 4 × 0,42 mm Extrusionsbreite um Motiv/Rand (`belegt`) |
| `pivot_pin_diameter_mm` | `6.0` | mm | Drehstift-Nenndurchmesser (`plausibel`) |
| `pivot_clearance_radial_mm` | `0.20` | mm | DfAM Gleitlager-Spiel → `Ø 6,4 mm` Bohrung (`belegt`, Coupon) |
| `pivot_boss_radius_mm` | `10.0` | mm | Wandstärke um Bohrung `6,8 mm` (> 16 × 0,42 mm) (`belegt`) |
| `guard_thickness_mm` | `2.40` | mm | Äußere Deckrippen (30 × 0,08 mm) (`plausibel`) |
| `layer_height_mm` | `0.08` | mm | 25 Graustufen bei flachem Druck (`plausibel`) |
| `safe_margin_mm` | `3.0` | mm | Sicherheitsabstand Motiv zu Fächerkanten (`plausibel`) |
| `bed_size_mm` | `256.0` | mm | Bambu Lab A1 Bauraum, Nutzrand `246 mm` (`belegt`) |

---

## 4. Architektur & Dateien
```text
projects/litophaneFan/
├── docs/
│   ├── research.md
│   ├── plan.md
│   ├── review-<tool>.md        # Plan-Review (Stufe 3)
│   └── test-log.md             # Physische Messwerte (Stufe 7)
├── src/
│   ├── params.py               # Zentrale Parameter & Validierung
│   ├── image_prep.py           # Bild laden, Alpha/Subjekt-BBox, Contain-Fit, Gamma/Kontrast
│   ├── preview.py              # 2D-Gegenlicht-Vorschau + Beschnitt- & Naht-Check
│   ├── fan_geometry.py         # Parametrische 3D-Netze: Lamellen, Deckrippen, Stift/Kappe, Coupon
│   ├── export_3mf.py           # 3MF-Writer + automatisches Bauplatten-Nesting (256×256)
│   └── generate_fan.py         # CLI-Einstiegspunkt (--image, --preview-only, --coupon, Tuning-Flags)
├── tests/
│   └── test_geometry.py        # Automatische Checks (Manifold, Volumen, BBox, Beschnitt, Bed-Fit)
└── output/                     # Generierte Vorschauen & .3mf-Dateien (gitignored)
```

---

## 5. Messbare Akzeptanzkriterien

### Digital (Stufe 5 – automatische Tests)
1. **Wasserdichte Netze (Manifold):** 0 offene Kanten, 0 nicht-manifolde Kanten, konsistente Normalen (positives Volumen) für alle erzeugten Körper (Lamellen, Deckrippen, Stift, Kappe, Coupon).
2. **Geometrie-Parität:** Berechnetes Netzvolumen und Bounding Box weichen um `< 1 %` von der analytischen Sollrechnung ab.
3. **Bauraum-Check:** Jede erzeugte `.3mf`-Bauplatte liegt vollständig innerhalb `246 × 246 mm` ohne Überlappung der Teile.
4. **Motiv-Schutz:** Im Standardmodus (`contain`) werden `0 %` der opaken Subjekt-Pixel (Alpha > 10) durch den Fächerbogen abgeschnitten; bei erzwungenem Zuschnitt wird eine sichtbare Warnung ausgegeben.
5. **Wiederverwendbarkeit:** Ein einzelner CLI-Aufruf `python3 src/generate_fan.py --image <pfad>` erzeugt reproduzierbar `preview.png` und die `.3mf`-Bauplatten für beliebige PNG/JPEG-Dateien.

### Physisch (Stufe 7 – Physisches Tor, erst nach Druck & Handmaß bewertbar)
1. **Coupon-Kontrast:** Auf dem gedruckten Stufenkeil sind im Gegenlicht mindestens 12 klar unterscheidbare Helligkeitsstufen sichtbar; `min_thickness_mm` und `max_thickness_mm` sind für das konkrete PLA kalibriert.
2. **Gelenkpassung:** Der gedruckte Drehstift lässt sich ohne Werkzeug in die gewählte Coupon-Bohrung einsetzen und dreht spielfrei, aber mit leichtem Reibschluss (Fächer bleibt offen stehen).
3. **Faltfunktion & Stabilität:** Alle Lamellen klappen am Drehstift sauber auf und zu, ohne dass ein Griffstiel bei normalem Gebrauch bricht.

---

## 6. Aufgaben & Modellzuordnung
| # | Aufgabe | Modell |
| :---: | :--- | :--- |
| 1 | Plan-Review (Logik, Mathe, Geometrie-Risiken) | Antigravity · Hydrogen (oder Claude Opus) |
| 2 | Umsetzung `params.py`, `image_prep.py`, `preview.py` | Claude Sonnet |
| 3 | Umsetzung `fan_geometry.py`, `export_3mf.py`, `generate_fan.py` | Claude Sonnet / Antigravity Hydrogen |
| 4 | Automatisierte Tests `tests/test_geometry.py` & erster Durchlauf mit Nutzerbild | Claude Sonnet |
| 5 | Visuelle Prüfung von `preview.png` & Slicer-Screenshot | Antigravity · 3.8 Flash |
| 6 | Druck Kalibrierungs-Coupon & Messprotokoll (`docs/test-log.md`) | Mensch |

---

## 7. Risiken & Gegenmaßnahmen
| Risiko | Auswirkung | Gegenmaßnahme |
| :--- | :--- | :--- |
| Lamellen-Naht verläuft durch ein Auge/Gesicht | Störende Kante im Porträt | Nahtlinien in `preview.png` sichtbar machen + `--offset-x` / `--blades` Parameter |
| Zu dunkles/deckendes PLA | Bild im Gegenlicht zu dunkel | Pflicht-Coupon vor Voll-Druck; `min_thickness_mm` / `max_thickness_mm` kalibrieren |
| Verzug (Warping) bei dünnen, langen Lamellen | Lamellen liegen nicht plan aufeinander | Brim im Slicer empfehlen, `min_thickness >= 0.80 mm`, flache PEI-Platte |
| Zu lockerer oder klemmender Drehstift | Fächer fällt zu oder klemmt | 4 Bohrungsgrößen auf dem Coupon (`6,2` bis `6,5 mm`) vorab testen |
| Überlappende Bereiche im Gegenlicht doppelt dick | Dunkle Streifen an den Lamellenkanten | Überlappung bewusst schmal halten (`1,5°`) oder im Überlappbereich halbe Dicke absetzen (im Review prüfen!) |

---

## 8. Definition of Done
- Plan-Review abgeschlossen (`docs/review-*.md`).
- Alle automatischen Checks in `tests/test_geometry.py` grün.
- `preview.png` für das erste Testmotiv visuell geprüft und vom Nutzer freigegeben (keine abgeschnittenen Personen).
- Kalibrierungs-Coupon gedruckt, vermessen und Werte in `docs/test-log.md` dokumentiert.
- Erster kompletter Fächer als `.3mf` generiert und im Slicer geprüft.
