"""Vergleicht zwei Wochen und findet, was sich verändert hat. Reine Rechenlogik, ohne API."""

from dataclasses import dataclass, field


@dataclass
class Kennzahlen:
    klicks: int
    impressionen: int
    ctr: float  # Klickrate in Prozent
    position: float  # nach Impressionen gewichteter Durchschnitt


@dataclass
class Veraenderung:
    suchbegriff: str
    klicks: int
    klicks_vorher: int
    position: float | None
    position_vorher: float | None

    @property
    def klicks_diff(self) -> int:
        return self.klicks - self.klicks_vorher

    @property
    def positions_diff(self) -> float | None:
        """Positiv = besser geworden (kleinere Position ist besser)."""
        if self.position is None or self.position_vorher is None:
            return None
        return round(self.position_vorher - self.position, 1)


@dataclass
class Vergleich:
    aktuell: Kennzahlen
    vorher: Kennzahlen
    top: list[Veraenderung]
    gewinner: list[Veraenderung]
    verlierer: list[Veraenderung]
    neu: list[str] = field(default_factory=list)
    chancen: list[dict] = field(default_factory=list)


def kennzahlen(zeilen: list[dict]) -> Kennzahlen:
    klicks = sum(z["klicks"] for z in zeilen)
    impressionen = sum(z["impressionen"] for z in zeilen)
    ctr = round(klicks / impressionen * 100, 1) if impressionen else 0.0
    position = (
        round(sum(z["position"] * z["impressionen"] for z in zeilen) / impressionen, 1) if impressionen else 0.0
    )
    return Kennzahlen(klicks, impressionen, ctr, position)


def prozent_aenderung(neu: float, alt: float) -> float | None:
    if alt == 0:
        return None
    return round((neu - alt) / alt * 100, 1)


def vergleichen(aktuell: list[dict], vorher: list[dict], anzahl: int = 10) -> Vergleich:
    alt = {z["suchbegriff"]: z for z in vorher}
    neu = {z["suchbegriff"]: z for z in aktuell}

    veraenderungen = []
    for begriff in neu.keys() | alt.keys():
        a, v = neu.get(begriff), alt.get(begriff)
        veraenderungen.append(
            Veraenderung(
                suchbegriff=begriff,
                klicks=a["klicks"] if a else 0,
                klicks_vorher=v["klicks"] if v else 0,
                position=a["position"] if a else None,
                position_vorher=v["position"] if v else None,
            )
        )

    top = sorted((x for x in veraenderungen if x.klicks > 0), key=lambda x: (-x.klicks, x.suchbegriff))[:anzahl]
    gewinner = sorted((x for x in veraenderungen if x.klicks_diff > 0), key=lambda x: -x.klicks_diff)[:5]
    verlierer = sorted((x for x in veraenderungen if x.klicks_diff < 0), key=lambda x: x.klicks_diff)[:5]
    neue = sorted(b for b in neu if b not in alt)

    # Chancen: oft gesehen, aber auf Seite 2 (Position 11–20) -> mit SEO auf Seite 1 bringen
    chancen = sorted(
        (z for z in aktuell if 10 < z["position"] <= 20),
        key=lambda z: -z["impressionen"],
    )[:5]

    return Vergleich(kennzahlen(aktuell), kennzahlen(vorher), top, gewinner, verlierer, neue, chancen)
