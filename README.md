# SEO-Wochenbericht für detailing-ds.de

Python-Tool für meine Fahrzeugaufbereitung [DS Detailing](https://www.detailing-ds.de): Es holt jede Woche die Suchdaten aus der **Google Search Console** und die Besucherdaten aus **Google Analytics 4**, vergleicht sie mit der Vorwoche und erstellt daraus einen übersichtlichen HTML-Bericht.

**Warum:** Ich habe die Website und das Google-Unternehmensprofil selbst aufgebaut und per SEO optimiert. Statt mich jede Woche durch zwei Google-Oberflächen zu klicken, sehe ich mit einem Befehl, ob meine Änderungen wirken und wo die nächsten Chancen liegen.

![Beispielbericht mit Demo-Daten](docs/vorschau.png)

## Was der Bericht zeigt

- **Kennzahlen mit Vorwochenvergleich:** Klicks, Impressionen, Klickrate, durchschnittliche Position (nach Impressionen gewichtet)
- **Top-Suchbegriffe** mit Veränderung von Klicks und Position
- **Chancen:** Suchbegriffe mit vielen Impressionen auf Google-Seite 2 (Platz 11–20), bei denen sich Optimierung am meisten lohnt
- **Größte Gewinner und Verlierer** sowie **neu gefundene Suchbegriffe**
- **Meistbesuchte Einstiegsseiten** aus Google Analytics (optional)

## Aufbau

```
seo_report/
├── zeitraum.py    Vergleichswochen berechnen (Search Console hat ~3 Tage Verzögerung)
├── quellen.py     Datenabruf: Search Console API und GA4 Data API, Anmeldung per Dienstkonto
├── auswertung.py  Kennzahlen und Wochenvergleich (reine Logik, unabhängig von Google)
├── bericht.py     HTML-Bericht erzeugen
├── demo.py        Beispieldaten
└── main.py        Startpunkt
```

Abruf, Auswertung und Darstellung sind getrennt. So lässt sich die Auswertung ohne Google-Zugang testen.

## Technik

Python 3 · Google Search Console API · Google Analytics Data API (GA4) · Google-Dienstkonto (OAuth 2.0) · HTML/CSS · unittest

## Installation

```bash
git clone https://github.com/Karan3182/detailing-seo-report.git
cd detailing-seo-report
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Ausprobieren ohne Google-Zugang

```bash
python -m seo_report.main --demo
```

### Mit echten Daten

1. In der [Google Cloud Console](https://console.cloud.google.com/) ein Projekt anlegen und die **Google Search Console API** sowie die **Google Analytics Data API** aktivieren.
2. Ein **Dienstkonto** anlegen und dafür einen JSON-Schlüssel erstellen. Die Datei als `google-schluessel.json` in den Projektordner legen.
3. Die E-Mail-Adresse des Dienstkontos freigeben:
   - Search Console → Einstellungen → Nutzer und Berechtigungen → Nutzer hinzufügen (Berechtigung „Eingeschränkt“ reicht)
   - Google Analytics → Verwaltung → Property-Zugriffsverwaltung → Rolle „Betrachter“
4. `.env.example` als `.env` kopieren und ausfüllen.
5. Starten:

```bash
python -m seo_report.main
```

Der Bericht landet im Ordner `berichte/` und öffnet sich im Browser. Schlüsseldatei und `.env` stehen in `.gitignore` und werden nie hochgeladen.

## Tests

```bash
python -m unittest discover -s tests -t .
```

## Status

In Entwicklung. Geplant: automatischer Start jeden Montag und Versand des Berichts per E-Mail.
