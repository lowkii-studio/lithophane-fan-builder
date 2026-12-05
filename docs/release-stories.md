# Release-Stories & Go-to-Market-Plan: Waben-Fächer Studio

> Projekt: `projects/litophaneFan/` · Absender: `lowkii studio` (`@lowkii.studio`, Ich-Form, kein „wir“)
> Verbindliche Playbook-Grundlagen: [research-guide.md](../../../playbook/research-guide.md), [legal-compliance-guide.md](../../../playbook/legal-compliance-guide.md)

---

## Überblick: Welches Problem wird gelöst & was hat der Nutzer davon?

* **Das Problem:** 3D-gedruckte Klappfächer scheitern meist an drei Hürden: aufwendige CAD-Arbeit für eigene Motive, unzuverlässige Gelenkverschlüsse (Raststifte brechen oder werden locker) und fehlende Praxisnachweise für Standard-Drucker (`0,4 mm`-Düse).
* **Der Nutzen:** Mit dem **Waben-Fächer Studio** erzeugt jede:r aus einem eigenen Foto in wenigen Minuten zwei druckfertige `.3mf`-Bauplatten für den Bambu Lab A1 – ohne CAD-Kenntnisse, ohne Stützen, ohne Brim, mit stufenlos einstellbarem und durch Stirnverzahnung gesichertem Schraubverschluss.

---

## Story 1: Reale Druckergebnisse & 3D-Modell-Screenshots aufbereiten
* **Nutzer-Nutzen:** Sofortiger Beweis, dass der Fächer auf einer Standard-`0,4 mm`-Düse sauber druckt und im Gegenlicht als Waben-Halftone wirkt.
* **Vorhandene reale Druckfotos (`projekte/produktFotos/`):**
  * `faecher-v6-gegenlicht-ergebnis.jpg` (Gegenlicht-Wirkung)
  * `faecher-v6-flach-schraubverschluss.jpg` (9 Interlock-Klingen + Linsen-Schraubverschluss)
* **Offene Aufgaben:**
  * [ ] Detailfoto vom 4-teiligen Schraubverschluss (Hülsenschraube, `24Z`-Rastscheibe, offene Durchgangsmutter, Kopfkappe) aufnehmen.
  * [ ] 2–3 saubere Bambu-Studio-Screenshots erstellen (Platte 1, Platte 2 mit Schraubverschluss, Detail-Zoom auf Gewinde/Stirnverzahnung).
  * [ ] **Compliance-Check:** Nur eigene/freie Motive zeigen (Persönlichkeitsrecht `KUG §§ 22 f.` beachten – keine ungenehmigten Fremd-Porträts).

---

## Story 2: Software-Interface („Waben-Fächer Studio“, `studio/`) aktualisieren
* **Nutzer-Nutzen:** Browser-Workflow („Foto rein → Waben-Vorschau prüfen → `.3mf` exportieren“) spiegelt exakt den aktuellen Schraubverschluss und die brim-/supportfreien Druckregeln wider.
* **Offene Aufgaben:**
  * [ ] Texte/Download-Hinweise in `studio/index.html` & `studio/app.js` von „Stift/Kappen“ auf **Schraubverschluss (`Hülsenschraube + Rastscheibe + offene Mutter + Kopfkappe`)** aktualisieren.
  * [ ] Slicer-Checkliste im Export-Panel auf **`0,4 mm` Düse · `0,16 mm` · `100 %` Geradlinig · Kein Brim · Keine Stützen** aktualisieren.
  * [ ] **Playbook-Gate (`design-system.md`, `accessibility-guide.md`, `legal-compliance-guide.md`):**
    * Keine externen Google Fonts / CDNs (Network-Tab prüfen).
    * WCAG 2.2 AA Kontrast, Tastaturbedienung, `≥ 44×44 px` Touch-Targets prüfen.
    * Screenshot der Studio-UI für GitHub, YouTube & Instagram erstellen.

---

## Story 3: GitHub-Update (`README.md` + Pre-Release-Gate)
* **Nutzer-Nutzen:** Besucher verstehen in 10 Sekunden Funktion, Hardware-Anforderungen, echte Druckergebnisse und Quickstart.
* **Offene Aufgaben:**
  * [ ] `README.md` aktualisieren: echte Druckfotos (`produktFotos/`) + Bambu-Studio-Screenshots + Studio-UI-Screenshot einbinden, Schraubverschluss-Montage erklären.
  * [ ] **Pre-Release Legal Gate (`legal-compliance-guide.md` Abschn. 7):**
    * Lizenzen prüfen: Code `GPL-3.0-or-later`, Doku/Bilder `CC BY 4.0`, `THIRD_PARTY_LICENSES.md` & `beispiele/ATTRIBUTION.md` aktuell, `fan01.3mf` ausgeschlossen.
    * Keine roten Wörter („garantiert“, „100 %“ als Ergebnisversprechen); kurzer Hinweis zur PLA-Wärmegrenze (`~55 °C`).
    * Absender `lowkii studio` (Ich-Form) & inklusive Sprache prüfen.

---

## Story 4: YouTube (Suchbasierter Kanal – Short + kompaktes Demo-Video)
* **Warum YouTube (nach `research-guide.md` Abschn. 6):** Suchbasierter Kanal mit langfristiger Auffindbarkeit (*„3D printed folding fan“, „lithophane halftone fan“, „Bambu Lab A1“*).
* **Nutzer-Nutzen:** Sieht das Falt- und Gegenlicht-Verhalten in Bewegung, versteht den Schraubverschluss-Trick (Stirnverzahnung + Kopfkappe) und findet direkt den GitHub-Link.
* **Format-Entwurf:**
  * **YouTube Short (30–45 s, 9:16):**
    1. *0–5 s Hook:* Zugeklappter Fächer → Aufklappen vor warmem Licht (Gegenlicht-Effekt).
    2. *5–18 s Studio-UI:* Foto in den Browser ziehen → Echtzeit-Waben-Vorschau → `.3mf`-Export.
    3. *18–32 s Mechanik:* Nahaufnahme 100 % gedruckter Schraubverschluss (Hülsenschraube + Rastscheibe + offene Mutter + weiche Kopfkappe, kein Brim/Support).
    4. *32–40 s CTA:* Kostenlos auf GitHub (`lowkii studio`), Link in der Beschreibung / angepinnter Kommentar.
  * **KI-Kennzeichnung (`research-guide.md` Abschn. 8.6):** Reale Druckclips = **Stufe 0 (Mensch)**; falls Text/Skript KI-gestützt = **Stufe 1**. Keine KI-Stimmen/Deepfakes ohne Kennzeichnung.

---

## Story 5: Instagram (`@lowkii.studio` – Karussell + Reel)
* **Warum Instagram:** Visueller Community-Kanal für Maker & 3D-Druck-Begeisterte (max. 2 Kanäle fürs MLP).
* **Nutzer-Nutzen:** Visuelle Inspiration, konkrete Druckparameter zum Nachdrucken und Verweis auf das kostenlose Tool.
* **Karussell-Plan (4–5 Slides):**
  1. `faecher-v6-gegenlicht-ergebnis.jpg` – Hook („Aus einem Foto ein klappbarer 3D-Druck-Fächer“)
  2. `faecher-v6-flach-schraubverschluss.jpg` – Nahaufnahme Klingen & Linsen-Verschluss
  3. Studio-UI-Screenshot – „Kein CAD nötig: Bild positionieren, `.3mf` exportieren“
  4. Bambu-Studio-Platte (`0,4 mm` Düse, `0,16 mm`, `0` Stützen, `0` Brim)
  5. Detailfoto Schraubverschluss-Teile (offene Mutter + `24Z`-Rastscheibe)
* **Text & Gate:** Ich-Form als `lowkii studio` (`@lowkii.studio`), keine roten Wörter, inklusive Sprache, KI-Stufe `0` (echte Fotos) / `1` (Textentwurf), finale Freigabe durch den Menschen.
