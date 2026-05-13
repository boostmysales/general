"""Pull performance insights and print a daily report."""

from datetime import date, timedelta
from tabulate import tabulate
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adsinsights import AdsInsights


INSIGHT_FIELDS = [
    AdsInsights.Field.campaign_name,
    AdsInsights.Field.adset_name,
    AdsInsights.Field.ad_name,
    AdsInsights.Field.impressions,
    AdsInsights.Field.reach,
    AdsInsights.Field.clicks,
    AdsInsights.Field.ctr,
    AdsInsights.Field.cpc,
    AdsInsights.Field.spend,
    AdsInsights.Field.actions,
    AdsInsights.Field.action_values,
    AdsInsights.Field.roas,
    AdsInsights.Field.frequency,
]


def _extract_action(actions: list, action_type: str) -> float:
    for a in (actions or []):
        if a.get("action_type") == action_type:
            return float(a.get("value", 0))
    return 0.0


def _extract_roas(action_values: list) -> float:
    for a in (action_values or []):
        if a.get("action_type") == "omni_purchase":
            return float(a.get("value", 0))
    return 0.0


def daily_report(account: AdAccount, days_back: int = 1, level: str = "ad") -> None:
    """Fetch and print a performance report for the last N days."""
    today = date.today()
    since = (today - timedelta(days=days_back)).isoformat()
    until = today.isoformat()

    params = {
        "time_range": {"since": since, "until": until},
        "level": level,
        "limit": 500,
    }

    print(f"\n{'='*70}")
    print(f"  META ADS PERFORMANCE REPORT")
    print(f"  Zeitraum: {since} – {until}  |  Level: {level.upper()}")
    print(f"{'='*70}\n")

    insights = account.get_insights(fields=INSIGHT_FIELDS, params=params)

    if not insights:
        print("Keine Daten im gewählten Zeitraum gefunden.")
        return

    rows = []
    total_spend = 0.0
    total_impressions = 0
    total_clicks = 0
    total_conversions = 0.0
    total_revenue = 0.0

    for row in insights:
        spend = float(row.get("spend", 0))
        impressions = int(row.get("impressions", 0))
        clicks = int(row.get("clicks", 0))
        ctr = float(row.get("ctr", 0))
        cpc = float(row.get("cpc", 0))
        reach = int(row.get("reach", 0))
        freq = float(row.get("frequency", 0))
        actions = row.get("actions", [])
        action_values = row.get("action_values", [])

        conversions = _extract_action(actions, "omni_purchase")
        revenue = _extract_roas(action_values)
        roas = revenue / spend if spend > 0 else 0.0

        total_spend += spend
        total_impressions += impressions
        total_clicks += clicks
        total_conversions += conversions
        total_revenue += revenue

        name = row.get("ad_name") or row.get("adset_name") or row.get("campaign_name", "–")

        rows.append([
            name[:40],
            f"{impressions:,}",
            f"{reach:,}",
            f"{clicks:,}",
            f"{ctr:.2f}%",
            f"€{cpc:.2f}",
            f"€{spend:.2f}",
            f"{conversions:.0f}",
            f"€{revenue:.2f}",
            f"{roas:.2f}x",
        ])

    headers = ["Name", "Impressionen", "Reichweite", "Klicks", "CTR", "CPC", "Spend", "Conv.", "Revenue", "ROAS"]
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))

    avg_roas = total_revenue / total_spend if total_spend > 0 else 0.0
    avg_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0.0

    print(f"\n{'─'*70}")
    print(f"  ZUSAMMENFASSUNG")
    print(f"{'─'*70}")
    summary = [
        ["Gesamt Spend", f"€{total_spend:.2f}"],
        ["Gesamt Impressionen", f"{total_impressions:,}"],
        ["Gesamt Klicks", f"{total_clicks:,}"],
        ["Ø CTR", f"{avg_ctr:.2f}%"],
        ["Gesamt Conversions", f"{total_conversions:.0f}"],
        ["Gesamt Revenue", f"€{total_revenue:.2f}"],
        ["Gesamt ROAS", f"{avg_roas:.2f}x"],
    ]
    print(tabulate(summary, tablefmt="plain"))
    print()


def campaign_summary(account: AdAccount, days_back: int = 7) -> None:
    """High-level campaign-level report for the last N days."""
    daily_report(account, days_back=days_back, level="campaign")
