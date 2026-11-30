# Handoff: `litophaneFan`

Lithophan-Faltfächer: eigenes Foto als Relief auf die 11 Klingen des MakerWorld-Modells „Anaxa Folding Fan" (`fan01.3mf`), Druck auf Bambu Lab A1.
Stand: 30.11.2026. Nur dieses Projekt bearbeiten, keine anderen Projekte im Repo mischen. Nie zwei Tools gleichzeitig im Ordner arbeiten lassen.

## Ziel-Tool & Modell (nach `playbook/model-allocation-guide.md`, Stand 30.11.2026)
| Aufgabe | Tool & Modell | Zweitwahl |
| :--- | :--- | :--- |
| Weiterentwicklung `build_fan.py`, `tool.py`, `auswahl.html` | Claude Code · Sonnet | Opus bei schwieriger Geometrie (Anschluss Relief/Nabe, neues Verfahren) |
| Visuelle Slicer-Prüfung (Bambu-Studio-Screenshots, Schichtvorschau) | Antigravity · Hydrogen (Medium) | Neon |
| Unabhängiges Code- oder Mesh-Review | Antigravity · Neon (Medium, High bei knappem Befund) | Carbon (Kontingent unklar) |
| Bildbearbeitung/Presets nachjustieren | Claude Code · Sonnet | |

Nicht nehmen: Argon, 3.8 Flash (beide „Leaving Soon"). Vor dem Wechsel Modellliste im Guide prüfen (Abschnitt G).

## Stand
Funktioniert und ist geprüft (Mesh-Check, Vorschau), aber noch **nie im Slicer geöffnet und nie gedruckt**.

- **Ablauf:** `prepare.py` (aus der Original-3MF Klingenmaße und Fächermaske ableiten) → `tool.py` (Auswahl und Bildbearbeitung im Browser) → `build_fan.py 3mf` (schreibt `fan-eigen.3mf`).
- **Mesh-Aufbau:** Jede Klinge wird neu als Platte gebaut: Umriss aus dem Original, Oberseite und Unterseite als Raster (Delaunay im Umriss), Seitenwand je Randkante. Nabe, Griff, Ziernuten, Loch und Rückseiten-Aussparungen (r < 60 mm) werden per senkrechtem Strahl vom Original abgetastet, ab r = 60 mm kommt das Relief aus dem Foto (Rampe über 6 mm). Raster einstellbar (`raster_mm`: 0,5 / 0,3 / 0,25).
- **Dicke:** 0,8 bis 2,8 mm. Kennlinie „log": Durchlicht-Helligkeit ist `exp(-k·Dicke)`, `LMIN` = 0,06 bei 2,8 mm. Alternativ `linear`.
- **Bildbearbeitung:** kantenerhaltendes Entrauschen (Bilateral), weicher lokaler Kontrast (CLAHE zugemischt), Schärfe, Tiefen aufhellen, Kontrast, Gamma, Auto-Kontrast. **Auto-Optimieren** sucht Hauttöne (YCrCb) im sichtbaren Ausschnitt und stellt Gamma, Schatten und Kontrast darauf ein. Das ist klassische Bildanalyse, kein neuronales Netz.
- **Selbsttest (`check()`, läuft bei jedem Bau):** jede Kante genau 2x gegenläufig, 0 Nullflächen, 0 invertierte Oberseiten im Reliefbereich, Volumen > 0. Bei Fehler wird keine 3MF geschrieben.
- **Größe:** Raster 0,3 mm: etwa 180k Dreiecke je Klinge, 1,9 Mio. gesamt, 24 MB. Raster 0,5 mm: 0,85 Mio., 11 MB.

## Dateien
| Datei | Zweck | Im Repo |
| :--- | :--- | :--- |
| `build_fan.py` | Bildverarbeitung, Klingenbau, Mesh-Check, 3MF-Schreiben, Vorschau | ja |
| `tool.py`, `auswahl.html` | lokaler Server (127.0.0.1:8765) und Oberfläche: Ausschnitt, Regler, Durchlicht-/Relief-Ansicht, Speichern, Bauen | ja |
| `prepare.py` | erzeugt `blades.json` und `faecher-maske.png` aus `fan01.3mf` | ja |
| `settings.example.json`, `beispiele/` | Beispieleinstellungen und gemeinfreie Beispielmotive | ja |
| `docs/` | Review-Auftrag, früher Entwurf (nicht umgesetzt) | ja |
| `fan01.3mf`, `fan-eigen.3mf`, `blades.json`, `faecher-maske.png` | Fremdmodell und davon Abgeleitetes | **nein** (Lizenz) |
| `bilder/`, `settings.json`, `vorschau*.png`, `cache/` | persönliche Fotos und lokale Ergebnisse | **nein** (Datenschutz) |

## Erkenntnisse, die man sonst neu herausfindet
- Das Original-Relief ist **kein** sauberes Heightfield (mehrfach gefaltete Flächen ab r > 60 mm). Deshalb kein Weiterverwenden der alten Dreiecke, sondern neu aufbauen.
- Unterhalb r = 60 mm ist das Original eine Platte mit Ober- und Unterseite als Einzelwerte (kein Überhang): Nabe 4,2 mm, Platte 2,8 mm, Aussparungen von hinten. Die Aussparungen passen vermutlich zu den Naben der Nachbarklingen, deshalb exakt übernehmen.
- `z0` (Rücken) kommt aus dem ebenen Bereich r 50 bis 60 mm, nicht aus `min(z)`: Klingen 4 bis 7 sind leicht geneigt (z0 −2,077 bis −2,096 mm).
- Klingenkoordinaten im 3MF liegen schon im aufgeklappten Fächer (14° Abstand, 11 Klingen, Drehpunkt = Lochmitte, 205,7 mm lang). Die Reliefseite (+Z) ist die Schauseite, das Bild steht dort ungespiegelt.
- OpenCV 5 hat keinen `CascadeClassifier` mehr, deshalb Hautton- statt Gesichtserkennung. `rembg` (u2net, lokal) als Freisteller ist auf dem Originalfoto deutlich schlechter als ein manueller Freisteller (Haare werden milchig), deshalb nicht eingebaut.
- Hub und Griff (r < 60 mm) sind undurchsichtig, im Gegenlicht ein dunkler Kreis um den Drehpunkt. Den Ausschnitt so legen, dass dort nichts Wichtiges liegt.

## Offen
1. **Slicer-Prüfung:** `fan-eigen.3mf` in Bambu Studio öffnen. Drucker auf A1, 0,4 mm Düse, Schichthöhe 0,08 bis 0,12 mm, 100 % Infill, Weiß-PLA. Das 3MF-Profil steht noch auf P1S und 0,2 mm (bewusst nicht im Skript geändert).
2. **Probedruck** einer Klinge oder des Kalibrier-Coupons (Idee in `docs/plan.md`): passt `tmin` 0,8 mm und `LMIN`? Biegt sich eine weiße Fläche?
3. **Klingenüberlappung** im Gegenlicht (laut Review auf Stoß, 0,00° bis 0,05°) am echten Fächer prüfen.
4. Optional: `face_count` in `Metadata/model_settings.config` und die Thumbnails der 3MF aktualisieren (Studio rechnet sie beim Öffnen neu).
5. Optional: Hautton-Auto für Nicht-Porträts verbessern (bei Zeichnungen greift der Rückfall auf das ganze Motiv).

## Rechtliches und Datenschutz
- `fan01.3mf` gehört dem MakerWorld-Designer (Lizenz „Standard Digital File License"). Weder die 3MF noch Maße, Maske oder Ergebnis-3MF ins Repo legen oder weitergeben. Quelle: https://makerworld.com/de/models/2527401-anaxa-folding-fan
- Persönliche Fotos nie einchecken (`bilder/` ist ignoriert). Beispiele nur aus `beispiele/` (gemeinfrei, Quellen in `beispiele/ATTRIBUTION.md`).
- Absender der Veröffentlichung: `lowkii studio` (Playbook). Git-Autor im Repo entsprechend gesetzt.

## Einfügbarer Startprompt für Claude Code
```text
Lies HANDOFF.md im Projektordner. Aufgabe: <hier eintragen, z. B. "Slicer-Befunde aus Bambu Studio einarbeiten">.
Regeln: kein Fremdmodell und keine persönlichen Fotos einchecken, nach jeder Änderung an build_fan.py den Mesh-Check laufen lassen (python3 build_fan.py 3mf).
```
