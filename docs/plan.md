# Umsetzungsplan: Waben-Fächer Studio (Web-App + lokaler 3MF-Server)

> Projekt: `projects/litophaneFan/`
> Ziel: Barrierefreie, einfach bedienbare Web-Anwendung („Honeycomb Atelier“) zum Positionieren, Skalieren, Drehen und Waben-Rastern beliebiger Bilder im exakten 9-Klingen-Fächer-Ausschnitt mit direktem `.3mf`-Export für Bambu Lab A1 (0,4 mm Düse, Anycubic PLA Schwarz).

---

## 1. Architektur

```text
projects/litophaneFan/
├── halftone_studio.py          # Lokaler Python-HTTP-Server (127.0.0.1:8766)
│                               # - Liefert studio/ statisch aus
│                               # - GET  /api/samples       -> Liste der Beispielbilder + Start-Transforms
│                               # - POST /api/export-3mf    -> Empfängt gerendertes Motiv + Halftone-Parameter,
│                               #                              erzeugt wasserdichte 2-Platten-3MF (ZIP-Download)
├── studio/
│   ├── index.html              # Semantisches, WCAG-2.2-AA-konformes HTML5 (Skip-Link, Landmarks, ARIA)
│   ├── styles.css              # Design-Tokens (Dunkel-Atelier + Warmes Papier), Honeycomb-Muster, Responsive
│   └── app.js                  # Interaktive Fächer-Bühne (Canvas), Echtzeit-Waben-Halftone-Engine,
│                               # Touch/Maus/Tastatur-Steuerung, Adaptive Input Hints, 3MF-Export-Client
└── docs/
    ├── research.md             # Research, Zielgruppe, Stil-Brief, WCAG-Kontrastmatrix
    ├── plan.md                 # Dieser Umsetzungsplan
    └── release-stories.md      # Release-Stories (Fotos, Studio-UI, GitHub, YouTube, Instagram) + Playbook-Gates
```

### Warum Echtzeit-Waben-Vorschau direkt im Browser (Canvas)?
- **Null Latenz beim Schieben, Zoomen & Drehen:** Nutzer:innen ziehen ihr Foto im Fächer-Ausschnitt mit 60 fps hin und her.
- **Sofortige Waben-Vorschau (< 60 ms):** Derselbe flächentreue Algorithmus ($d = \sqrt{d_{\min}^2 + (d_{\max}^2 - d_{\min}^2) \cdot u^\gamma}$ + Kontur-Schutz + 15°-Hex-Gitter) läuft direkt im Browser auf der exakten 9-Klingen-Geometrie (`outer_radius=205 mm`, `handle_radius=58 mm`, `step_angle=15°`, `blade_span=16°`, `frame=1.68 mm`).
- **Exakter 3MF-Export im Python-Backend:** Beim Klick auf „3MF-Bauplatten erzeugen“ schickt der Browser das exakt positionierte/skalierte Graustufen-Motiv (2200×1260, exakt im Drehpunkt-Koordinatensystem) + die gewählten Halftone-Parameter an `halftone_studio.py`. Dort erzeugt die geprüfte Shapely-Manifold-Pipeline aus `v2_stencil_fan.py` beide fertigen A1-Bauplatten (`.3mf`) inkl. 15°-Mitnehmer-Führung & XY-Wellen-Rastung zum direkten Download.

---

## 2. Bedienkonzept (3 Schritte, maximale Ergonomie)

1. **Header (schlank, 60 px):**
   - Marken-Wabe + Titel „Waben-Fächer Studio“ + Drucker-Badge (`Bambu Lab A1 · 0,4 mm · PLA Schwarz`)
   - Theme-Umschalter (`Dunkel-Atelier` / `Warmes Papier`, `aria-pressed`)
2. **Zentrale Fächer-Bühne (links/Mitte, dominant):**
   - Subtiles architektonisches Waben-Gitter im Hintergrund
   - Exakte **9-Klingen-Fächer-Silhouette** als interaktive Maske (Griffbereich r = 58 mm und Klingen-Trennstege klar sichtbar, damit Gesichter optimal platziert werden)
   - **Ansichts-Umschalter** direkt über der Bühne (Segmented Control, 44 px hoch):
     - `Original` (mit halbtransparentem Fächer-Rahmen zum einfachen Ausrichten)
     - `Waben-Vorschau` (echte sechseckige Löcher im schwarzen PLA vor hellem Durchlicht)
     - `1,5 m Abstand` (realistische Betrachtungsabstand-Simulation)
   - **Kompakte Bühnen-Werkzeugleiste** darunter: Zoom `−` / Slider / `+`, Drehen `↺` / `↻`, `Einpassen`, `Zentrieren` – plus dynamischer Eingabehinweis (passt sich automatisch an Maus / Touch / Tastatur an).
3. **Geführtes 3-Schritte-Seitenpanel (rechts, auf Mobilgeräten sauber darunter):**
   - **`01` Motiv wählen:** Großflächige Drag-&-Drop-Zone + Button „Eigenes Bild öffnen“ (JPG, PNG, WebP) + **3 anklickbare Bildbeispiele** mit Vorschaubild & Kurzbeschreibung (*Paar & Skyline*, *Große Welle*, *Albert Einstein*).
   - **`02` 3D-Druck-Stil:** 3 klare Presets als große Auswahlkarten:
     - *Fein / Porträt* (`Pitch 1,75 mm`, `0,65–1,28 mm`, `Gamma 1,45`, Kontur-Schutz hoch)
     - *Ausgewogen* (`Pitch 1,90 mm`, `0,70–1,40 mm`, `Gamma 1,35`)
     - *Extra Robust* (`Pitch 2,20 mm`, `0,80–1,55 mm`, 2 volle Wandlinien)
     - Darunter einfache Regler für **Helligkeit** & **Kontrast** + ausklappbarer `<details>`-Bereich „Feintuning (Experten)“ für Pitch, Gamma, Schwarz-Schwelle, Kontur-Schutz.
   - **`03` Druckfertig exportieren:**
     - Live-Druckbarkeits-Check (Anzahl Waben, Mindeststeg in mm, Status „Bereit für Bambu Lab A1 + Arachne“)
     - Primärer Honig-Gold-CTA: **„Bauplatten (.3mf) erzeugen“** → Fortschritts-Status (`aria-live="polite"`) → direkte Download-Buttons für **Platte 1 (Klingen 1–5)**, **Platte 2 (Klingen 6–9 + Stift/Kappen)** und **2D-Vorschau (PNG)** + kompakte Slicer-Checkliste.

---

## 3. Verifikation & Qualitäts-Gates
1. **Funktionsprüfung:** Server starten (`python3 halftone_studio.py`), im Browser öffnen, alle 3 Beispielbilder testen, Pan/Zoom/Rotate testen, Ansichtsmodi (`Original` / `Waben` / `1,5 m Abstand`) prüfen.
2. **Export-Test:** 3MF-Export über `/api/export-3mf` auslösen und verifizieren, dass beide `.3mf`-Dateien gültig, manifold und innerhalb `5..251 mm` liegen.
3. **Accessibility-Prüfung:**
   - Tastaturnavigation (`Tab`, Pfeiltasten auf Bühne, `+`/`-`, `Enter`/`Space`, `Esc`)
   - Kontraste in beiden Themes (Dunkel-Atelier & Warmes Papier)
   - Touch-Target-Größen ≥ 44×44 px, keine externen Requests (kein Google Fonts / CDN).
