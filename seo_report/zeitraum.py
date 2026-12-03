"""Berechnet die beiden Vergleichswochen.

Die Search Console liefert Daten mit etwa 2–3 Tagen Verzögerung. Deshalb endet die
aktuelle Woche drei Tage vor dem Stichtag.
"""

from dataclasses import dataclass
from datetime import date, timedelta

VERZOEGERUNG_TAGE = 3


@dataclass(frozen=True)
class Zeitraum:
    start: date
    ende: date  # einschließlich

    def text(self) -> str:
        return f"{self.start:%d.%m.} – {self.ende:%d.%m.%Y}"


def vergleichswochen(stichtag: date, tage: int = 7) -> tuple[Zeitraum, Zeitraum]:
    ende = stichtag - timedelta(days=VERZOEGERUNG_TAGE)
    aktuell = Zeitraum(ende - timedelta(days=tage - 1), ende)
    vorher_ende = aktuell.start - timedelta(days=1)
    vorher = Zeitraum(vorher_ende - timedelta(days=tage - 1), vorher_ende)
    return aktuell, vorher
