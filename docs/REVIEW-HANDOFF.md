# Review-Handoff: `litophaneFan` (Stufe 3 – Plan-Review)

- **Ziel-Tool & Modell (Erstwahl):** Antigravity · Hydrogen (Mathematik, Polarkoordinaten-Mapping, 3D-Mesh-Geometrie)
- **Zweitwahl:** Claude Code · Opus (Architektur & Playbook-Prüfung)
- **Startordner:** `<Projektordner>`
- **Projekt:** `litophaneFan` (Parametrischer Lithophanie-Faltfächer)
- **Stand:** Stufe 1 (`docs/research.md`) und Stufe 2 (`docs/plan.md`) erstellt. Noch kein Code geschrieben.

## Prüfschwerpunkte für das Review
1. **Geometrie & Polarkoordinaten:** Prüfe das Mapping eines kartesischen Porträts auf den gebogenen Fächer-Kreisringsektor (`R_in = 90 mm`, `R_out = 210 mm`, `130°`), ohne Personen abzuschneiden und ohne unnatürliche Verzerrung (gerade Projektion auf den Sektor statt polarer Verkrümmung!).
2. **Überlappung im Gegenlicht:** Im Überlappbereich zweier Lamellen liegen zwei Schichten übereinander → doppelte Dicke = dunkler Streifen. Prüfe, ob ein stufenförmiger Überlapp oder ein minimaler Spalt/geringe Überlappung (z. B. `0,5–1,0°` nur am Rand) optisch besser ist.
3. **Mechanik am Drehpunkt:** Wenn 9 Lamellen überlappen und alle flach auf `Z=0` liegen, liegen sie im Stapel gestuft übereinander – prüfe, ob der Griffstiel eine schmale Breite braucht, damit der Fächer sauber bis `130°` aufklappt und komplett zusammenklappt (kein Anstoßen der Lithophanie-Kanten).
4. **DfAM & Slicer-Tauglichkeit:** Prüfe `0,08 mm` Schichthöhe, `0,42 mm`-Wandstärken-Vielfache und `Ø 6,0 / 6,4 mm` Drehstift-Design (liegend gedruckt).

## Einfügbarer Startprompt
```text
Lies docs/research.md und docs/plan.md in <Projektordner>.
Führe ein unabhängiges Plan-Review (Stufe 3 laut playbook/hardware-software-projects.md) durch – besonders für:
1. Kartesisches vs. polares Bild-Mapping auf den Fächerbogen (keine Verzerrung von Gesichtern, keine abgeschnittenen Personen),
2. Überlappungs-Geometrie der Lamellen im Gegenlicht,
3. Faltmechanik am Drehpunkt (Zusammenklappen vs. Aufklappen bis 130°),
4. DfAM für Bambu Lab A1 (0,4 mm Düse, 0,08 mm Schichthöhe, liegender Drehstift).
Schreibe das Ergebnis nach docs/review-hydrogen.md. Noch keinen Code umsetzen.
```
