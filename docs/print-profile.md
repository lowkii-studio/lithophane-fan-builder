# Druckprofil V2: Kompakter Festival-Stencil-Fächer (Anycubic PLA Schwarz)

Nach [playbook/print-profile-guide.md](../../../playbook/print-profile-guide.md).

- **Zweck / Stufe:** Kompakter Festival-/Party-Fächer mit Stencil-Durchbrüchen, Funktions-Prototyp (zuerst Passungs-Coupon `coupon-v2-raststift.3mf`, danach `fan-rakete-v2.3mf`)
- **Last / Umgebung:** Wedeln (Biegung), Transport in Bauchtasche, Festival/Club/Innenraum (Hinweis: PLA formstabil bis ~55 °C – nicht in praller Sonne im Auto/Zelt lagern)
- **Anforderungsprofil:** P2 Funktion & Passung (Raststift, Gelenkspiel) + P4 Optik (scharfe Stencil-Kanten)
- **Hardware:** Bambu Lab A1, Düse 0,4 mm, offen, Textured PEI
- **Software:** Bambu Studio, Generator `v2_stencil_fan.py` (Export ausschließlich `.3mf`)
- **Material:** **Anycubic PLA Schwarz** (Standard-Filament des Nutzers; hohe Steifigkeit, 100 % blickdicht → ideal für echte Stencil-Durchbrüche). Alternative für Hitze: PETG Schwarz (weicher beim Wedeln, aber temperaturbeständiger bis ~75 °C). Ausschluss: ASA/ABS/PC (A1 offen).
- **Schichtorientierung:**
  - **Klingen:** Flach liegend auf dem Bett (`Z = 1,44 mm`), Extrusionsbahnen laufen längs über Griff und Klingenrahmen → maximale Biegefestigkeit ohne Sollbruchstelle.
  - **Hülsenschraube:** **Liegend** auf der symmetrischen Abflachung (`4,64 mm` Höhe), sodass die Bahnen längs über den Schaft und das Gewinde laufen → maximale Scher- und Zugfestigkeit (nicht stehend drucken!).
  - **Rastscheibe, offene Durchgangsmutter & Kopf-Abdeckkappe:** Flach liegend auf der glatten Unter-/Stirnseite (`0` Stützen, `0` Brim).
- **Prozess (Bambu Studio, 0,4 mm Düse):**
  - **Schichthöhe:** `0,16 mm` (`9` Schichten für `1,44 mm` Klingen; `1,60 mm` Gewindesteigung und `0,32 mm` Stirnverzahnung liegen exakt im `0,16 mm`-Raster)
  - **Wandlinien (Wall Loops):** `3` (bei `0,42 mm` Extrusionsbreite)
  - **Füllung (Infill):** `100 %` **Geradlinig (`Rectilinear`)** (nicht Kubisch!)
  - **Stützen:** Keine (`0` Stützen nötig)
  - **Elefantenfuß-Kompensation:** `0,15 mm` (wichtig für saubere Stencil-Kanten, Gewinde und `0,32 mm`-Stirnverzahnung)
  - **Brim:** **Kein Brim** (`no_brim`) an Klingen und Verschlussteilen – verhindert störendes Nacharbeiten/Entfernen an Gewinde und Verzahnung; auf sauberer PEI-Texturplatte (`60 °C`) haftet auch die liegende Schraube ohne Brim.
- **Filament (Anycubic PLA Schwarz):** Düse `210 °C` (205–215 °C), Bett `60 °C`, Bauteilkühlung `100 %` ab Schicht 2
- **Probedruck (Physisches Tor):** Zuerst `coupon-v2-raststift.3mf` drucken (~15 min, ~6 g) → Bohrungsspiel (`6,2–6,5 mm`), Raststift-Klick und `1,68 mm`-Stege prüfen, dann kompletten Fächer drucken.
