#!/usr/bin/env python3
"""Meta Ads CLI – performance reports, ad management, creative uploads.

Usage examples:
  python main.py report                         # Tages-Report (gestern)
  python main.py report --days 7 --level campaign
  python main.py campaigns                      # Alle Kampagnen auflisten
  python main.py adsets                         # Alle Ad Sets auflisten
  python main.py ads                            # Alle Ads auflisten
  python main.py pause ad <AD_ID>
  python main.py enable ad <AD_ID>
  python main.py pause adset <ADSET_ID>
  python main.py pause campaign <CAMPAIGN_ID>
  python main.py upload image /pfad/zum/bild.jpg
  python main.py upload video /pfad/zum/video.mp4
  python main.py images                         # Alle Bilder in der Bibliothek
"""

import sys
import click
from meta_ads.client import get_client
from meta_ads import reports, manage, creatives
from tabulate import tabulate


@click.group()
def cli():
    """Meta Ads Management Tool."""
    pass


# ── Reports ───────────────────────────────────────────────────────────────────

@cli.command()
@click.option("--days", default=1, show_default=True, help="Anzahl Tage rückwärts")
@click.option("--level", default="ad", show_default=True,
              type=click.Choice(["ad", "adset", "campaign"]),
              help="Aggregationslevel")
def report(days: int, level: str):
    """Täglicher Performance-Report."""
    account = get_client()
    reports.daily_report(account, days_back=days, level=level)


# ── List ──────────────────────────────────────────────────────────────────────

@cli.command()
def campaigns():
    """Alle Kampagnen auflisten."""
    account = get_client()
    manage.print_campaigns(account)


@cli.command()
@click.option("--campaign", default=None, help="Nur Ad Sets dieser Kampagne")
def adsets(campaign: str | None):
    """Alle Ad Sets auflisten."""
    account = get_client()
    manage.print_adsets(account, campaign_id=campaign)


@cli.command()
@click.option("--adset", default=None, help="Nur Ads dieses Ad Sets")
def ads(adset: str | None):
    """Alle Ads auflisten."""
    account = get_client()
    manage.print_ads(account, adset_id=adset)


# ── Pause / Enable ────────────────────────────────────────────────────────────

@cli.group()
def pause():
    """Eine Ad, Ad Set oder Kampagne pausieren."""
    pass


@pause.command("ad")
@click.argument("ad_id")
def pause_ad(ad_id: str):
    """Ad pausieren."""
    get_client()  # init API
    manage.pause_ad(ad_id)


@pause.command("adset")
@click.argument("adset_id")
def pause_adset(adset_id: str):
    """Ad Set pausieren."""
    get_client()
    manage.pause_adset(adset_id)


@pause.command("campaign")
@click.argument("campaign_id")
def pause_campaign(campaign_id: str):
    """Kampagne pausieren."""
    get_client()
    manage.pause_campaign(campaign_id)


@cli.group()
def enable():
    """Eine Ad, Ad Set oder Kampagne aktivieren."""
    pass


@enable.command("ad")
@click.argument("ad_id")
def enable_ad(ad_id: str):
    """Ad aktivieren."""
    get_client()
    manage.enable_ad(ad_id)


@enable.command("adset")
@click.argument("adset_id")
def enable_adset(adset_id: str):
    """Ad Set aktivieren."""
    get_client()
    manage.enable_adset(adset_id)


@enable.command("campaign")
@click.argument("campaign_id")
def enable_campaign(campaign_id: str):
    """Kampagne aktivieren."""
    get_client()
    manage.enable_campaign(campaign_id)


# ── Upload ────────────────────────────────────────────────────────────────────

@cli.group()
def upload():
    """Bild oder Video hochladen."""
    pass


@upload.command("image")
@click.argument("file_path")
def upload_image(file_path: str):
    """Bild in die Ads-Bibliothek hochladen."""
    account = get_client()
    result = creatives.upload_image(account, file_path)
    print(f"\nBild-Hash (für Creative): {result['hash']}")


@upload.command("video")
@click.argument("file_path")
@click.option("--title", default="", help="Video-Titel")
def upload_video(file_path: str, title: str):
    """Video in die Ads-Bibliothek hochladen."""
    account = get_client()
    result = creatives.upload_video(account, file_path, title=title)
    print(f"\nVideo-ID (für Creative): {result['id']}")


@cli.command()
def images():
    """Alle Bilder in der Bibliothek anzeigen."""
    account = get_client()
    imgs = creatives.list_images(account)
    if not imgs:
        print("Keine Bilder in der Bibliothek.")
        return
    print(tabulate(imgs, headers="keys", tablefmt="rounded_outline"))


# ── Creative erstellen ────────────────────────────────────────────────────────

@cli.command("create-creative")
@click.option("--name", required=True, help="Name des Creatives")
@click.option("--image-hash", required=True, help="Hash des hochgeladenen Bildes")
@click.option("--page-id", required=True, help="Facebook Page ID")
@click.option("--headline", required=True, help="Headline")
@click.option("--body", required=True, help="Anzeigentext")
@click.option("--link", required=True, help="Ziel-URL")
@click.option("--cta", default="LEARN_MORE", help="Call to Action Typ")
def create_creative(name, image_hash, page_id, headline, body, link, cta):
    """Image-Creative erstellen."""
    account = get_client()
    result = creatives.create_image_creative(
        account, name=name, image_hash=image_hash,
        page_id=page_id, headline=headline, body=body,
        link_url=link, call_to_action=cta,
    )
    print(f"\nCreative-ID: {result['id']}")


if __name__ == "__main__":
    cli()
