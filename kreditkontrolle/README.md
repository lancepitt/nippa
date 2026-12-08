# Kreditkontrolle im Kreditprozess (Präfix OKKP): Code zum Nachbau in Appian

**Aktueller Auftrag an den Appian-Assistenten: `assistent_aktuell.txt`** (wird bei jedem neuen Schritt ersetzt).

Gehört zur Bauanleitung „Bauanleitung Pilot Kreditkontrolle“. Den Code immer aus diesen Dateien kopieren. Alle Objekte heißen OKKP_… (Rules, Record Types, Constants); die Bauanleitung nennt noch das alte Präfix KK.

| Ordner | Inhalt | Kapitel |
|---|---|---|
| `1 Einrichtung` | Interface OKKP_Einrichtung, spielt die Stammdaten per Knopfdruck ein | 4 |
| `2 Expression Rules` | 23 Rules, nummeriert in Bau-Reihenfolge | 5 und 6 |
| `3 Interface` | Interface OKKP_Kreditkontrolle | 7 |
| `5 Demo-Dokumente` | Python-Skript, das die drei Demo-PDFs (erfundene Daten) zum Testen des Auslesens erzeugt, siehe LIESMICH.txt | Test |
| `expression_rules.csv` | Alle 23 Rules mit Beschreibung, Rule Inputs in Reihenfolge, Code-Datei und Voraussetzung, zum Anlegen in einem Rutsch | 5 und 6 |
| `record_types_felder.csv` | 9 Record Types (from scratch) mit allen 69 Feldern, Typ (Text bis 255, Long Text darüber), Länge und Primärschlüssel, in Anlege-Reihenfolge | 3 |
| `assistent_record_types.txt` | Fertige Aufträge an den Appian-Assistenten mit allen Feldern direkt im Text (ohne CSV): je Record Type einer, zuletzt die Beziehungen | 3 |
| `assistent_objekte_mit_record_types.txt` | Aufträge an den Assistenten für die Rules 20 bis 22 und die beiden Interfaces, Code direkt im Text, Record-Type-Verweise löst der Assistent auf | 4 bis 7 |
| `assistent_verweise_reparieren.txt` | Auftrag an den Assistenten, wenn eingefügter Code „Domain recordType cannot be used as constructor“ meldet | 4 bis 7 |
| `assistent_einrichtung_schritte.txt` | OKKP_Einrichtung in 6 kleinen Aufträgen an den Assistenten aufbauen, mit Prüfung nach jedem Schritt | 4 |
| `assistent_kreditkontrolle_teile.txt` | Interface OKKP_Kreditkontrolle in 10 Teilaufträgen an den Assistenten, Speichern ohne verschachtelte Beziehungen | 7 |
| `assistent_ai_skill.txt` | Auslesen über Appian AI Skill und Prozessmodell statt Azure (6 Schritte), Rules 24 und 25 | 8 |
| `record_types_beziehungen.csv` | 16 Beziehungen; die mit vom_code_benoetigt = ja braucht der Code zwingend | 3 |
| `tests_expression_rules.txt` | 28 Tests für die Rules 01 bis 18, je Input ein Wert pro Zeile zum Kopieren | 5 |
| `4 Alternative SQL` | Tabellen und Stammdaten als SQL, nur mit Datenbankzugriff | Anhang D |

Nur Struktur (Feldcodes, Bezeichnungen, Regeltexte), keine Kundendaten.

„Array“ bei einem Rule Input heißt: Häkchen Array (Liste) setzen. Die Reihenfolge der Inputs muss stimmen, weil einige Rules ohne Parameternamen aufgerufen werden.
