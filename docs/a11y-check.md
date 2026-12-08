# Barrierefreiheit: Prüfstand Waben-Fächer Studio

Ziel: WCAG 2.2 AA. Ablauf und Pflicht: `~/Projekte/playbook/accessibility-testing-guide.md` §3.

## Maschinell (läuft automatisch)

`cd a11y && npm install && npm test` baut `_site/` und prüft die öffentliche Seite:
axe (dunkel, hell, KI-Feld und Feintuning offen, Impressum, Datenschutz) · Tastatur (Sprunglink zuerst, Fokus sichtbar, alle Bedienelemente erreichbar, Bühne per Pfeil und Plus) · Klickflächen ≥ 24 px · 320 px ohne waagrechtes Scrollen · keine Anfragen an fremde Server.

Letzter Lauf: 2026-12-08, 36 von 36 bestanden. Neu: Klingenränder werden in allen 6 Kombinationen aus Ansicht und Filament pixelgenau gemessen (WCAG 1.4.11, mind. 3:1).

## Von Hand (vor jeder Veröffentlichung abfragen)

| # | Prüfung | Status | Datum, wer |
|---|---|---|---|
| H1 | VoiceOver am Mac: Seite einmal von oben bis Export durchgehen, alles verständlich angesagt | erledigt (Befunde: Ansichten ohne Erklärung, Tab-Nutzer hörten Erklärtexte nicht, Auswahlen als „gedrückt“ statt Radiogruppe, Regler ohne Einheit; alle behoben, Tests in `a11y/`. Safari-Hinweis: Tab erreicht Links nur mit Option+Tab) | 2026-12-08, Marcel (Safari, Mac) |
| H2 | VoiceOver am iPhone: Beispielbild wählen, Waben-Vorschau, Export | erledigt (2026-12-08, Marcel, iPhone Safari + VoiceOver). Befunde: Tastenkürzel und Maus-Hinweis wurden auf Touch angesagt → auf Touch-Geräten jetzt Finger-Texte, keine aria-keyshortcuts; Verschieben ging nur per Ziehen → Schiebe-Knöpfe ← ↑ ↓ → (WCAG 2.5.7). Nachtest ok. | |
| H3 | Echtes Touch-Gerät: Bild mit Finger verschieben, mit zwei Fingern zoomen und drehen | erledigt (2026-12-08, Marcel, iPhone Safari). Befunde: feste Bühne auf dem Handy → jetzt scrollt die ganze Seite, Miniatur erscheint (behoben); Doppeltipp auf +/− löste Browser-Zoom aus → touch-action: manipulation (behoben, Nachtest 2026-12-08 ok). Hochkant zoomt das Motiv nur per Regler, quer auch mit zwei Fingern: akzeptiert. | |
| H4 | Browser-Zoom 200 % am Desktop: nichts abgeschnitten, nichts überlappt | erledigt (Befunde: Scroll-Falle, feste Riesen-Bühne, gestauchte Vorschau, Ladefehler; alle behoben und als Tests in `a11y/`) | 2026-12-08, Marcel (Chrome, Mac) |
| H5 | Texte verständlich, ohne Fachjargon, keine ausgrenzende Sprache (Mensch liest) | erledigt (28 Texte in Alltagssprache umgestellt, Slicer-Begriffe nur noch im aufklappbaren Bereich, „für Profis“ entfernt, Fehlermeldungen mit Handlungsanweisung) | 2026-12-08, Marcel |
| H6 | Kontrast der Fächer-Vorschau auf echtem Bildschirm in hell und dunkel: Waben erkennbar | erledigt (2026-12-08, Marcel, echter Bildschirm bei geringer Helligkeit: Ränder erkennbar). Vorher maschinell gemessen (Claude, Chrome): Klingenränder hatten 1,1 bis 2,3:1, jetzt zweifarbig (dunkle Kontur + Bernstein) mit mind. 3,25:1 auf jedem Grauton. Hinweis-Badge und Miniatur-Rahmen ok (Rahmen hell 7,4:1). | |

Bekannte Grenze: Die Fächer-Bühne ist ein Canvas. Der Bildinhalt hat keine Textalternative, nur die Bedienung ist beschrieben.
