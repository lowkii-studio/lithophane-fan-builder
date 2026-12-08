# lithophane-fan-builder & Waben-Fächer Studio

**Im Browser ausprobieren:** https://lowkii-studio.github.io/waben-faecher-studio/ (gebaut mit `sh web/build.sh`) · [Impressum](IMPRESSUM.md)

Dieses Repository enthält **zwei lokale Werkzeuge** für 3D-gedruckte Faltfächer (optimiert für Bambu Lab A1, 0,4 mm Düse):

1. **Neu: Waben-Fächer Studio (`halftone_studio.py` + `studio/`)** — eigenständige Web-App mit Ziel WCAG 2.2 AA (automatische Prüfungen in `a11y/`, Handprüfungen in [docs/a11y-check.md](docs/a11y-check.md)) für **9-Klingen-Waben-Halftone-Fächer** komplett aus eigener Geometrie (**kein externes 3D-Modell nötig!**):
   - Beliebige Fotos direkt im exakten 9-Klingen-Fächer-Ausschnitt ziehen, zoomen und drehen (Maus, Touch-Pinch & volle Tastatursteuerung).
   - **Flächentreue Waben-Graustufen** (`sqrt`-Skalierung) für **Dunkles Filament** (z. B. schwarzes PLA) und **Helles Filament** (z. B. Beige/Weiß, invertiert).
   - **Lokaler 3D-Druck-Optimierer** (BT.709-Graustufen, kanten-erhaltende Glättung, S-Kurve, Kanten-Klarheit – 100 % lokal, 0 €) + optionaler **Cover-Art-Prompt**.
   - **Integrierte 15°-Mitnehmer-Führung mit XY-Wellen-Rastung** (Ø 18 mm Nabe, `1,44 mm` Klingen, `Ø 2,0 mm` Mitnehmerstift): verhindert Vertauschen/Überdrehen der Klingen und rastet beim Auffächern spürbar ein – flach und ohne Stützen druckbar.
   - **4-teiliger Schraubverschluss (ohne Metallteile, ohne Brim, ohne Stützen):** liegend gedruckte Hülsenschraube (`M5,9 × 1,60`, Ø `5,90 mm` Lagerschaft in `6,2 mm` Bohrung) + verdrehsichere `24Z`-Rastscheibe (Stirnverzahnung gegen selbsttätiges Aufdrehen) + offene Durchgangsmutter + glatte Linsen-Kopfkappe.
   - **1-Klick-Export** als 2 wasserdichte `.3mf`-Bauplatten für Bambu Studio (`0,4 mm` Düse, `0,16 mm` Schichthöhe, **Arachne**, `3` Wandlinien, `100 %` Geradlinig/`Rectilinear`, `0,15 mm` Elefantenfuß-Kompensation, kein Brim, keine Stützen).
   - Start:
     ```bash
     python3 halftone_studio.py
     # Browser öffnen: http://127.0.0.1:8766/
     ```

## Echte Druckergebnisse (Bambu Lab A1 · 0,4 mm Düse · Anycubic PLA Schwarz)

Gedruckt mit dem Prozessprofil [bambu-a1-stencil-halftone-v2.process.json](docs/bambu-a1-stencil-halftone-v2.process.json) (`0,16 mm` Schichthöhe, ohne Stützen, ohne Brim):

| Gegenlicht-Wirkung (Waben-Halftone) | Draufsicht (9 Klingen & Linsen-Schraubverschluss) |
| :---: | :---: |
| ![Gegenlicht-Ergebnis](docs/ergebnisse/faecher-v6-gegenlicht-ergebnis.jpg) | ![Draufsicht mit Schraubverschluss](docs/ergebnisse/faecher-v6-flach-schraubverschluss.jpg) |

### 3D-Bauplatten & Software-Interface

| Waben-Vorschau aus dem Studio | Platte 1 (Klingen 1–5) | Platte 2 (Klingen 6–9 & Schraubverschluss) |
| :---: | :---: | :---: |
| ![Waben-Vorschau aus dem Studio](docs/ergebnisse/studio-waben-vorschau.png) | ![SolidCraft Platte 1](docs/ergebnisse/solidcraft-platte1-klingen.png) | ![SolidCraft Platte 2](docs/ergebnisse/solidcraft-platte2-schraubverschluss.png) |

*(Weitere Details zu den physischen Tests: [Testprotokoll](docs/test-log.md) & [Druckprofil](docs/print-profile.md).)*

2. **Lithophan-Faltfächer (`tool.py` + `build_fan.py`)** — ersetzt das Relief der 11 Klingen des MakerWorld-Modells „Anaxa Folding Fan" durch ein Relief aus deinem Bild (für weißes PLA im Gegenlicht).

> **Hinweis zu persönlichen Daten:** Alle hochgeladenen Bilder bleiben zu 100 % lokal auf deinem Rechner (`127.0.0.1`). Es gibt keine externen Google Fonts, keine CDNs und kein Tracking. (Nur wenn du lokal einen Gemini-API-Schlüssel als `GEMINI_API_KEY` setzt und die KI-Funktion nutzt, geht das Bild an Google.) `bilder/`, `projekte/`, `*.3mf` und lokale Projekt-Skripte sind per `.gitignore` ausgeschlossen.

## Wichtig vorab: das Fächermodell ist nicht dabei

Das Repo enthält **kein** 3D-Modell des Fächers. `fan01.3mf` stammt vom Designer *ansel_nightshade* auf MakerWorld und steht unter der „Standard Digital File License". Lade es dort selbst herunter und lege es in diesen Ordner:
https://makerworld.com/de/models/2527401-anaxa-folding-fan

Aus der Datei abgeleitete Dinge (Klingenmaße, Fächermaske, Ergebnis-3MF) werden lokal erzeugt und sind per `.gitignore` vom Repo ausgeschlossen. Gib sie nicht weiter.

## Beispiele

Zwei gemeinfreie Motive liegen in `beispiele/` (Quellen: `beispiele/ATTRIBUTION.md`). Links das Original, rechts nach der Bildbearbeitung (Schwarzweiß, Tonwerte für Durchlicht):

![Die große Welle](docs/beispiele/grosse-welle-vorher-nachher.jpg)
![Van Gogh, Selbstbildnis mit Strohhut](docs/beispiele/van-gogh-1887-vorher-nachher.jpg)

## Voraussetzungen

- Python 3.10 oder neuer
- `pip install -r requirements.txt`
- die Original-3MF als `fan01.3mf` (siehe oben)
- zum Drucken: Bambu Studio

## Ablauf

```bash
python3 prepare.py        # einmalig: Klingenmaße und Fächermaske aus fan01.3mf ableiten
python3 tool.py           # Oberfläche starten, dann http://127.0.0.1:8765/auswahl.html öffnen
```

In der Oberfläche:

1. **Bild wählen.** Eigene Bilder legst du in `bilder/` (PNG mit Transparenz = Freisteller, sonst JPEG/PNG). Die Beispiele aus `beispiele/` sind sofort da.
2. **Ausschnitt.** Fächer mit der Maus verschieben, Mausrad = Größe, Regler = Drehung. Der rote Umriss zeigt, was auf den Fächer kommt. Der dunkle Kreis am Drehpunkt ist Nabe und Griff und bleibt im Druck undurchsichtig.
3. **Bild optimieren.** „Auto-Optimieren" sucht Hauttöne und stellt Helligkeit, Kontrast und Schatten ein. Dazu Stile (Natürlich, Kontrastreich, Weich, Grafisch) und Regler. Die Ansichten **Durchlicht** und **Relief** zeigen das Ergebnis, bevor etwas gebaut wird.
4. **Druckqualität.** Relief-Raster 0,5 / 0,3 / 0,25 mm, dünnste und dickste Stelle.
5. **Als Motiv speichern** schreibt `settings.json`, **Speichern + 3MF bauen** erzeugt `fan-eigen.3mf` (etwa eine Minute).

Ohne Oberfläche: `python3 build_fan.py 3mf` baut mit der vorhandenen `settings.json`, `python3 build_fan.py vorschau` schreibt die Vorschaubilder. Als Startpunkt dient `settings.example.json`.

Im Bambu Studio dann Drucker **A1**, 0,4-mm-Düse, Schichthöhe **0,08 bis 0,12 mm**, 100 % Infill. Die 3MF trägt noch das Profil des Originals (P1S, 0,2 mm).

## Wie es funktioniert

- Die Klingen des Originals liegen schon im aufgeklappten Fächer (11 Klingen, 14° Abstand, 205,7 mm lang). Das Foto wird mit Drehpunkt, Größe (px/mm) und Drehung darübergelegt.
- Jede Klinge wird neu als geschlossene Platte gebaut. Nabe, Griff, Ziernuten und Loch (innerhalb 60 mm um den Drehpunkt) übernimmt das Programm vom Original, außerhalb entsteht das Relief aus dem Bild.
- Dicke 0,8 bis 2,8 mm. Die Kennlinie folgt dem Durchlicht (`Helligkeit = exp(−k · Dicke)`), damit Schatten und Mitten wie im Bild wirken.
- Bildbearbeitung: kantenerhaltendes Entrauschen, weicher lokaler Kontrast, Schärfe, Schatten aufhellen, Kontrast, Gamma.
- **Auto-Optimieren** ist klassische Bildanalyse (Hautton-Erkennung), kein neuronales Netz.
- **Mesh-Check bei jedem Bau:** jede Kante genau zweimal gegenläufig (wasserdicht), keine Nullflächen, keine invertierten Oberseiten im Relief, Volumen größer null. Bei einem Fehler wird keine Datei geschrieben.

## Grenzen

- **Waben-Fächer Studio (`halftone_studio.py`):** Physisch auf dem Bambu Lab A1 (`0,4 mm` Düse, Anycubic PLA Schwarz) gedruckt und getestet (siehe [Testprotokoll](docs/test-log.md)). Hinweis zu PLA: formstabil bis ca. `55 °C` – nicht in praller Sonne oder im heißen Auto lagern.
- **Lithophan-Faltfächer (`tool.py` / `build_fan.py`):** Nicht gedruckt und nicht im Slicer geprüft.
- Nabe und Griff sind undurchsichtig. Das Motiv sollte dort nichts Wichtiges zeigen.
- Das Relief hat die Auflösung des Rasters (Standard 0,3 mm). Feiner ist größer: bei 0,3 mm etwa 1,9 Mio. Dreiecke und 24 MB.
- Freisteller müssen selbst erstellt werden. Ein getesteter KI-Freisteller (rembg/u2net) war bei lockigem, dunklem Haar schlechter als ein manueller.

## Datenschutz

Bilder bleiben auf deinem Rechner. Der Server lauscht nur auf `127.0.0.1`, es gibt keine Netzwerkzugriffe und kein Tracking. `bilder/`, `settings.json` und Vorschauen sind von Git ausgeschlossen, damit keine persönlichen Fotos im Repo landen.

## Lizenz

Quellcode: **GPL-3.0-or-later** (`LICENSE`). Dokumentation & Texte (`docs/`, `README.md`): **CC BY 4.0**. Beispielbilder: gemeinfrei, Quellen in `beispiele/ATTRIBUTION.md`. Verwendete Bibliotheken & Icons: `THIRD_PARTY_LICENSES.md`. Das externe Lithophan-Fächermodell (`fan01.3mf`) ist nicht Teil des Repos und hat eine eigene Lizenz (siehe oben); das **Waben-Fächer Studio** benötigt es nicht.

## Hinweis zur Entstehung

Dieses Projekt wurde von `lowkii studio` mit Unterstützung von KI-Werkzeugen entwickelt. Ergebnisse und Rechtsfragen verantwortet der Betreiber.

*lowkii studio*
