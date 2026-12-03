"""Erzeugt den Wochenbericht als eigenständige HTML-Datei (ohne externe Abhängigkeiten)."""

from html import escape

from .auswertung import Vergleich, prozent_aenderung
from .zeitraum import Zeitraum

CSS = """
body{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:0;background:#f4f7f9;color:#1b2a38}
header{background:#0b3954;color:#fff;padding:24px 32px}
header h1{margin:0 0 4px;font-size:22px} header p{margin:0;opacity:.8}
main{max-width:920px;margin:0 auto;padding:24px 32px}
.kacheln{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:28px}
.kachel{background:#fff;border-radius:8px;padding:14px 16px;border-top:4px solid #088f8f}
.kachel .wert{font-size:26px;font-weight:600} .kachel .name{font-size:13px;color:#5b6b78}
.plus{color:#0a7d4f} .minus{color:#b3261e} .neutral{color:#5b6b78}
h2{font-size:17px;color:#0b3954;margin:28px 0 8px}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;font-size:14px}
th{background:#e3eef2;text-align:left;padding:8px 10px;font-weight:600}
td{padding:7px 10px;border-top:1px solid #edf1f3} td.zahl,th.zahl{text-align:right}
.hinweis{font-size:13px;color:#5b6b78;margin:4px 0 0}
footer{font-size:12px;color:#8696a2;text-align:center;padding:24px}
"""


def _aenderung(neu: float, alt: float, besser_wenn_kleiner: bool = False, einheit: str = "%") -> str:
    if besser_wenn_kleiner:
        diff = round(alt - neu, 1)
        if diff == 0:
            return '<span class="neutral">±0</span>'
        klasse = "plus" if diff > 0 else "minus"
        return f'<span class="{klasse}">{"▲" if diff > 0 else "▼"} {_de(abs(diff))} Plätze</span>'
    if neu == 0 and alt == 0:
        return '<span class="neutral">±0</span>'
    p = prozent_aenderung(neu, alt)
    if p is None:
        return '<span class="neutral">neu</span>'
    if p == 0:
        return '<span class="neutral">±0 %</span>'
    klasse = "plus" if p > 0 else "minus"
    return f'<span class="{klasse}">{"+" if p > 0 else ""}{_de(p)} {einheit}</span>'


def _kachel(name: str, wert: str, aenderung: str) -> str:
    return f'<div class="kachel"><div class="name">{name}</div><div class="wert">{wert}</div>{aenderung}</div>'


def _diff(zahl: int | float | None, suffix: str = "") -> str:
    if zahl is None:
        return '<span class="neutral">–</span>'
    if zahl == 0:
        return '<span class="neutral">±0</span>'
    klasse = "plus" if zahl > 0 else "minus"
    return f'<span class="{klasse}">{"+" if zahl > 0 else ""}{_de(zahl)}{suffix}</span>'


def _zahl(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def _de(x: float) -> str:
    """Kommazahl deutsch formatieren: 2.5 -> 2,5"""
    return str(x).replace(".", ",")


def html_erzeugen(
    website: str,
    aktuell_zeitraum: Zeitraum,
    vorher_zeitraum: Zeitraum,
    v: Vergleich,
    seiten: list[dict] | None = None,
) -> str:
    a, b = v.aktuell, v.vorher
    teile = [
        f"<!DOCTYPE html><html lang='de'><head><meta charset='utf-8'><title>SEO-Report {escape(website)}</title>",
        f"<style>{CSS}</style></head><body>",
        f"<header><h1>SEO-Wochenbericht · {escape(website)}</h1>",
        f"<p>{aktuell_zeitraum.text()} im Vergleich zu {vorher_zeitraum.text()}</p></header><main>",
        '<div class="kacheln">',
        _kachel("Klicks aus Google", _zahl(a.klicks), _aenderung(a.klicks, b.klicks)),
        _kachel("Impressionen", _zahl(a.impressionen), _aenderung(a.impressionen, b.impressionen)),
        _kachel("Klickrate", f"{_de(a.ctr)} %", _aenderung(a.ctr, b.ctr)),
        _kachel("Ø Position", _de(a.position), _aenderung(a.position, b.position, besser_wenn_kleiner=True)),
        "</div>",
    ]
    if a.impressionen == 0 and b.impressionen == 0:
        teile.append("<p class='hinweis'>Noch keine Daten aus der Search Console. Nach der Einrichtung "
                     "dauert es einige Tage, bis Google Zahlen liefert.</p>")
    teile += [
        "<h2>Top-Suchbegriffe</h2>",
        "<table><tr><th>Suchbegriff</th><th class='zahl'>Klicks</th><th class='zahl'>vs. Vorwoche</th>"
        "<th class='zahl'>Position</th><th class='zahl'>Plätze</th></tr>",
    ]
    for x in v.top:
        teile.append(
            f"<tr><td>{escape(x.suchbegriff)}</td><td class='zahl'>{x.klicks}</td>"
            f"<td class='zahl'>{_diff(x.klicks_diff)}</td><td class='zahl'>{_de(x.position) if x.position is not None else '–'}</td>"
            f"<td class='zahl'>{_diff(x.positions_diff)}</td></tr>"
        )
    teile.append("</table>")

    if v.chancen:
        teile.append("<h2>Chancen: auf Seite 2 bei Google</h2><table><tr><th>Suchbegriff</th>"
                     "<th class='zahl'>Impressionen</th><th class='zahl'>Position</th></tr>")
        for z in v.chancen:
            teile.append(f"<tr><td>{escape(z['suchbegriff'])}</td><td class='zahl'>{_zahl(z['impressionen'])}</td>"
                         f"<td class='zahl'>{_de(z['position'])}</td></tr>")
        teile.append("</table><p class='hinweis'>Diese Begriffe werden oft gesucht, du stehst aber auf Platz 11–20. "
                     "Ein passender Abschnitt auf der Website kann sie auf Seite 1 bringen.</p>")

    if v.gewinner or v.verlierer:
        teile.append("<h2>Größte Veränderungen</h2><table><tr><th>Suchbegriff</th>"
                     "<th class='zahl'>Klicks vorher → jetzt</th><th class='zahl'>Änderung</th></tr>")
        for x in v.gewinner + v.verlierer:
            teile.append(f"<tr><td>{escape(x.suchbegriff)}</td><td class='zahl'>{x.klicks_vorher} → {x.klicks}</td>"
                         f"<td class='zahl'>{_diff(x.klicks_diff)}</td></tr>")
        teile.append("</table>")

    if v.neu:
        teile.append(f"<h2>Neu bei Google gefunden ({len(v.neu)})</h2><p>"
                     + ", ".join(escape(n) for n in v.neu[:15]) + "</p>")

    if seiten:
        teile.append("<h2>Meistbesuchte Einstiegsseiten (Google Analytics)</h2><table><tr><th>Seite</th>"
                     "<th class='zahl'>Sitzungen</th><th class='zahl'>Nutzer</th></tr>")
        for s in seiten:
            teile.append(f"<tr><td>{escape(s['seite'])}</td><td class='zahl'>{s['sitzungen']}</td>"
                         f"<td class='zahl'>{s['nutzer']}</td></tr>")
        teile.append("</table>")

    quellen = "Google Search Console, Google Analytics 4" if seiten else "Google Search Console"
    teile.append(f"</main><footer>Automatisch erstellt mit detailing-seo-report · Daten: {quellen}</footer></body></html>")
    return "\n".join(teile)
