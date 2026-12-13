"""Demo-PDFs zur Kreditkontrolle erzeugen (nur erfundene Daten, Wasserzeichen MUSTER).

Erzeugt vier PDFs, je eines pro aktivem Dokumenttyp:
  Demo Finanzierungsantrag mit Bewilligung.pdf, Demo Abstattungskreditvertrag.pdf,
  Demo Preisblatt.pdf, Demo ESIS-Merkblatt.pdf

Braucht nur Python 3 und Google Chrome oder Microsoft Edge, keine weiteren Pakete.
Aufruf (Windows):  python demo_pdfs.py
Aufruf (Mac):      python3 demo_pdfs.py
Die PDFs landen im Unterordner Demo-PDFs neben diesem Skript. Anderer Ordner: python demo_pdfs.py <Ordner>
Kein Browser gefunden: Umgebungsvariable CHROME auf den Pfad zu chrome.exe bzw. msedge.exe setzen.
Werte ändern (z. B. für einen Fall mit Abweichung): in der Liste F die Spalte demowert anpassen und neu erzeugen.
Gezielte Abweichungen für die Vorführung (Stand 2026-12-13): Name im Kreditvertrag (Hueber statt Huber), Platzhalter-Punkte
im Kreditvertrag, Auflage aus dem Antrag fehlt im Vertrag und in der ESIS, „Unterschrift geprüft“ leer, Kontoführungsentgelt
in der ESIS 48 € statt 45 € wie im Preisblatt. Alles andere passt zusammen.
Die Codes (DOK-0011 usw.) sind dieselben wie in OKKP_Feld.
"""

import html
import os
import shutil
import subprocess
import sys
from pathlib import Path

import types

# ---------- Felder mit erfundenen Werten ----------

IBAN = "AT61 1904 3002 3457 3201"  # veröffentlichte Beispiel-IBAN (kein echtes Konto), Prüfziffer gültig

# Dokumenttypen: code, name
DOKUMENTE = [
    ("FA", "Finanzierungsantrag mit Bewilligung"),
    ("AKV", "Abstattungskreditvertrag"),
    ("SMS", "Sicherheitenansicht SMS"),  # seit 2026-12-10 inaktiv, kein Demo-PDF mehr
    ("PB", "Preisblatt"),
    ("ESIS", "ESIS-Merkblatt"),
]

# Felder: dok, code, abschnitt, label, typ, pflicht, demowert, lesesicherheit
F = [
    ("FA", "DOK-0001", "Obligo", "Gesamtobligo vor Finanzierung", "BETRAG", True, "€ 0,00", 0.97),
    ("FA", "DOK-0002", "Obligo", "Gesamtobligo nach Finanzierung", "BETRAG", True, "€ 285.000,00", 0.96),
    ("FA", "DOK-0005", "Obligo", "Blankoanteil vor Finanzierung", "BETRAG", True, "€ 0,00", 0.95),
    ("FA", "DOK-0006", "Obligo", "Blankoanteil nach Finanzierung", "BETRAG", True, "€ 5.000,00", 0.94),
    ("FA", "DOK-0010", "Bewilligungsvermerk", "Kreditart", "TEXT", True, "RLB Wohnfinanzierung fix/variabel", 0.95),
    ("FA", "DOK-0011", "Bewilligungsvermerk", "Bewilligter Kreditbetrag", "BETRAG", True, "€ 280.000,00", 0.98),
    ("FA", "DOK-0012", "Bewilligungsvermerk", "Kredit-IBAN", "IBAN", True, IBAN, 0.97),
    ("FA", "DOK-0013", "Bewilligungsvermerk", "Bewilliger", "TEXT", True, "Mag. Anna Berger", 0.93),
    ("FA", "DOK-0014", "Bewilligungsvermerk", "Bewilligungsdatum", "DATUM", True, "18.11.2026", 0.96),
    ("FA", "DOK-0015", "Kreditnehmer", "Name", "TEXT", True, "Maximilian Huber", 0.98),
    ("FA", "DOK-0016", "Kreditnehmer", "Straße/Hausnummer", "TEXT", True, "Musterstraße 12", 0.95),
    ("FA", "DOK-0017", "Kreditnehmer", "PLZ/Ort", "TEXT", True, "4020 Linz", 0.97),
    ("FA", "DOK-0019", "Kreditnehmer", "Kundennummer", "TEXT", True, "40.118.275", 0.96),
    ("FA", "DOK-0020", "Kreditnehmer", "Branche", "TEXT", True, "Angestellte(r)", 0.92),
    ("FA", "DOK-0021", "Kreditnehmer", "Familienstand/Rechtsform", "TEXT", True, "verheiratet", 0.94),
    ("FA", "DOK-0022", "Kreditnehmer", "Geburtsdatum/Gründungsdatum", "DATUM", True, "03.05.1984", 0.97),
    ("FA", "DOK-0023", "Finanzierungsvorhaben", "IBAN (Konto)", "IBAN", True, IBAN, 0.96),
    ("FA", "DOK-0024", "Finanzierungsvorhaben", "Kreditart", "TEXT", True, "Einmalkredit beurkundet", 0.94),
    ("FA", "DOK-0025", "Finanzierungsvorhaben", "Kreditsparte", "TEXT", True, "Wohnbau Neukredit", 0.95),
    ("FA", "DOK-0026", "Finanzierungsvorhaben", "Gesamtrahmen", "BETRAG", True, "€ 280.000,00", 0.97),
    ("FA", "DOK-0027", "Rahmen", "Betrag", "BETRAG", True, "€ 280.000,00", 0.97),
    ("FA", "DOK-0028", "Rahmen", "Befristet bis", "DATUM", True, "31.12.2051", 0.95),
    ("FA", "DOK-0029", "Rahmen", "Unbefristet bis auf weiteres", "TEXT", False, "", 0.99),
    ("FA", "DOK-0032", "Zinssatz", "Vertragszinssatz", "PROZENT", True, "3,80 %", 0.96),
    ("FA", "DOK-0033", "Zinssatz", "Leitindex", "TEXT", True, "3-Monats-EURIBOR", 0.95),
    ("FA", "DOK-0034", "Zinssatz", "Marge/Aufschlag", "TEXT", True, "+ 1,00 %-Punkte", 0.93),
    ("FA", "DOK-0035", "Zinssatz", "Rundung", "TEXT", True, "kfm. Rundung auf 0,01 %-Punkte", 0.92),
    ("FA", "DOK-0036", "Zinsanpassung", "Rhythmus", "TEXT", True, "vierteljährlich zum Ultimo", 0.93),
    ("FA", "DOK-0037", "Zinsanpassung", "Erstmals am", "DATUM", True, "01.01.2037", 0.94),
    ("FA", "DOK-0038", "Zinsanpassung", "Gültig von/bis", "TEXT", True, "fix bis 31.12.2036, variabel ab 01.01.2037", 0.91),
    ("FA", "DOK-0039", "Entgelte", "Kontoführungsgebühr", "BETRAG", True, "€ 48,00", 0.95),
    ("FA", "DOK-0040", "Entgelte", "Weitere Entgelte", "TEXT", True, "Bearbeitungsentgelt € 2.800,00; Archivierungsentgelt € 40,00", 0.9),
    ("FA", "DOK-0041", "Abstattung", "Ratenanzahl", "ZAHL", True, "300", 0.97),
    ("FA", "DOK-0042", "Abstattung", "Ratenhöhe", "BETRAG", True, "€ 1.447,20", 0.96),
    ("FA", "DOK-0043", "Abstattung", "Ratenbeginn", "DATUM", True, "31.01.2027", 0.95),
    ("FA", "DOK-0044", "Abstattung", "Rhythmus", "TEXT", True, "monatlich", 0.97),
    ("FA", "DOK-0045", "Abstattung", "Zinsbedingung", "TEXT", True, "dekursiv, 30/360", 0.91),
    ("FA", "DOK-0046", "Finanzierungsvorhaben", "Verwendungszweck", "TEXT", True, "Kauf Eigentumswohnung", 0.94),
    ("FA", "DOK-0047", "Sicherheiten", "Sicherheitenbetrag", "BETRAG", True, "€ 336.000,00", 0.96),
    ("FA", "DOK-0048", "Sicherheiten", "Sicherheitsart", "TEXT", True, "Höchstbetragshypothek", 0.95),
    ("FA", "DOK-0049", "Sicherheiten", "Sicherheitenbeschreibung und Detailangaben", "TEXT", True, "Höchstbetragshypothek € 336.000,00, EZ 999, KG 99999 Musterdorf, 1. Rang", 0.88),
    ("FA", "DOK-0182", "Ergänzungen", "VERA-H-Daten (GIK, EM, FF, Nutzung)", "TEXT", False, "GIK € 350.000 | EM € 70.000 | FF € 280.000 | Nutzung Eigennutzung", 0.9),
    ("FA", "DOK-0183", "Ergänzungen", "ESG-Daten", "TEXT", False, "", 0.99),
    ("FA", "DOK-0184", "Ergänzungen", "Auflagen", "TEXT", False, "Nachweis Gebäudeversicherung vor Auszahlung", 0.92),

    ("AKV", "DOK-0050", "Konto und Vertragsparteien", "Kredit-IBAN", "IBAN", True, IBAN, 0.97),
    ("AKV", "DOK-0051", "Konto und Vertragsparteien", "Kreditnehmer: Name", "TEXT", True, "Maximilian Hueber", 0.9),
    ("AKV", "DOK-0052", "Konto und Vertragsparteien", "Kreditnehmer: Geburtsdatum", "DATUM", True, "03.05.1984", 0.96),
    ("AKV", "DOK-0053", "Konto und Vertragsparteien", "Kreditnehmer: Adresse", "TEXT", True, "Musterstraße 12, 4020 Linz", 0.95),
    ("AKV", "DOK-0054", "Konto und Vertragsparteien", "Kreditgeber: Name", "TEXT", True, "Raiffeisenlandesbank Oberösterreich Aktiengesellschaft", 0.98),
    ("AKV", "DOK-0055", "Konto und Vertragsparteien", "Kreditgeber: Adresse", "TEXT", True, "Europaplatz 1a, 4020 Linz", 0.97),
    ("AKV", "DOK-0057", "Kredit und Konditionen", "Gesamtkreditbetrag", "BETRAG", True, "€ 277.160,00", 0.95),
    ("AKV", "DOK-0058", "Kredit und Konditionen", "Laufzeit bis", "DATUM", True, "31.12.2051", 0.96),
    ("AKV", "DOK-0059", "Kredit und Konditionen", "Sollzinssatz", "PROZENT", True, "3,80 %", 0.97),
    ("AKV", "DOK-0060", "Kredit und Konditionen", "Zinsanpassungsregel inkl. Marge, Rhythmus und Rundung", "TEXT", True, "ab 01.01.2037: 3-Monats-EURIBOR + 1,00 %-Punkte, vierteljährlich, Rundung auf 0,01 %-Punkte", 0.89),
    ("AKV", "DOK-0061", "Kredit und Konditionen", "Verzugszinssatz", "PROZENT", True, "5,00 %", 0.95),
    ("AKV", "DOK-0180", "Kredit und Konditionen", "Einmal ausnutzbarer Kredit (vor Kosten)", "BETRAG", True, "€ 280.000,00", 0.97),
    ("AKV", "DOK-0181", "Kredit und Konditionen", "Verbleibender Gesamtkreditbetrag nach Kosten", "BETRAG", True, "€ 277.160,00", 0.94),
    ("AKV", "DOK-0185", "Kredit und Konditionen", "Abschlusstermine", "TEXT", True, "31.3., 30.6., 30.9. und 31.12.", 0.93),
    ("AKV", "DOK-0062", "Abstattung", "Ratenanzahl", "ZAHL", True, "300", 0.97),
    ("AKV", "DOK-0063", "Abstattung", "Ratenhöhe", "BETRAG", True, "€ 1.447,20", 0.96),
    ("AKV", "DOK-0064", "Abstattung", "Ratenbeginn", "DATUM", True, "31.01.2027", 0.95),
    ("AKV", "DOK-0186", "Abstattung", "Anlaufzinsen", "TEXT", False, "bis 31.12.2026 gesondert verrechnet", 0.9),
    ("AKV", "DOK-0187", "Abstattung", "Inanspruchnahme", "TEXT", True, "Überweisung nach Bestellung aller vereinbarten Sicherheiten", 0.92),
    ("AKV", "DOK-0065", "Gesamtbetrag und Effektivzins", "Zu zahlender Gesamtbetrag", "BETRAG", True, "€ 437.000,00", 0.94),
    ("AKV", "DOK-0066", "Gesamtbetrag und Effektivzins", "Effektiver Jahreszins", "PROZENT", True, "3,93 %", 0.95),
    ("AKV", "DOK-0067", "Gesamtbetrag und Effektivzins", "Maximale Tageszinsen", "BETRAG", True, "€ 29,56", 0.93),
    ("AKV", "DOK-0068", "Sicherheiten", "Sicherheitenbetrag", "BETRAG", True, "€ 336.000,00", 0.96),
    ("AKV", "DOK-0069", "Sicherheiten", "Sicherheitsart", "TEXT", True, "Höchstbetragshypothek", 0.95),
    ("AKV", "DOK-0070", "Sicherheiten", "Sicherheitenbeschreibung und Detailangaben", "TEXT", True, "Höchstbetragshypothek € 336.000,00, EZ 999, KG 99999 Musterdorf, 1. Rang", 0.87),
    ("AKV", "DOK-0071", "Sicherheiten", "Vereinbarte Versicherung", "TEXT", True, "Gebäudeversicherung (Feuer/Elementarschaden), vinkuliert", 0.91),
    ("AKV", "DOK-0177", "Pfandobjekt", "Katastralgemeinde laut Vertrag", "TEXT", True, "99999 Musterdorf", 0.94),
    ("AKV", "DOK-0178", "Pfandobjekt", "Einlagezahl laut Vertrag", "TEXT", True, "999", 0.93),
    ("AKV", "DOK-0179", "Pfandobjekt", "Miteigentumsanteil laut Vertrag", "TEXT", True, "88/2410 Anteile", 0.86),
    ("AKV", "DOK-0072", "Rechtliches", "Gerichtsstand", "TEXT", True, "BG Linz", 0.95),
    ("AKV", "DOK-0073", "Rechtliches", "Vertragsort", "TEXT", True, "Linz", 0.97),
    ("AKV", "DOK-0074", "Rechtliches", "Vertragsdatum", "DATUM", True, "25.11.2026", 0.96),
    ("AKV", "DOK-0192", "Rechtliches", "Bezirksgericht", "TEXT", True, "BG Linz", 0.94),
    ("AKV", "DOK-0191", "Rechtliches", "KSchG-Passus (§ 25a)", "TEXT", False, "Informationsurkunde gemäß § 25a KSchG ausgehändigt", 0.9),
    ("AKV", "DOK-0193", "Rechtliches", "Auflagen (Passus laut Kreditantrag)", "TEXT", False, "", 0.98),
    ("AKV", "DOK-0190", "Vertragstext", "Offene Platzhalter-Punkte", "TEXT", False, "Mitteilungen erfolgen per ......", 0.84),
    ("AKV", "DOK-0188", "Unterschrift", "Personen am Unterschriftenblock: je Person Name / Rolle / Geburtsdatum, Personen durch Strichpunkt getrennt (Geburtsdatum leer, wenn dort keins steht)", "TEXT", True, "Maximilian Hueber / Kreditnehmer / 03.05.1984; A. Berger / für die Bank /", 0.92),
    ("AKV", "DOK-0189", "Unterschrift", "Richtigkeit der Unterschrift geprüft (Bestätigt vom)", "TEXT", True, "", 0.95),

    ("SMS", "SMS-0001", "Vertragsdaten", "Vertragskategorie", "TEXT", True, "Grundbücherl. Sicherstellung", 0.98),
    ("SMS", "SMS-0002", "Vertragsdaten", "Vertragsart", "TEXT", True, "Höchstbetragshypothek", 0.98),
    ("SMS", "SMS-0003", "Vertragsdaten", "Ausprägung", "TEXT", True, "Verbücherung", 0.97),
    ("SMS", "SMS-0004", "Vertragsdaten", "Pfandrechtshöhe", "BETRAG", True, "€ 330.000,00", 0.62),
    ("SMS", "SMS-0005", "Vertragsdaten", "Währung", "TEXT", True, "EUR", 0.99),
    ("SMS", "SMS-0006", "Vertragsdaten", "Variante", "TEXT", True, "Standard", 0.95),
    ("SMS", "SMS-0007", "Vertragsdaten", "Deckelung beurk. Rahmen", "TEXT", True, "Nein", 0.97),
    ("SMS", "SMS-0008", "Vertragsdaten", "Negative Verpflichtungserklärung", "TEXT", True, "Nein", 0.97),
    ("SMS", "SMS-0009", "Vertragsdaten", "BLZ", "TEXT", True, "34000", 0.99),
    ("SMS", "SMS-0010", "Vertragsdaten", "Einlösung", "TEXT", False, "", 0.99),
    ("SMS", "SMS-0024", "Zusätzliche Vertragsinformation", "Vertragsstatus", "TEXT", True, "Bewilligt", 0.98),
    ("SMS", "SMS-0025", "Zusätzliche Vertragsinformation", "Land Vertragsrecht", "TEXT", True, "Österreich", 0.99),
    ("SMS", "SMS-0027", "Zusätzliche Vertragsinformation", "Datum Urkunde", "DATUM", True, "25.11.2026", 0.96),
    ("SMS", "SMS-0028", "Zusätzliche Vertragsinformation", "Rechtliche Durchsetzbarkeit", "TEXT", True, "Standardvertrag", 0.96),
    ("SMS", "SMS-0029", "Zusätzliche Vertragsinformation", "Gültig von", "DATUM", True, "25.11.2026", 0.96),
    ("SMS", "SMS-0030", "Zusätzliche Vertragsinformation", "Gültig bis", "DATUM", True, "31.12.2051", 0.95),
    ("SMS", "SMS-0031", "Zusätzliche Vertragsinformation", "Referent", "TEXT", True, "Mag. Anna Berger", 0.94),
    ("SMS", "SMS-0032", "Zusätzliche Vertragsinformation", "Ausweis Saldenmitteilung", "TEXT", True, "Ja", 0.97),
    ("SMS", "SMS-0033", "Zusätzliche Vertragsinformation", "Eigenmittelrelevant", "TEXT", True, "Ja", 0.97),
    ("SMS", "SMS-0034", "Zusätzliche Vertragsinformation", "Unabhängig von der Bonität des Schuldners", "TEXT", True, "Ja", 0.96),
    ("SMS", "SMS-0036", "Zusätzliche Vertragsinformation", "Bemerkung", "TEXT", False, "", 0.99),
    ("PB", "DOK-0075", "Allgemein", "Erstellt am", "DATUM", True, "02.12.2026", 0.97),
    ("PB", "DOK-0076", "Allgemein", "Erstellt von", "TEXT", True, "Mag. Anna Berger", 0.95),
    ("PB", "DOK-0077", "Allgemein", "Kreditnehmer", "TEXT", True, "Maximilian Huber", 0.97),
    ("PB", "DOK-0078", "Allgemein", "Kredit-IBAN", "IBAN", True, IBAN, 0.96),
    ("PB", "DOK-0079", "Allgemein", "Kreditbetrag", "BETRAG", True, "€ 280.000,00", 0.97),
    ("PB", "DOK-0080", "Entgelte", "Entgelte: Bezeichnung (mehrere, mit Strichpunkt getrennt)", "TEXT", True, "Kontoführungsentgelt; Bearbeitungsentgelt; Schätzgebühr", 0.93),
    ("PB", "DOK-0081", "Entgelte", "Entgelte: Prozentsatz (mehrere, mit Strichpunkt getrennt)", "TEXT", False, "", 0.9),
    ("PB", "DOK-0082", "Entgelte", "Entgelte: Betrag (mehrere, mit Strichpunkt getrennt)", "TEXT", True, "€ 45,00; € 350,00; € 400,00", 0.94),
    ("PB", "DOK-0083", "Entgelte", "Entgelte: Rhythmus (mehrere, mit Strichpunkt getrennt)", "TEXT", True, "vierteljährlich; einmalig; einmalig", 0.94),
    ("PB", "DOK-0084", "Entgelte", "Entgelte: Bankentgelt Ja oder Nein (mehrere, mit Strichpunkt getrennt)", "TEXT", True, "Ja; Ja; Nein", 0.92),
    ("ESIS", "DOK-0107", "Gültigkeit", "Erstellt am", "DATUM", True, "02.12.2026", 0.97),
    ("ESIS", "DOK-0108", "Gültigkeit", "Gültig bis", "DATUM", True, "16.12.2026", 0.97),
    ("ESIS", "DOK-0109", "Allgemein", "Kreditnehmer", "TEXT", True, "Maximilian Huber", 0.97),
    ("ESIS", "DOK-0110", "Kreditgeber", "Name und Firmenbuchnummer", "TEXT", True, "Raiffeisenlandesbank Oberösterreich Aktiengesellschaft", 0.95),
    ("ESIS", "DOK-0111", "Kreditgeber", "Adresse", "TEXT", True, "Europaplatz 1a, 4020 Linz", 0.95),
    ("ESIS", "DOK-0112", "Kreditgeber", "Telefon", "TEXT", True, "+43 1 000 0000", 0.95),
    ("ESIS", "DOK-0113", "Kreditgeber", "E-Mail", "TEXT", True, "kredit@bank.example", 0.95),
    ("ESIS", "DOK-0114", "Kreditgeber", "Kontaktperson", "TEXT", True, "Mag. Anna Berger", 0.95),
    ("ESIS", "DOK-0115", "Kredit", "Kreditbetrag und Währung", "TEXT", True, "€ 280.000,00 (EUR)", 0.95),
    ("ESIS", "DOK-0116", "Kredit", "Laufzeit", "TEXT", True, "25 Jahre", 0.96),
    ("ESIS", "DOK-0117", "Kredit", "Kreditart", "TEXT", True, "RLB Wohnfinanzierung fix/variabel", 0.94),
    ("ESIS", "DOK-0118", "Kredit", "Sicherheitenart", "TEXT", True, "Höchstbetragshypothek", 0.94),
    ("ESIS", "DOK-0119", "Konditionen und Kosten", "Sollzinssatz", "TEXT", True, "3,80 % p.a. fix für 10 Jahre, danach 3-Monats-EURIBOR plus 1,25 Prozentpunkte", 0.92),
    ("ESIS", "DOK-0120", "Konditionen und Kosten", "Effektiver Jahreszins", "PROZENT", True, "3,93 %", 0.95),
    ("ESIS", "DOK-0121", "Konditionen und Kosten", "Gesamtkreditkosten", "BETRAG", True, "€ 157.000,00", 0.95),
    ("ESIS", "DOK-0122", "Konditionen und Kosten", "Zurückzuzahlender Gesamtbetrag", "BETRAG", True, "€ 437.000,00", 0.95),
    ("ESIS", "DOK-0125", "Auszahlung und Auflagen", "Auflagen während der Kreditlaufzeit", "TEXT", True, "Gebäudeversicherung vinkuliert zugunsten des Kreditgebers", 0.91),
    ("ESIS", "DOK-0126", "Rechte und Stellen", "Rücktrittsrecht", "TEXT", True, "14 Tage ab Vertragsabschluss", 0.93),
    ("ESIS", "DOK-0195", "Konditionen und Kosten", "Keine Platzhalter-Punkte vorhanden (Ja oder Nein)", "TEXT", True, "Ja", 0.9),
    ("ESIS", "DOK-0196", "Bewertung", "Schätzwert", "BETRAG", True, "€ 420.000,00", 0.94),
    ("ESIS", "DOK-0197", "Kosten", "Entgelte (wie im Preisblatt)", "TEXT", True, "Kontoführungsentgelt € 48,00 vierteljährlich; Bearbeitungsentgelt € 350,00 einmalig; Schätzgebühr € 400,00 einmalig", 0.92),
]

r = types.SimpleNamespace(F=F, DOKUMENTE=DOKUMENTE, IBAN=IBAN)



def browser_finden():
    kandidaten = [
        os.environ.get("CHROME", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ] + [shutil.which(n) or "" for n in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge")]
    for k in kandidaten:
        if k and os.path.isfile(k):
            return k
    sys.exit("Kein Chrome oder Edge gefunden. Pfad angeben, z. B.: CHROME=/pfad/zu/chrome python3 demo_dokumente.py")


CHROME = None
W = {f[1]: f[6] for f in r.F}


def v(code, leer="&nbsp;"):
    t = W[code]
    return html.escape(t) if t else leer


MUSTER = "MUSTER | Demodokument mit erfundenen Daten | kein echter Kunde"

CSS = """
@page { size: A4; margin: 14mm 16mm 14mm 16mm; }
body { padding-bottom: 8mm; }
* { box-sizing: border-box; }
body { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 9.6pt; color: #1d1d1b; margin: 0; }
.kopf { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #1d1d1b; padding-bottom: 6px; margin-bottom: 10px; }
.bank { font-size: 11pt; font-weight: 700; letter-spacing: .2px; }
.bank small { display: block; font-weight: 400; font-size: 8pt; color: #555; }
.titel { font-size: 15pt; font-weight: 700; margin: 4px 0 2px; }
.sub { color: #555; font-size: 8.5pt; }
.meta { text-align: right; font-size: 8.5pt; color: #333; }
h2 { font-size: 10pt; margin: 12px 0 4px; padding: 3px 6px; background: #ececec; border-left: 3px solid #1d1d1b; }
table.f { width: 100%; border-collapse: collapse; }
table.f td { border: 1px solid #bdbdbd; padding: 4px 6px; vertical-align: top; }
table.f td.l { width: 34%; color: #444; font-size: 8.5pt; background: #fafafa; }
table.f td.w { font-family: 'Courier New', monospace; font-size: 9.4pt; }
.zwei { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.vermerk { border: 1.5px solid #1d1d1b; padding: 8px 10px; margin-top: 10px; }
.unterschrift { display: flex; gap: 24px; margin-top: 22px; }
.unterschrift div { flex: 1; border-top: 1px solid #1d1d1b; padding-top: 3px; font-size: 8pt; color: #444; }
.sig { font-family: 'Snell Roundhand', 'Brush Script MT', cursive; font-size: 16pt; height: 22px; }
p { margin: 4px 0 6px; line-height: 1.42; text-align: justify; }
.par { font-weight: 700; }
.fuss { position: fixed; bottom: 0; left: 0; right: 0; font-size: 7.5pt; color: #888; display: flex; justify-content: space-between; }
.wm { position: fixed; top: 42%; left: 8%; font-size: 64pt; color: rgba(0,0,0,.045); transform: rotate(-28deg); font-weight: 700; }
.kreuz { display: inline-block; width: 10px; height: 10px; border: 1px solid #1d1d1b; margin-right: 4px; text-align: center; line-height: 9px; font-size: 8pt; }
"""


def seite(titel, koerper, nr):
    return f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{titel}</title><style>{CSS}</style></head>
<body><div class="wm">MUSTER</div>{koerper}
<div class="fuss"><span>{MUSTER}</span><span>{nr}</span></div></body></html>"""


def tabelle(codes):
    zeilen = "".join(
        f'<tr><td class="l">{html.escape(next(f[3] for f in r.F if f[1] == c))}</td><td class="w">{v(c)}</td></tr>'
        for c in codes)
    return f'<table class="f">{zeilen}</table>'


def kopf(titel, sub, meta):
    return f"""<div class="kopf"><div><div class="bank">{v('DOK-0054')}<small>{v('DOK-0055')}</small></div>
<div class="titel">{titel}</div><div class="sub">{sub}</div></div><div class="meta">{meta}</div></div>"""


def finanzierungsantrag():
    k = kopf("Finanzierungsantrag mit Bewilligung", "Privatkunden | Wohnbaufinanzierung",
             f"Kundennummer {v('DOK-0019')}<br>Antrag vom 12.11.2026<br>Formular FA-PK 07/2026")
    b = k
    b += "<h2>1 | Kreditnehmer</h2>" + tabelle(["DOK-0015", "DOK-0016", "DOK-0017", "DOK-0019", "DOK-0020", "DOK-0021", "DOK-0022"])
    b += "<h2>2 | Finanzierungsvorhaben</h2>" + tabelle(["DOK-0046", "DOK-0024", "DOK-0025", "DOK-0026", "DOK-0023"])
    b += "<div class='zwei'><div><h2>3 | Rahmen</h2>" + tabelle(["DOK-0027", "DOK-0028", "DOK-0029"])
    b += "</div><div><h2>4 | Obligo</h2>" + tabelle(["DOK-0001", "DOK-0002", "DOK-0005", "DOK-0006"]) + "</div></div>"
    b += "<h2>5 | Zinssatz und Zinsanpassung</h2>" + tabelle(["DOK-0032", "DOK-0033", "DOK-0034", "DOK-0035", "DOK-0036", "DOK-0037", "DOK-0038"])
    b += "<div class='zwei'><div><h2>6 | Abstattung</h2>" + tabelle(["DOK-0041", "DOK-0042", "DOK-0043", "DOK-0044", "DOK-0045"])
    b += "</div><div><h2>7 | Entgelte</h2>" + tabelle(["DOK-0039", "DOK-0040"]) + "</div></div>"
    b += "<h2>8 | Sicherheiten</h2>" + tabelle(["DOK-0047", "DOK-0048", "DOK-0049"])
    b += "<h2>9 | Ergänzungen</h2>" + tabelle(["DOK-0182", "DOK-0183", "DOK-0184"])
    b += f"""<div class="vermerk"><b>Bewilligungsvermerk</b>
<table class="f" style="margin-top:6px">
<tr><td class="l">Kreditart</td><td class="w">{v('DOK-0010')}</td></tr>
<tr><td class="l">Bewilligter Kreditbetrag</td><td class="w">{v('DOK-0011')}</td></tr>
<tr><td class="l">Kredit-IBAN</td><td class="w">{v('DOK-0012')}</td></tr>
<tr><td class="l">Bewilliger</td><td class="w">{v('DOK-0013')}</td></tr>
<tr><td class="l">Bewilligungsdatum</td><td class="w">{v('DOK-0014')}</td></tr></table>
<div class="unterschrift"><div><div class="sig">A. Berger</div>Unterschrift Bewilliger</div><div><div class="sig"></div>Unterschrift Zweitvotum (falls erforderlich)</div></div></div>"""
    return seite("Finanzierungsantrag mit Bewilligung", b, "Finanzierungsantrag mit Bewilligung")


def kreditvertrag():
    k = kopf("Abstattungskreditvertrag", "Verbraucherkreditvertrag nach VKrG | Wohnimmobilienkredit",
             f"Kredit-IBAN<br>{v('DOK-0050')}")
    b = k
    b += f"""<h2>Vertragsparteien</h2>
<p><span class="par">Kreditgeber:</span> {v('DOK-0054')}, {v('DOK-0055')} (im Folgenden „Bank“).</p>
<p><span class="par">Kreditnehmer:</span> {v('DOK-0051')}, geboren am {v('DOK-0052')}, wohnhaft {v('DOK-0053')} (im Folgenden „Kreditnehmer“).</p>
<h2>§ 1 Kredit</h2>
<p>Die Bank gewährt dem Kreditnehmer einen einmal ausnutzbaren Kredit in Höhe von <b>{v('DOK-0180')}</b> (vor Kosten).
Nach Abzug der einmaligen Kosten verbleibt ein Gesamtkreditbetrag von <b>{v('DOK-0181')}</b>; der Gesamtkreditbetrag im Sinne des VKrG beträgt {v('DOK-0057')}.
Die Laufzeit endet am <b>{v('DOK-0058')}</b>. Die Inanspruchnahme erfolgt durch {v('DOK-0187')}.</p>
<h2>§ 2 Zinsen</h2>
<p>Der Sollzinssatz beträgt bei Vertragsabschluss <b>{v('DOK-0059')}</b> p.a. Zinsanpassung: {v('DOK-0060')}.
Für Zahlungsverzug werden Verzugszinsen von {v('DOK-0061')} p.a. über dem jeweiligen Sollzinssatz verrechnet.
Abschlusstermine: {v('DOK-0185')}</p>
<h2>§ 3 Rückzahlung</h2>
<p>Der Kredit ist in <b>{v('DOK-0062')}</b> monatlichen Pauschalraten zu je <b>{v('DOK-0063')}</b> zurückzuzahlen, erstmals am <b>{v('DOK-0064')}</b>.
Anlaufzinsen werden {v('DOK-0186')}.</p>
<h2>§ 4 Gesamtbetrag und effektiver Jahreszins</h2>
<table class="f">
<tr><td class="l">Vom Kreditnehmer zu zahlender Gesamtbetrag</td><td class="w">{v('DOK-0065')}</td></tr>
<tr><td class="l">Effektiver Jahreszins</td><td class="w">{v('DOK-0066')}</td></tr>
<tr><td class="l">Maximale Tageszinsen bei vorzeitiger Rückzahlung</td><td class="w">{v('DOK-0067')}</td></tr></table>
<h2>§ 5 Sicherheiten</h2>
<p>Zur Sicherstellung aller Forderungen der Bank aus diesem Vertrag wird bestellt: <b>{v('DOK-0069')}</b> im Betrag von <b>{v('DOK-0068')}</b>
({v('DOK-0070')}). Pfandobjekt: KG {v('DOK-0177')}, EZ {v('DOK-0178')}, {v('DOK-0179')}.
Der Kreditnehmer verpflichtet sich zum Abschluss und Aufrechterhalten folgender Versicherung: {v('DOK-0071')}.</p>
<h2>§ 6 Sonstige Bestimmungen</h2>
<p>{v('DOK-0190')} Ergänzend gelten die Allgemeinen Geschäftsbedingungen der Bank in der jeweils gültigen Fassung.</p>
<p><span class="kreuz">X</span>{v('DOK-0191')}.</p>
<p>Gerichtsstand: {v('DOK-0072')}. Zuständiges Bezirksgericht für das Pfandobjekt: {v('DOK-0192')}.</p>
<p>{v('DOK-0073')}, am {v('DOK-0074')}</p>
<div class="unterschrift">
<div><div class="sig">M. Hueber</div>Kreditnehmer: {v('DOK-0051')}, geb. {v('DOK-0052')}</div>
<div><div class="sig">A. Berger</div>für die Bank</div></div>
<div class="unterschrift"><div>Richtigkeit der Unterschrift geprüft | Bestätigt vom: {v('DOK-0189', '______________________')}</div></div>"""
    return seite("Abstattungskreditvertrag", b, "Abstattungskreditvertrag")


SMS_CSS = """
@page { size: A4 landscape; margin: 10mm; }
body { font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; font-size: 9pt; color: #222; margin: 0; background: #fff; }
.fenster { border: 1px solid #8a8a8a; width: 1060px; }
.leiste { background: #2f4f6f; color: #fff; padding: 5px 10px; font-size: 9.5pt; display: flex; justify-content: space-between; }
.menue { background: #e9eef3; border-bottom: 1px solid #b8c3ce; padding: 4px 10px; font-size: 8.5pt; color: #333; }
.menue span { margin-right: 16px; }
.inhalt { padding: 10px; display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
fieldset { border: 1px solid #b8c3ce; padding: 6px 8px; margin: 0; }
legend { font-weight: 600; color: #2f4f6f; padding: 0 4px; }
.z { display: grid; grid-template-columns: 210px 1fr; align-items: center; margin: 3px 0; }
.z label { color: #444; }
.z div { border: 1px solid #a9b4bf; background: #fbfcfd; padding: 2px 5px; min-height: 18px; font-family: Consolas, 'Courier New', monospace; }
.status { background: #e9eef3; border-top: 1px solid #b8c3ce; padding: 3px 10px; font-size: 8pt; color: #555; display: flex; justify-content: space-between; }
"""


def sms():
    def feld(c):
        lab = next(f[3] for f in r.F if f[1] == c)
        return f'<div class="z"><label>{html.escape(lab)}</label><div>{v(c)}</div></div>'
    links = "".join(feld(f[1]) for f in r.F if f[0] == "SMS" and f[2] == "Vertragsdaten")
    rechts = "".join(feld(f[1]) for f in r.F if f[0] == "SMS" and f[2] != "Vertragsdaten")
    b = f"""<div class="fenster"><div class="leiste"><span>SMS Sicherheitenmanagement | Sicherheitenvertrag anzeigen</span><span>{MUSTER}</span></div>
<div class="menue"><span>Vertrag</span><span>Bearbeiten</span><span>Objekte</span><span>Haftungen</span><span>Historie</span><span>Hilfe</span></div>
<div class="menue">Kunde {v('DOK-0019')} | {v('DOK-0015')} | Vertragsnummer SV-2026-118204</div>
<div class="inhalt"><fieldset><legend>Vertragsdaten</legend>{links}</fieldset>
<fieldset><legend>Zusätzliche Vertragsinformation</legend>{rechts}</fieldset></div>
<div class="status"><span>Bereit</span><span>Mandant 34000 | Benutzer DEMO</span></div></div>"""
    return f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Sicherheitenansicht SMS</title><style>{SMS_CSS}</style></head><body>{b}</body></html>"""


def preisblatt():
    k = kopf("Preisblatt", "Entgelte und Kosten zum Kredit", f"Erstellt am {v('DOK-0075')}<br>Erstellt von {v('DOK-0076')}")
    b = k + "<h2>1 | Kredit</h2>" + tabelle(["DOK-0077", "DOK-0078", "DOK-0079"])
    bez = [x.strip() for x in W["DOK-0080"].split(";")]
    pro = [x.strip() for x in W["DOK-0081"].split(";")] if W["DOK-0081"] else []
    bet = [x.strip() for x in W["DOK-0082"].split(";")]
    rhy = [x.strip() for x in W["DOK-0083"].split(";")]
    ban = [x.strip() for x in W["DOK-0084"].split(";")]
    def z(liste, i):
        return html.escape(liste[i]) if i < len(liste) and liste[i] else "&nbsp;"
    zeilen = "".join(f'<tr><td class="w">{z(bez, i)}</td><td class="w">{z(pro, i)}</td><td class="w">{z(bet, i)}</td>'
                     f'<td class="w">{z(rhy, i)}</td><td class="w">{z(ban, i)}</td></tr>' for i in range(len(bez)))
    b += ('<h2>2 | Entgelte</h2><table class="f"><tr><td class="l">Bezeichnung</td><td class="l">Prozentsatz</td>'
          '<td class="l">Betrag</td><td class="l">Rhythmus</td><td class="l">Bankentgelt</td></tr>' + zeilen + "</table>")
    return seite("Preisblatt", b, "Preisblatt")


def esis():
    k = kopf("ESIS-Merkblatt", "Europäisches Standardisiertes Merkblatt | Wohnimmobilienkredit",
             f"Erstellt am {v('DOK-0107')}<br>Gültig bis {v('DOK-0108')}")
    b = k + "<h2>1 | Kreditnehmer</h2>" + tabelle(["DOK-0109"])
    b += "<h2>2 | Kreditgeber</h2>" + tabelle(["DOK-0110", "DOK-0111", "DOK-0112", "DOK-0113", "DOK-0114"])
    b += "<h2>3 | Hauptmerkmale des Kredits</h2>" + tabelle(["DOK-0115", "DOK-0116", "DOK-0117", "DOK-0118"])
    b += "<h2>4 | Zinssatz und Kosten</h2>" + tabelle(["DOK-0119", "DOK-0120", "DOK-0121", "DOK-0122", "DOK-0197"])
    b += "<h2>5 | Bewertung</h2>" + tabelle(["DOK-0196"])
    b += "<h2>6 | Auszahlung und Auflagen</h2>" + tabelle(["DOK-0125"])
    b += "<h2>7 | Rechte</h2>" + tabelle(["DOK-0126"])
    b += "<h2>8 | Vollständigkeit</h2>" + tabelle(["DOK-0195"])
    return seite("ESIS-Merkblatt", b, "ESIS-Merkblatt")


def chrome(args):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--hide-scrollbars", *args],
                   check=True, capture_output=True)


def main(ziel):
    global CHROME
    CHROME = browser_finden()
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    html_dir = ziel / "_html"
    html_dir.mkdir(exist_ok=True)
    dokumente = {
        "Demo Finanzierungsantrag mit Bewilligung": finanzierungsantrag(),
        "Demo Abstattungskreditvertrag": kreditvertrag(),
        "Demo Preisblatt": preisblatt(),
        "Demo ESIS-Merkblatt": esis(),
    }
    for name, inhalt in dokumente.items():
        h = html_dir / f"{name}.html"
        h.write_text(inhalt, encoding="utf-8")
        chrome([f"--print-to-pdf={ziel / (name + '.pdf')}", h.as_uri()])
    print("\n".join(sorted(p.name for p in ziel.iterdir())))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "Demo-PDFs")
