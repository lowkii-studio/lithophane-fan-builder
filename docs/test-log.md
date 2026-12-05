# Test- & Iterationsprotokoll: Waben-Klappfächer (Bambu Lab A1)

> Dokumentiert alle physischen Testdrucke (Anycubic PLA Schwarz, `0,4 mm` Düse, `0,16 mm` Schichthöhe, Profil `Stencil-Waben-Faecher 0.16mm @A1`) sowie die geplante nächste Leichtbau-Stufe.

---

## 1. Übersicht aller Testdrucke & Ergebnisse

| Version | Klingendicke | Nabe / Führung | Verschluss (Bolzen & Kappe) | Ergebnis (physischer Test) | Nächster Schritt / Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **V3** (`coupon-v3-interlock-3klingen.3mf`, 9-Klingen `v3`) | `1,60 mm` *(10 Schichten)* | Ø 26–27 mm Nabe, `R = 8,5 mm`, `15°`-Langloch + XY-Wellen-Rastung | Liegender Raststift mit Querbalken (`5,30` / `14,60 mm`), offene Kappe | Klick & Rastung funktionierten gut. **Aber:** Aufspreizung zwischen Blättern `0,9–2,0 cm` (21:1-Hebel + Spiel); Verschluss für 9 reale Blätter auf PEI zu kurz (nur 8 passten) und mit 1 Scheibe locker; Querbalken optisch unschön. | Führung in den Griff (`R = 34/46 mm` bzw. `40/29 mm`), 2-Stufen-Ratsche, Linsenoptik. |
| **V5 / V5b** (`coupon-v5b-schlank-rahmen-3klingen.3mf`) | `1,12 mm` *(7 Schichten)* | Ø 18 mm Nabe, `15,6 mm` Griff, `R = 40/29 mm`, `13,8°`-Langloch + XY-Rastung | Liegender Stift mit Querbalken | Mechanismus & `14°`-Überlappung passten sehr gut (0 mm Lücke). **Aber:** Einzelklinge brach beim kräftigen Wedeln an der Griff-Nut (`~1,1 mm` Reststeg + Randkerbe); Bolzen hatte noch Querbalken. | Klingendicke & Seitenstege verstärken, Entlastungsschlitz nach innen verlegen. |
| **V5c** (`fan-paar-gta-v5c-linsenbolzen-platte2.3mf`) | `1,12 mm` | Wie V5b | **Stehender** einteiliger Linsenkopfbolzen | **Bolzen gebrochen** beim Aufstecken (Schichtlinien quer zum Schaft durch stehenden Druck). | Bolzen wieder **liegend** drucken + beidseitig **komplett geschlossene** Linsenkappen. |
| **V6** (`coupon-v6-stabil-3klingen.3mf`, `fan-paar-gta-v6-stabil-platte1/2.3mf`) | `1,44 mm` *(9 Schichten)* | Ø 18 mm Nabe, `17,2 mm` Griff, `R = 34/24 mm`, **`2,81 / 3,27 mm` Stege**, keine Randkerbe | Liegender Ratschenbolzen + 2 geschlossene Ø 14,4 mm Linsenkappen (`2,24 / 2,56 mm`) | Klingen stabil auch beim Wedeln; Kappen-Kammer auf `2,88 mm` vertieft. **Aber:** Verschluss saß noch locker (`4,55 mm` Grip, `0,40 mm` Nase); Gesamtfächer wirkt in `1,44 mm` etwas schwer und grob. | **V6b:** Bolzen gestrafft (`4,20 mm` / `12,80 mm`, `0,45 mm` Nase in `4,45 mm` Kappe). **Später (V7):** `1,28 mm` testen. |
| **V6b** (`coupon-v6b-bolzen-straff.3mf`) | `1,44 mm` | Wie V6 | Straffer liegender Bolzen (`0,45 mm` Nase, `0,325 mm` Biss/Seite, `12,80 / 13,40 mm`) | Erstellt als Prototypen-Stand (2-Minuten-Bolzen-Test + V6 9-Klingen-Platten). | Basis für den ersten kompletten Funktions-Prototypen. |
| **V6b-Schraube** (`coupon-v6b-schraubverschluss-testset.3mf`) | `1,44 mm` | Wie V6 (`Ø 6,2 mm` Loch) | Liegende Hülsenschraube (`Ø 5,90 / 4,64 mm`, `M5,9 × 1,60`, `9,60 mm` Kopf) + `24Z`-Rastscheibe + **offene Durchgangsmutter** (`0,18 mm`) + Kopfkappe (`≥ 1,27 mm` Wand) | **Bestätigt:** Offene Durchgangsmutter + geriffelte Rastscheibe baut vollen Druck auf und sichert zuverlässig; äußerer Brim/Support war beim Entfernen störend. | **In Software (`v2_stencil_fan.py`, `halftone_studio.py`) & `print-profile.md` als Standard übernommen (`no_brim`, `0` Support).** |

---

## 2. Geplanter Mittelweg für die spätere Version (**V7 — `1,28 mm`**)

Vergleich der berechneten Kennwerte (9 Klingen mit verstärkter V6-Nut ohne Randkerbe, `R = 34/24 mm`, Anycubic PLA Schwarz):

| Parameter | V5 *(gebrochen, alte Nut)* | **V7 *(geplant, Mittelweg)*** | V6 *(aktueller Prototyp)* |
| :--- | :---: | :---: | :---: |
| **Klingendicke (`0,16 mm` Raster)** | `1,12 mm` *(7 Schichten)* | **`1,28 mm` *(8 Schichten)*** | `1,44 mm` *(9 Schichten)* |
| **Widerstandsmoment an Nut $W$** | `0,61 mm³` *(mit Randkerbe)* | **`1,53 mm³`** *(2,5× stabiler als V5)* | `1,94 mm³` *(3,2× stabiler als V5)* |
| **Seitenstege um die Nut (`R = 34 / 24 mm`)** | `1,1 / 1,8 mm` | **`2,81 / 3,27 mm`** | `2,81 / 3,27 mm` |
| **Geschätztes Gesamtgewicht (inkl. Bolzen/Kappen)** | ~`64 g` | **~`72 g`** | ~`81 g` |
| **Griffdicke geschlossen (9 Klingen)** | `10,08 mm` | **`11,52 mm`** | `12,96 mm` |
| **Passender Bolzen `stack_grip_mm`** | `10,40 mm` | **`11,40 mm`** *(Ratsche `11,40 / 12,00 mm`)* | `12,80 mm` *(Ratsche `12,80 / 13,40 mm`)* |

> **Status V7:** Rechnerisch vorbereitet, noch **nicht** gedruckt. Für den Wechsel später einfach in `v2_stencil_fan.py` `blade_thickness_mm = 1.28`, `interlock_pin_h_mm = 1.04` und `stack_grip_mm = 11.40` setzen und zuerst einen 3-Klingen-Rahmen-Testdruck prüfen.
