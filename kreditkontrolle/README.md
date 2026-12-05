# Kreditkontrolle Pilot: Code zum Nachbau in Appian

Gehört zur Bauanleitung „Bauanleitung Pilot Kreditkontrolle“. Den Code immer aus diesen Dateien kopieren.

| Ordner | Inhalt | Kapitel |
|---|---|---|
| `1 Einrichtung` | Interface KK_Einrichtung, spielt die Stammdaten per Knopfdruck ein | 4 |
| `2 Expression Rules` | 23 Rules, nummeriert in Bau-Reihenfolge | 5 und 6 |
| `3 Interface` | Interface KK_Kreditkontrolle | 7 |
| `expression_rules.csv` | Alle 23 Rules mit Beschreibung, Rule Inputs in Reihenfolge, Code-Datei und Voraussetzung, zum Anlegen in einem Rutsch | 5 und 6 |
| `record_types_felder.csv` | 9 Record Types (from scratch) mit allen 69 Feldern, Typ, Länge und Primärschlüssel, in Anlege-Reihenfolge | 3 |
| `record_types_beziehungen.csv` | 16 Beziehungen; die mit vom_code_benoetigt = ja braucht der Code zwingend | 3 |
| `tests_expression_rules.txt` | 28 Tests für die Rules 01 bis 18, je Input ein Wert pro Zeile zum Kopieren | 5 |
| `4 Alternative SQL` | Tabellen und Stammdaten als SQL, nur mit Datenbankzugriff | Anhang D |

Nur Struktur (Feldcodes, Bezeichnungen, Regeltexte), keine Kundendaten.

„Array“ bei einem Rule Input heißt: Häkchen Array (Liste) setzen. Die Reihenfolge der Inputs muss stimmen, weil einige Rules ohne Parameternamen aufgerufen werden.
