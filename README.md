# Kreditkontrolle im Kreditprozess (Präfix OKKP): Übertrag nach Appian, Schritt für Schritt

Hier liegt immer nur der **aktuelle Schritt**. Ist er erledigt, wird er durch den nächsten ersetzt.

**Aktueller Schritt: `schritt.txt`**

Demo-PDFs für Tests (nur erfundene Daten): `demo_pdfs.py` herunterladen und mit `python demo_pdfs.py` ausführen.
Braucht nur Python 3 und Chrome oder Edge. Die vier PDFs landen im Unterordner `Demo-PDFs`.

Arbeitsweise:
- Kopiert wird nur in eine Richtung: von hier nach Appian, nie zurück.
- Objekte werden immer komplett ersetzt, nie stückweise geändert. Der Code hier ist der gültige Stand.
- Nach jedem Schritt kommt ein Prüfpunkt. Erst wenn er passt, gibt es den nächsten Schritt.

Der vollständige frühere Stand (alle Objekte, Aufträge, Tests, Demo-Dokumente) liegt unter dem Tag
`archiv-2026-12-10-vollstand`.

Nur Struktur (Feldcodes, Bezeichnungen, Regeltexte), keine Kundendaten.
