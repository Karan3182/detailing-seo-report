import unittest
from datetime import date

from seo_report.auswertung import kennzahlen, prozent_aenderung, vergleichen
from seo_report.bericht import html_erzeugen
from seo_report.zeitraum import vergleichswochen

A = [
    {"suchbegriff": "autoaufbereitung", "klicks": 10, "impressionen": 100, "position": 2.0},
    {"suchbegriff": "politur", "klicks": 2, "impressionen": 300, "position": 15.0},
]
B = [
    {"suchbegriff": "autoaufbereitung", "klicks": 6, "impressionen": 100, "position": 3.0},
    {"suchbegriff": "alter begriff", "klicks": 4, "impressionen": 50, "position": 8.0},
]


class ZeitraumTests(unittest.TestCase):
    def test_wochen_schliessen_lueckenlos_an(self):
        aktuell, vorher = vergleichswochen(date(2026, 12, 10))
        self.assertEqual(aktuell.ende, date(2026, 12, 7))  # 3 Tage Verzögerung
        self.assertEqual(aktuell.start, date(2026, 12, 1))
        self.assertEqual(vorher.ende, date(2026, 11, 30))
        self.assertEqual(vorher.start, date(2026, 11, 24))


class AuswertungTests(unittest.TestCase):
    def test_kennzahlen(self):
        k = kennzahlen(A)
        self.assertEqual(k.klicks, 12)
        self.assertEqual(k.impressionen, 400)
        self.assertEqual(k.ctr, 3.0)
        # gewichtet: (2*100 + 15*300) / 400 = 11.75
        self.assertEqual(k.position, 11.8)

    def test_leere_daten(self):
        k = kennzahlen([])
        self.assertEqual((k.klicks, k.ctr, k.position), (0, 0.0, 0.0))

    def test_prozent_aenderung(self):
        self.assertEqual(prozent_aenderung(15, 10), 50.0)
        self.assertIsNone(prozent_aenderung(5, 0))

    def test_gewinner_verlierer_neu(self):
        v = vergleichen(A, B)
        self.assertEqual(v.gewinner[0].suchbegriff, "autoaufbereitung")
        self.assertEqual(v.gewinner[0].klicks_diff, 4)
        self.assertEqual(v.verlierer[0].suchbegriff, "alter begriff")
        self.assertEqual(v.neu, ["politur"])

    def test_position_besser_ist_positiv(self):
        v = vergleichen(A, B)
        auto = next(x for x in v.top if x.suchbegriff == "autoaufbereitung")
        self.assertEqual(auto.positions_diff, 1.0)

    def test_chancen_nur_seite_zwei(self):
        v = vergleichen(A, B)
        self.assertEqual([c["suchbegriff"] for c in v.chancen], ["politur"])


class BerichtTests(unittest.TestCase):
    def test_html_maskiert_sonderzeichen(self):
        daten = [{"suchbegriff": "<script>", "klicks": 1, "impressionen": 10, "position": 1.0}]
        aktuell, vorher = vergleichswochen(date(2026, 12, 10))
        html = html_erzeugen("test.de", aktuell, vorher, vergleichen(daten, []))
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


if __name__ == "__main__":
    unittest.main()
