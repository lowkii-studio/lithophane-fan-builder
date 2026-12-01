# Druckprofil V2: Kompakter Festival-Stencil-Fächer (Anycubic PLA Schwarz)

Nach [playbook/print-profile-guide.md](../../../playbook/print-profile-guide.md).

- **Zweck / Stufe:** Kompakter Festival-/Party-Fächer mit Stencil-Durchbrüchen, Funktions-Prototyp (zuerst Passungs-Coupon `coupon-v2-raststift.3mf`, danach `fan-rakete-v2.3mf`)
- **Last / Umgebung:** Wedeln (Biegung), Transport in Bauchtasche, Festival/Club/Innenraum (Hinweis: PLA formstabil bis ~55 °C – nicht in praller Sonne im Auto/Zelt lagern)
- **Anforderungsprofil:** P2 Funktion & Passung (Raststift, Gelenkspiel) + P4 Optik (scharfe Stencil-Kanten)
- **Hardware:** Bambu Lab A1, Düse 0,4 mm, offen, Textured PEI
- **Software:** Bambu Studio, Generator `v2_stencil_fan.py` (Export ausschließlich `.3mf`)
- **Material:** **Anycubic PLA Schwarz** (Standard-Filament des Nutzers; hohe Steifigkeit, 100 % blickdicht → ideal für echte Stencil-Durchbrüche). Alternative für Hitze: PETG Schwarz (weicher beim Wedeln, aber temperaturbeständiger bis ~75 °C). Ausschluss: ASA/ABS/PC (A1 offen).
- **Schichtorientierung:**
  - **Klingen:** Flach liegend auf dem Bett (`Z = 1,60 mm`), Extrusionsbahnen laufen längs über Griff und Klingenrahmen → maximale Biegefestigkeit ohne Sollbruchstelle.
  - **Raststift:** **Liegend** auf der abgeflachten Seite (`0,6 mm` Flat), sodass die Bahnen längs über den Schaft und die Rastarme laufen → maximale Scher- und Federfestigkeit (nicht stehend drucken!).
  - **Rast-Kappe:** Flach liegend auf der glatten Außenfläche.
- **Prozess (Bambu Studio, 0,4 mm Düse):**
  - **Schichthöhe:** `0,16 mm` (10 Schichten für `1,60 mm` Klingen; schneller, sauberer Stencil-Druck, keine `0,08 mm` mehr nötig)
  - **Wandlinien (Wall Loops):** `3` (bei `0,42 mm` Extrusionsbreite werden Rahmen `2,52 mm` und Stege `1,68 mm` komplett aus massiven Wandlinien gebildet)
  - **Füllung (Infill):** `100 %` Rectilinear (oder 5 Deck- + 5 Bodenschichten bei `0,16 mm` = voll massiv)
  - **Stützen:** Keine (0 Stützen nötig)
  - **Elefantenfuß-Kompensation:** `0,15 mm` (wichtig für saubere Stencil-Kanten und Bohrungen)
  - **Brim:** Kein Brim an den Stencil-Klingen nötig (flache große Auflagefläche auf Textured PEI); beim kleinen liegenden Raststift optional `3 mm` äußerer Brim falls Betthaftung knapp ist
- **Filament (Anycubic PLA Schwarz):** Düse `210 °C` (205–215 °C), Bett `60 °C`, Bauteilkühlung `100 %` ab Schicht 2
- **Probedruck (Physisches Tor):** Zuerst `coupon-v2-raststift.3mf` drucken (~15 min, ~6 g) → Bohrungsspiel (`6,2–6,5 mm`), Raststift-Klick und `1,68 mm`-Stege prüfen, dann kompletten Fächer drucken.
