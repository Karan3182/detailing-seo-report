"""Datenabruf aus Google Search Console und Google Analytics 4.

Anmeldung mit einem Google-Dienstkonto (Service Account). Das Dienstkonto muss in der
Search Console als Nutzer und in GA4 als Betrachter eingetragen sein.
"""

from .zeitraum import Zeitraum

SCOPES = [
    "https://www.googleapis.com/auth/webmasters.readonly",
    "https://www.googleapis.com/auth/analytics.readonly",
]


def anmelden(schluesseldatei: str):
    from google.oauth2 import service_account

    return service_account.Credentials.from_service_account_file(schluesseldatei, scopes=SCOPES)


def suchbegriffe_holen(credentials, property_url: str, zeitraum: Zeitraum, limit: int = 250) -> list[dict]:
    """Klicks, Impressionen und Position je Suchbegriff aus der Search Console."""
    from googleapiclient.discovery import build

    dienst = build("searchconsole", "v1", credentials=credentials, cache_discovery=False)
    antwort = (
        dienst.searchanalytics()
        .query(
            siteUrl=property_url,
            body={
                "startDate": zeitraum.start.isoformat(),
                "endDate": zeitraum.ende.isoformat(),
                "dimensions": ["query"],
                "rowLimit": limit,
            },
        )
        .execute()
    )
    return [
        {
            "suchbegriff": zeile["keys"][0],
            "klicks": int(zeile["clicks"]),
            "impressionen": int(zeile["impressions"]),
            "position": round(zeile["position"], 1),
        }
        for zeile in antwort.get("rows", [])
    ]


def seiten_holen(credentials, ga4_property_id: str, zeitraum: Zeitraum, limit: int = 10) -> list[dict]:
    """Sitzungen und Nutzer je Einstiegsseite aus Google Analytics 4."""
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    from google.analytics.data_v1beta.types import (
        DateRange,
        Dimension,
        Metric,
        OrderBy,
        RunReportRequest,
    )

    client = BetaAnalyticsDataClient(credentials=credentials)
    antwort = client.run_report(
        RunReportRequest(
            property=f"properties/{ga4_property_id}",
            dimensions=[Dimension(name="landingPage")],
            metrics=[Metric(name="sessions"), Metric(name="activeUsers")],
            date_ranges=[DateRange(start_date=zeitraum.start.isoformat(), end_date=zeitraum.ende.isoformat())],
            order_bys=[OrderBy(metric=OrderBy.MetricOrderBy(metric_name="sessions"), desc=True)],
            limit=limit,
        )
    )
    return [
        {
            "seite": zeile.dimension_values[0].value,
            "sitzungen": int(zeile.metric_values[0].value),
            "nutzer": int(zeile.metric_values[1].value),
        }
        for zeile in antwort.rows
    ]
