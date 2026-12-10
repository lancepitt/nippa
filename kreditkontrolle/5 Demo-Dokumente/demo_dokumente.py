"""Demo-Dokumente zur Kreditkontrolle (erfundene Daten) aus felder.F erzeugen.

Ausgabe: HTML je Dokument, daraus PDF per headless Chrome.
Aufruf: python3 demo_dokumente.py [Zielordner]   (ohne Angabe: Ordner "Demo-PDFs" neben diesem Skript)
Braucht nur Python 3 und Google Chrome oder Microsoft Edge (Mac, Windows oder Linux), keine weiteren Pakete.
Die Werte kommen ausschließlich aus felder.F.
"""
import html
import os
import shutil
import subprocess
import sys
from pathlib import Path

import felder as r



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
