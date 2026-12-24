# Waben-Fächer Studio

**Dein Foto als 3D-gedruckter Fächer.** Du ziehst ein Foto in den Fächer-Ausschnitt, exportierst die Dateien und druckst sie auf dem Bambu Lab A1, ohne Stützen. Das Bild entsteht aus einem Muster von Wabenlöchern.

**[Im Browser ausprobieren](https://lowkii-studio.github.io/waben-faecher-studio/)** · [Impressum](IMPRESSUM.md)

| Gegenlicht-Wirkung | Draufsicht mit Schraubverschluss (9 Klingen) |
| :---: | :---: |
| ![Fächer im Gegenlicht](docs/ergebnisse/faecher-v6-gegenlicht-ergebnis.jpg) | ![Draufsicht mit Schraubverschluss](docs/ergebnisse/faecher-v6-flach-schraubverschluss.jpg) |

## Auf einen Blick

- **Material:** Es muss nicht durchscheinen, die Farbe spielt keine Rolle (die App zeigt helles und dunkles Filament als Beispiele). **Getestet mit schwarzem Anycubic PLA, 1,75 mm.** Andere starre Filamente funktionieren vermutlich ebenfalls, weiches TPU vermutlich nicht. Das ist nicht getestet.
- **Drucker:** optimiert für Bambu Lab A1, 0,4 mm Düse. Kein Brim, keine Stützen.
- **Dateien:** `.3mf`, eine Datei pro Druckplatte. 9 Klingen sind 2 Dateien, 12 Klingen 3 Dateien. Die letzte Platte enthält den Schraubverschluss.
- **Größe:** 9 Klingen (kompakter Fächer, 135°) oder 12 Klingen (voller Halbkreis, 180°). Die Klingen sind 205 mm lang.
- **Dicke:** Du wählst in der App die Dicke pro Klinge: 1,28 mm (Schlank & leicht), 1,44 mm (Standard) oder 1,60 mm (Extra steif). Die Länge der Schraube passt sich automatisch an.
- **Getestet** sind Standard mit 9 Klingen und Schlank & leicht mit 12 Klingen. Die Stufe „Extra steif“ (1,60 mm) ist noch nicht gedruckt.

### Druckzeit, Platten, Filament

Geschätzt mit Bambu Studio für den A1 (0,4 mm Düse, Anycubic PLA, Profil siehe unten). Die echte Zeit weicht ab. Das Gewicht hängt auch vom Motiv ab.

| Fächer | Druckzeit (ca.) | Druckplatten A1 | Filament (ca.) |
| :-- | :-- | --: | --: |
| 9 Klingen, Standard (1,44 mm) | ca. 13 h 15 min | 2 | ca. 70 g |
| 12 Klingen, Schlank & leicht (1,28 mm) | ca. 13 h 40 min | 3 | ca. 70 g |

## So geht's

1. **Foto wählen und platzieren.** Ziehen, zoomen und drehen (Maus, Touch-Pinch und volle Tastatursteuerung). Der Ausschnitt entspricht genau dem Fächer.
2. **Größe und Dicke wählen:** 9 oder 12 Klingen, Schlank & leicht, Standard oder Extra steif.
3. **Optional das Bild optimieren.** Der lokale Optimierer (BT.709-Graustufen, kantenerhaltende Glättung, S-Kurve, Kantenklarheit) arbeitet zu 100 % auf deinem Rechner.
4. **Exportieren** (1 Klick): eine `.3mf` pro Druckplatte, direkt als Download im Browser.
5. **In Bambu Studio öffnen und drucken.** Das Prozessprofil liegt im Repo: [`docs/bambu-a1-stencil-halftone-v2.process.json`](docs/bambu-a1-stencil-halftone-v2.process.json).

Die Online-Version exportiert selbst. Der lokale Start ist optional:

```bash
python3 halftone_studio.py
# Browser öffnen: http://127.0.0.1:8766/
```

Voraussetzungen lokal: Python 3.10 oder neuer, `pip install -r requirements.txt`, zum Drucken Bambu Studio.

## Druckprofil

Aus der Profil-Datei im Repo: Düse 0,4 mm, Schichthöhe 0,16 mm, Wandgenerator Arachne, 3 Wandlinien, 100 % Füllung (Geradlinig/Rectilinear), Elefantenfuß-Kompensation 0,15 mm, kein Brim, keine Stützen. Der Fächer ist physisch auf dem A1 gedruckt und getestet: [Testprotokoll](docs/test-log.md) und [Druckprofil](docs/print-profile.md).

Hinweis zu PLA: formstabil bis ca. 55 °C. Nicht in praller Sonne oder im heißen Auto lagern.

## Was die Klingen können

- **15°-Mitnehmer-Führung mit XY-Wellen-Rastung** (Ø 18 mm Nabe, Mitnehmerstift Ø 2,0 mm): verhindert das Vertauschen und Überdrehen der Klingen und rastet beim Auffächern spürbar ein. Die Klingen sind flach und ohne Stützen druckbar.
- **Schraubverschluss aus 5 gedruckten Teilen**, ohne Metall, ohne Brim, ohne Stützen: liegend gedruckte Hülsenschraube (`M5,9 × 1,60`), verdrehsichere 24-Zahn-Rastscheibe, offene Durchgangsmutter, glatte Linsen-Kopfkappe und Wellenring.
- **Waben-Graustufen:** Die Fläche der Wabenlöcher folgt der Helligkeit des Bildes (`sqrt`-Skalierung).
- **Barrierefreie Oberfläche:** Ziel ist WCAG 2.2 AA. Automatische Prüfungen liegen in `a11y/`, Handprüfungen in [docs/a11y-check.md](docs/a11y-check.md).
- Der Fächer entsteht komplett aus eigener Geometrie. Ein externes 3D-Modell wird nicht verwendet.

## Beispielbilder

Zwei gemeinfreie Motive („Die große Welle“ und Van Goghs Selbstbildnis) liegen in `beispiele/` und sind in der App sofort wählbar. Quellen: [`beispiele/ATTRIBUTION.md`](beispiele/ATTRIBUTION.md).

## Grenzen

- Der Waben-Fächer ist auf dem Bambu Lab A1 (0,4 mm Düse, Anycubic PLA schwarz) gedruckt und getestet. Gedruckt sind: 9 Klingen in 1,44 mm und 12 Klingen in 1,28 mm. Andere Drucker, Düsen und Materialien sind nicht getestet.
- Nabe und Griff sind massiv. Das Motiv sollte dort nichts Wichtiges zeigen.

## Datenschutz

Bilder bleiben zu 100 % auf deinem Rechner (`127.0.0.1`) bzw. in deinem Browser. Es gibt keine externen Schriften, keine CDNs und kein Tracking. Nur wenn du lokal einen Gemini-API-Schlüssel als `GEMINI_API_KEY` setzt und die KI-Funktion nutzt, geht das Bild an Google.

## Lizenz

Quellcode: **GPL-3.0-or-later** (`LICENSE`). Dokumentation und Texte (`docs/`, `README.md`): **CC BY 4.0**. Beispielbilder: gemeinfrei, Quellen in `beispiele/ATTRIBUTION.md`. Verwendete Bibliotheken und Icons: `THIRD_PARTY_LICENSES.md`.

## Hinweis zur Entstehung

Dieses Projekt wurde von `lowkii studio` mit Unterstützung von KI-Werkzeugen entwickelt. Ergebnisse und Rechtsfragen verantwortet der Betreiber.

*lowkii studio*
