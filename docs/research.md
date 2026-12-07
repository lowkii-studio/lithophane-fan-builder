# Research & Design Brief: Waben-Fächer Studio

> Projekt: `litophaneFan` (Web-Anwendung für Waben-Halftone-Klappfächer, Bambu Lab A1, 0,4 mm Düse, Anycubic PLA Schwarz)
> Stand: 30.11.2026

---

## 1. Leitfragen
1. Wie muss eine Web-Oberfläche aufgebaut sein, damit auch Personen **ohne CAD-, Slicer- oder Bildbearbeitungs-Erfahrung** in unter 2 Minuten ein eigenes Foto sauber in einen 9-Klingen-Fächer einpassen und als druckfertige `.3mf`-Dateien exportieren können?
2. Wie übersetzen wir die visuelle Sprache der Pinterest-Referenz (**HEY HONEY / MR BEE**, Joseph Crisp, Behance) in ein eigenständiges, barrierefreies Werkzeug mit **Waben (Honeycomb)** als Stilelement und dem **Fächer als interaktivem Ausschnitt**?
3. Welche Bildtypen funktionieren im Waben-Halftone-3D-Druck (0,4 mm Düse, 1,75 mm Pitch) besonders gut – und wie zeigen wir das über direkte Bildbeispiele und sofortiges Feedback?

---

## 2. Zielgruppe & Job-to-be-Done (MLP)
- **Erstzielgruppe:** Kreative Maker, Geschenk-Gestaltende und 3D-Druck-Einsteiger:innen mit Desktop-FDM-Drucker (primär Bambu Lab A1), die aus persönlichen Fotos, Illustrationen oder Kunstwerken einen individuellen Klappfächer drucken möchten.
- **Job-to-be-Done:**
  > „Wenn ich ein eigenes Foto oder Motiv als Klappfächer 3D-drucken möchte, will ich es direkt im echten Fächer-Ausschnitt verschieben, skalieren und sofort als Waben-Vorschau sehen, damit ich ohne komplizierte CAD-Programme sofort druckfertige Bauplatten für meinen Slicer erhalte.“
- **Heutige Notlösung:** Python-Skripte mit Pixel-Koordinaten, manueller Bildzuschnitt in externen Tools, Blindflug bei der Frage, wie Gesichter und Graustufen nach der Waben-Rasterung wirklich wirken.
- **Kernerlebnis:** Bild hineinziehen (oder Beispiel anklicken) → im echten 9-Klingen-Fächer intuitiv platzieren → Live-Waben-Vorschau (Nah + 1,5 m Abstand) prüfen → 1-Klick-Export der fertigen `.3mf`-Bauplatten.

---

## 3. UI/UX-Research & Referenzen (Cross-Domain, Anti-Klon)

### A. Analyse der Nutzer-Referenz (`pinterest.com/pin/517210338478387035` – „HEY HONEY / MR BEE“)
- **Stärken:** Mutiges, warmes Editorial-Color-Blocking (tiefes Anthrazit `#141311`, warmes Honig-Gold `#F2B705`, gebranntes Terracotta `#C85A17`, warmes Creme `#FAF6EE`), dezentes **Sechseck-Wabengitter** als architektonische Struktur, markante schmale Display-Überschriften und feine **Schritt-Zahlen (`01`, `02`, `03`)** für klare Führung.
- **Übersetzung ins Werkzeug:** Keine überladene SaaS-Toolbar, sondern ein ruhiger, geführter 3-Schritte-Fluss (`01 Motiv` → `02 Ausschnitt` → `03 Drucken`) rund um eine große, zentrale **Fächer-Bühne**.

### B. Branchenfremde Produkt-Referenzen (keine 3D-Druck-Klone)
| Referenz | Domäne | Übernommenes Prinzip | Link |
| :--- | :--- | :--- | :--- |
| **Teenage Engineering** | Audio-Hardware | Taktile, eindeutige Bedienelemente; Zahlenwerte in Monospace; klare Trennung zwischen Bühne und Reglern | https://teenage.engineering |
| **Aesop / Editorial Craft** | Kosmetik / Print | Warmes Off-White, ruhiger Weißraum, respektvolle, klare Typo-Hierarchie | https://www.aesop.com |
| **Refero / Godly Editorial Tools** | Web-Design-Archive | Große interaktive Leinwand im Zentrum, 1px-Strukturlinien, schmale Schritt-Indikatoren | https://refero.design · https://godly.website |

### C. Ergonomie & UX Best Practices für Bild-Ausschnitt-Editoren
- **Direkte Manipulation auf der Fächer-Bühne:** Ziehen (Pan), Mausrad / Pinch (Zoom), feine Drehung und 1-Klick-Zentrieren – immer mit exakter 9-Klingen-Maske und sichtbarem geschlossenen Griffbereich (r = 58 mm), damit wichtige Gesichtszüge nie im Griff oder auf einer Klingennaht landen.
- **Progressive Disclosure:** Standardmäßig nur **3 verständliche Druck-Presets** (*Fein / Porträt*, *Ausgewogen*, *Extra Robust*) + Helligkeit/Kontrast. Experten-Parameter (Pitch, Min/Max-Loch, Gamma, Kontur-Schutz) bleiben sauber eingeklappt.
- **Sofort-Vertrauen durch 3 Ansichtsmodi:** `Original` (zum Positionieren), `Waben-Vorschau` (echte 1:1-Waben) und `1,5 m Abstand` (zeigt realistisch, wie das Auge die Graustufen mischt).
- **Kuratierte Bildbeispiele (1-Klick-Start, gemeinfrei):**
  1. *Die große Welle vor Kanagawa* (Hokusai, Public Domain – starker Kontrast)
  2. *Vincent van Gogh, Selbstbildnis mit Strohhut 1887* (Met Museum, CC0 – Graustufen-Porträt)

---

## 4. Design Brief & Barrierefreiheit (WCAG 2.2 AA / AAA)

- **Gewählter Stil:** **Honeycomb Atelier** (HEY HONEY × Editorial), umschaltbar zwischen **Dunkel-Atelier** (Standard für Durchlicht-Vorschau) und **Warmes Papier (Hell)**.
- **Icons:** **Phosphor Icons** (MIT-Lizenz, lokal als Inline-SVG gebündelt – keine externen CDNs).
- **Typografie:** Lokaler System-/Editorial-Font-Stack (kein externes Google Fonts CDN wegen DSGVO / `legal-compliance-guide.md`), Display-Headlines condensed/uppercase, Zahlenwerte `font-variant-numeric: tabular-nums`.
- **Geprüfte Kontrast-Matrix (niemals hellgelbe Schrift auf hellem Grund!):**

| Theme | Hintergrund | Text / Akzent | Kontrast | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Dunkel (Standard)** | `#141311` (Anthrazit) | `#FAF6EE` (Warmweiß) | **16,8 : 1** | AAA |
| **Dunkel** | `#141311` (Anthrazit) | `#F2B705` (Honig-Gold) | **10,6 : 1** | AAA |
| **Dunkel** | `#1E1C19` (Karte) | `#D6CFC2` (Sekundärtext) | **10,4 : 1** | AAA |
| **Dunkel (CTA)** | `#F2B705` (Honig-Button) | `#141311` (Anthrazit-Text) | **10,6 : 1** | AAA |
| **Hell (Warmes Papier)** | `#FAF6EE` (Creme) | `#1C1917` (Espresso) | **16,1 : 1** | AAA |
| **Hell (Warmes Papier)** | `#FAF6EE` (Creme) | `#8A3B08` (Gebranntes Terracotta) | **7,4 : 1** | AAA |
| **Hell (Karte)** | `#FFFFFF` (Weiß) | `#4A433B` (Sekundärtext) | **9,8 : 1** | AAA |

- **Social- & Editorial-Stil (`projekte/social/`, 4:5 `1080×1350 px`):**
  - **Layout:** Full-Bleed-Fotos (`#141311` Anthrazit-Verlauf als Scrim) bzw. dunkler `#141311`-Fond mit subtilem Wabengitter (`#2A261E`).
  - **Typografie-Hierarchie:**
    - **Headlines:** `Avenir Next Condensed Heavy` (`84 px` / `64 px`, Großbuchstaben, Warmweiß `#FAF6EE` + Honig-Gold `#F2B705` für den Fokus-Satz).
    - **Sublines:** `Avenir Next Demi Bold` (`30 px` / `27 px`, `#E8E2D6`) mit vertikalem **`5 px` Honig-Gold-Akzentbalken (`#F2B705`)** links.
    - **Badges & Metadaten:** `SFNSMono` (`21 px`) für Kategorie-Pills (`#F2B705` auf `#141311`), `@lowkii.studio` und Seitennummer (`01/05`–`05/05`).
- **Accessibility-Pflichten (BFSG / WCAG 2.2 AA):**
  - Vollständige **Tastaturbedienung** inkl. Bildverschiebung per Pfeiltasten (`Shift` = fein), Zoom per `+`/`-`, Drehen per `[`/`]`, Reset per `0`.
  - **Adaptive Input Hints:** Bedienhinweise schalten automatisch zwischen `Maus`, `Touch` und `Tastatur` um (`aria-keyshortcuts` für Screenreader).
  - **Touch-Targets ≥ 44×44 px**, deutlicher `:focus-visible`-Ring, `aria-live="polite"` Statusmeldungen, `@media (prefers-reduced-motion: reduce)`.
  - **Offene & inklusive Sprache:** Klare, respektvolle, diskriminierungsfreie deutsche Sprache ohne Fachjargon in den Hauptschritten.

---

## 5. Zielgruppen, Einsatzorte & Markenbrief (nach `playbook/research-guide.md`)

### 5.1 Warum eigene Bilder auf einem Klappfächer?
- **Einzigartigkeit statt Massenware:** Auf Events sieht man überall dieselben gekauften Standard-Fächer. Ein eigenes Motiv (Crew-Logo, DJ-/Festival-Referenz, Porträt, Illustration, Insider-Witz) macht den Fächer zum persönlichen Statement und Gesprächsstarter.
- **Lichtspiel im Gegenlicht:** Durch die flächentreuen Waben-Durchbrüche leuchtet das Motiv vor Club-Spotlights, Bühnenlicht, Kerzen oder Sonnenuntergang wie ein grafischer Scherenschnitt.

### 5.2 Segmente & Bewertung (1–5 Punkte)
| Segment (Job-to-be-Done) | Schmerz | Notlösung heute | Erreichbarkeit | Risiko (inv.) | Gesamt |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Club-, Techno- & Festival-Szene** *(„Wenn es auf dem Floor heiß wird, will ich einen stabilen Fächer mit eigenem Motiv, der im Spotlight wirkt und beim energischen Wedeln hält.“)* | 5 | 4 | 5 | 5 | **19** |
| **2. Social-Dancer (Salsa, Bachata, Lindy Hop)** *(„Zwischen heißen Tänzen will ich einen leichten, griffigen Fächer, der einhändig öffnet und zu meinem Outfit passt.“)* | 4 | 4 | 4 | 5 | **17** |
| **3. Persönliche Geschenke & Events (Hochzeit, Geburtstag, Pride)** *(„Ich will ein persönliches Unikat aus einem Foto drucken, ohne im CAD zu basteln.“)* | 4 | 4 | 4 | 5 | **17** |

### 5.3 Beachhead-Erstzielgruppe (MLP)
> „Dieses Produkt ist für **3D-Druck-Maker:innen und Event-Gänger:innen (Techno, Festivals, Salsa-Socials)**, die **auf heißen Tanzflächen heute nur generische, klapprige Kauf-Fächer** haben. Sie lieben es, weil **ihr eigenes Foto im Gegenlicht aufleuchtet und der Schraubverschluss auch beim kräftigen Wedeln hält**.“

### 5.4 Kanäle & Markenbrief
- **Kanäle (max. 2 fürs MLP):** **YouTube Shorts** (suchbasiert, zeigt Falt- & Gegenlicht-Effekt) + **Instagram (`@lowkii.studio`)** (visuelle Community).
- **Tonalität:** *direkt, bildhaft, einladend* (Erlebnis & Szene zuerst, Druckdaten als Service dahinter; Ich-Form als `lowkii studio`, keine roten Wörter).
- **Hinweis zur Produktsicherheit:** PLA ist bis ca. `55 °C` formstabil – nicht in praller Sonne oder im heißen Auto liegen lassen.

---

## 6. Datenschutz, Recht & Haftung
- **100 % lokal:** Alle hochgeladenen Bilder werden ausschließlich im Browser und im lokalen Python-Server (`127.0.0.1`) verarbeitet – kein Cloud-Upload, keine Tracking-Skripte, keine externen Schrift-/Icon-CDNs.
- **Sicherheitshinweis:** Kein medizinisches/reguliertes Produkt; kurzer Hinweis im Export-Bereich, dass PLA bis ca. 55 °C formstabil ist (nicht im heißen Auto liegen lassen).
