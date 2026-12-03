"""Startpunkt: Daten holen, Wochen vergleichen, Bericht speichern.

Aufruf:
    python -m seo_report.main            # echte Daten aus Google
    python -m seo_report.main --demo     # Beispieldaten, ohne Google-Zugang
"""

import argparse
import os
import sys
import webbrowser
from datetime import date
from pathlib import Path

from .auswertung import vergleichen
from .bericht import html_erzeugen
from .zeitraum import vergleichswochen

PROJEKT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description="SEO-Wochenbericht erzeugen")
    parser.add_argument("--demo", action="store_true", help="Beispieldaten statt Google verwenden")
    parser.add_argument("--stichtag", help="Datum JJJJ-MM-TT (Standard: heute)")
    parser.add_argument("--nicht-oeffnen", action="store_true", help="Bericht nicht im Browser öffnen")
    args = parser.parse_args()

    stichtag = date.fromisoformat(args.stichtag) if args.stichtag else date.today()
    aktuell_zr, vorher_zr = vergleichswochen(stichtag)

    if args.demo:
        from . import demo

        website = "detailing-ds.de (Demo)"
        aktuell, vorher, seiten = demo.AKTUELL, demo.VORHER, demo.SEITEN
    else:
        from dotenv import load_dotenv

        from . import quellen

        load_dotenv(PROJEKT / ".env")
        try:
            schluessel = os.environ["GOOGLE_SCHLUESSELDATEI"]
            property_url = os.environ["SEARCH_CONSOLE_PROPERTY"]
        except KeyError as fehlt:
            sys.exit(f"In der Datei .env fehlt {fehlt}. Vorlage: .env.example")
        ga4_id = os.environ.get("GA4_PROPERTY_ID", "").strip()

        credentials = quellen.anmelden(str(PROJEKT / schluessel))
        website = property_url.removeprefix("sc-domain:").removeprefix("https://").rstrip("/")
        aktuell = quellen.suchbegriffe_holen(credentials, property_url, aktuell_zr)
        vorher = quellen.suchbegriffe_holen(credentials, property_url, vorher_zr)
        seiten = quellen.seiten_holen(credentials, ga4_id, aktuell_zr) if ga4_id else None

    vergleich = vergleichen(aktuell, vorher)
    html = html_erzeugen(website, aktuell_zr, vorher_zr, vergleich, seiten)

    ordner = PROJEKT / "berichte"
    ordner.mkdir(exist_ok=True)
    datei = ordner / f"seo-report_{aktuell_zr.ende.isoformat()}{'_demo' if args.demo else ''}.html"
    datei.write_text(html, encoding="utf-8")

    a, b = vergleich.aktuell, vergleich.vorher
    print(f"Zeitraum: {aktuell_zr.text()} (Vorwoche: {vorher_zr.text()})")
    print(f"Klicks: {a.klicks} (Vorwoche {b.klicks}) | Impressionen: {a.impressionen} | "
          f"Klickrate: {a.ctr} % | Ø Position: {a.position}")
    print(f"Bericht gespeichert: {datei.relative_to(PROJEKT)}")

    if not args.nicht_oeffnen:
        webbrowser.open(datei.as_uri())


if __name__ == "__main__":
    main()
