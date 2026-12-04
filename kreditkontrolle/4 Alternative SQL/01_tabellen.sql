-- Kreditkontrolle Neubau (Bauanleitung 2026-12-04): eigenes Schema kk, der alte MVP-Stand in public bleibt unberührt.
-- Spaltennamen wie die Record-Type-Felder (camelCase).
CREATE SCHEMA IF NOT EXISTS kk;
SET search_path = kk;

-- Stammdaten (per Skript gepflegt, keine Oberfläche)
CREATE TABLE kk_dokumenttyp ("dokumenttypId" serial PRIMARY KEY, code varchar(10) UNIQUE NOT NULL, name varchar(100) NOT NULL, reihenfolge integer, aktiv boolean DEFAULT true);
CREATE TABLE kk_feld ("feldId" serial PRIMARY KEY, "dokumenttypId" integer NOT NULL REFERENCES kk_dokumenttyp, code varchar(50) UNIQUE NOT NULL, abschnitt varchar(100), label varchar(255) NOT NULL, typ varchar(10) NOT NULL, pflicht boolean DEFAULT true, "minWert" double precision, "maxWert" double precision, reihenfolge integer, aktiv boolean DEFAULT true);
CREATE TABLE kk_abgleich ("abgleichId" serial PRIMARY KEY, code varchar(10) UNIQUE NOT NULL, merkmal varchar(255) NOT NULL, vergleichsart varchar(10) NOT NULL, toleranz double precision, reihenfolge integer, aktiv boolean DEFAULT true);
CREATE TABLE kk_abgleichfeld ("abgleichFeldId" serial PRIMARY KEY, "abgleichId" integer NOT NULL REFERENCES kk_abgleich, "feldId" integer NOT NULL REFERENCES kk_feld, reihenfolge integer);
CREATE TABLE kk_fachregel ("fachRegelId" serial PRIMARY KEY, code varchar(10) UNIQUE NOT NULL, bezeichnung varchar(255) NOT NULL, beschreibung varchar(1000), parameter varchar(255), reihenfolge integer, aktiv boolean DEFAULT true);

-- Prüfdaten (entstehen bei jedem Prüflauf)
CREATE TABLE kk_prueflauf ("prueflaufId" serial PRIMARY KEY, antragsnummer varchar(50), kreditnehmer varchar(255), status varchar(20) NOT NULL, "anzahlAbweichungen" integer, "anzahlZuPruefen" integer, "gestartetVon" varchar(255), "gestartetAm" timestamptz DEFAULT now(), "abgeschlossenVon" varchar(255), "abgeschlossenAm" timestamptz);
CREATE TABLE kk_dokument ("dokumentId" serial PRIMARY KEY, "prueflaufId" integer NOT NULL REFERENCES kk_prueflauf, "dokumenttypId" integer NOT NULL REFERENCES kk_dokumenttyp, datei integer, dateiname varchar(255), "hochgeladenAm" timestamptz DEFAULT now());
CREATE TABLE kk_wert ("wertId" serial PRIMARY KEY, "prueflaufId" integer NOT NULL REFERENCES kk_prueflauf, "feldId" integer NOT NULL REFERENCES kk_feld, wert varchar(4000), lesesicherheit double precision, herkunft varchar(20));
CREATE TABLE kk_ergebnis ("ergebnisId" serial PRIMARY KEY, "prueflaufId" integer NOT NULL REFERENCES kk_prueflauf, ebene integer NOT NULL, "bezugCode" varchar(50), pruefung varchar(255), werte varchar(4000), status varchar(20) NOT NULL, grund varchar(1000), rang integer, bewertung varchar(30), kommentar varchar(1000), "bewertetVon" varchar(255), "bewertetAm" timestamptz);
