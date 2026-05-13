"""Campaign, ad set, and ad management – list, pause, enable, delete."""

from tabulate import tabulate
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.ad import Ad


# ── Campaigns ─────────────────────────────────────────────────────────────────

def list_campaigns(account: AdAccount) -> list[dict]:
    """Return all campaigns with id, name, status, objective."""
    fields = [
        Campaign.Field.id,
        Campaign.Field.name,
        Campaign.Field.status,
        Campaign.Field.effective_status,
        Campaign.Field.objective,
        Campaign.Field.daily_budget,
        Campaign.Field.lifetime_budget,
    ]
    campaigns = account.get_campaigns(fields=fields)
    rows = []
    for c in campaigns:
        rows.append({
            "id": c["id"],
            "name": c.get("name", "–"),
            "status": c.get("status", "–"),
            "effective_status": c.get("effective_status", "–"),
            "objective": c.get("objective", "–"),
            "daily_budget": f"€{int(c['daily_budget']) / 100:.2f}" if c.get("daily_budget") else "–",
        })
    return rows


def print_campaigns(account: AdAccount) -> None:
    rows = list_campaigns(account)
    if not rows:
        print("Keine Kampagnen gefunden.")
        return
    headers = {"id": "ID", "name": "Name", "status": "Status", "effective_status": "Eff. Status",
               "objective": "Ziel", "daily_budget": "Tagesbudget"}
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


# ── Ad Sets ────────────────────────────────────────────────────────────────────

def list_adsets(account: AdAccount, campaign_id: str | None = None) -> list[dict]:
    fields = [
        AdSet.Field.id,
        AdSet.Field.name,
        AdSet.Field.status,
        AdSet.Field.effective_status,
        AdSet.Field.daily_budget,
        AdSet.Field.campaign_id,
    ]
    if campaign_id:
        camp = Campaign(campaign_id)
        adsets = camp.get_ad_sets(fields=fields)
    else:
        adsets = account.get_ad_sets(fields=fields)

    rows = []
    for a in adsets:
        rows.append({
            "id": a["id"],
            "campaign_id": a.get("campaign_id", "–"),
            "name": a.get("name", "–"),
            "status": a.get("status", "–"),
            "effective_status": a.get("effective_status", "–"),
            "daily_budget": f"€{int(a['daily_budget']) / 100:.2f}" if a.get("daily_budget") else "–",
        })
    return rows


def print_adsets(account: AdAccount, campaign_id: str | None = None) -> None:
    rows = list_adsets(account, campaign_id)
    if not rows:
        print("Keine Ad Sets gefunden.")
        return
    headers = {"id": "ID", "campaign_id": "Campaign ID", "name": "Name", "status": "Status",
               "effective_status": "Eff. Status", "daily_budget": "Tagesbudget"}
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


# ── Ads ────────────────────────────────────────────────────────────────────────

def list_ads(account: AdAccount, adset_id: str | None = None) -> list[dict]:
    fields = [
        Ad.Field.id,
        Ad.Field.name,
        Ad.Field.status,
        Ad.Field.effective_status,
        Ad.Field.adset_id,
        Ad.Field.campaign_id,
    ]
    if adset_id:
        adset = AdSet(adset_id)
        ads = adset.get_ads(fields=fields)
    else:
        ads = account.get_ads(fields=fields)

    rows = []
    for a in ads:
        rows.append({
            "id": a["id"],
            "name": a.get("name", "–"),
            "status": a.get("status", "–"),
            "effective_status": a.get("effective_status", "–"),
            "adset_id": a.get("adset_id", "–"),
            "campaign_id": a.get("campaign_id", "–"),
        })
    return rows


def print_ads(account: AdAccount, adset_id: str | None = None) -> None:
    rows = list_ads(account, adset_id)
    if not rows:
        print("Keine Ads gefunden.")
        return
    headers = {"id": "ID", "name": "Name", "status": "Status", "effective_status": "Eff. Status",
               "adset_id": "AdSet ID", "campaign_id": "Campaign ID"}
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline"))


# ── Status changes ─────────────────────────────────────────────────────────────

def _set_status(obj_class, obj_id: str, status: str) -> None:
    obj = obj_class(obj_id)
    obj.api_update(params={"status": status})


def pause_ad(ad_id: str) -> None:
    _set_status(Ad, ad_id, Ad.Status.paused)
    print(f"Ad {ad_id} wurde pausiert.")


def enable_ad(ad_id: str) -> None:
    _set_status(Ad, ad_id, Ad.Status.active)
    print(f"Ad {ad_id} wurde aktiviert.")


def pause_adset(adset_id: str) -> None:
    _set_status(AdSet, adset_id, AdSet.Status.paused)
    print(f"Ad Set {adset_id} wurde pausiert.")


def enable_adset(adset_id: str) -> None:
    _set_status(AdSet, adset_id, AdSet.Status.active)
    print(f"Ad Set {adset_id} wurde aktiviert.")


def pause_campaign(campaign_id: str) -> None:
    _set_status(Campaign, campaign_id, Campaign.Status.paused)
    print(f"Kampagne {campaign_id} wurde pausiert.")


def enable_campaign(campaign_id: str) -> None:
    _set_status(Campaign, campaign_id, Campaign.Status.active)
    print(f"Kampagne {campaign_id} wurde aktiviert.")
