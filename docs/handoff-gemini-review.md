# Handoff: Review Lithophan-Fächer (nur lesen, nichts ändern)

## Ziel-Tool & Modell (nach `playbook/model-allocation-guide.md`, Stand 30.11.2026)
- **Antigravity · Gemini 4 Neon, Denkstufe Medium** (Review, Geometrie-Logik nachrechnen). Bei knappem Befund High.
- Zweitwahl: **Carbon** (nur wenn Neon nicht reicht; Kontingent unklar).
- Nicht nehmen: Argon, 3.8 Flash (Leaving Soon), Hydrogen (zu leicht für diese Prüfung).
- Start: neue Sitzung im Projektordner, Prompt: „Lies docs/handoff-gemini-review.md und mach den Review, ändere nichts."

Ordner: `<Projektordner>`
Nur dieses Projekt ansehen. Keine anderen Projekte im Repo mischen.

## Ziel
Faltfächer "Anaxa" (MakerWorld 2527401, `fan01.3mf`, P1S-Profil) mit eigenem Foto als Lithophan-Relief auf Bambu Lab A1 drucken.
`build_fan.py` ersetzt das Relief der 11 Klingen und schreibt `fan-eigen.3mf`.

## Fakten aus dem Original (gemessen)
- 11 Klingen (object_4..16 ohne 3 und 8; 3 und 8 sind die Stifte), je ein Mesh, Relief eingebacken.
- Klingenkoordinaten liegen schon im aufgeklappten Fächer: Abstand 14 Grad, 140 Grad gesamt, Drehpunkt = Mitte des Lochs (r 6,9 mm), Länge bis Spitze 205,7 mm.
- Rückseite flach bei z_min; Relief-Dicke Original 0,1 bis 2,8 mm; Nabe 4,2 mm dick; Platte (Griff) bei 2,8 mm, Zierrillen am Griff.
- Relief beginnt bei r >= ca. 60 mm vom Drehpunkt (darunter Platte, Nabe, Ziermuster).

## Was das Skript macht
1. Foto (Freisteller-PNG mit Alpha) -> Graustufen, CLAHE, Rand 5 px eingezogen, Gamma 0,75.
2. Pro Klinge: Kanten im Reliefbereich teilen (max 1,0 mm), Oberseitenpunkte mit r >= 60 mm auf neue Dicke setzen (0,6 mm hell bis 2,8 mm dunkel), weicher Übergang 6 mm.
3. Abbildung Foto <-> Klinge: Drehpunkt (1267, 1304) px, 6 px/mm, 0,5 Grad Drehung; Bild liest sich richtig von der Reliefseite (Oberseite).

## Bitte prüfen
1. Abbildung in `sample()` (Vorzeichen y, Drehrichtung, Spiegelung): stimmt die Ausrichtung zu `auswahl.html` (Canvas `translate/rotate/scale`)? Ist die Blickseiten-Annahme (Reliefseite = Schauseite) plausibel?
2. `split()`: Kantenteilung nur zwischen Oberseitenpunkten, Muster für 1/2/3 geteilte Kanten, Windungsrichtung. Kann das Risse oder T-Kanten erzeugen? (Selbsttest ergab: jede Kante 2x, keine doppelten gerichteten Kanten, aber 1.600 bis 4.600 degenerierte Dreiecke je Klinge.)
3. Dicken-Logik: `tmin` 0,6 mm für Stabilität sinnvoll? Zu dünn für 0,2-mm-Schichten? Überlappung der Klingen im aufgeklappten Fächer: Dickensumme okay?
4. Wird die Datei im Bambu Studio sauber geöffnet (Metadaten `face_count` in `model_settings.config` ist nicht aktualisiert, Thumbnails sind alt)? Drucker steht noch auf P1S, nicht A1.
5. Größe: 35 MB, 2,3 Mio. Dreiecke. Besseres Verfahren (Raster-Heightfield statt Kantenteilung)?

## Dateien
- `build_fan.py`, `settings.json`, `blades.json` (Loch/Spitze je Klinge), `auswahl.html`, `faecher-maske.png`
- `vorschau-relief.png` (Durchlicht-Simulation), `fan01.3mf` (Original), `fan-eigen.3mf` (Ergebnis)

## Ausgabe erwartet
Liste der Befunde nach Schwere (Fehler / Risiko / Hinweis) mit Zeile in `build_fan.py`. Keine Dateien ändern.
