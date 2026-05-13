"""Upload images/videos to the Meta Ads image library and create ad creatives."""

import os
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adimage import AdImage
from facebook_business.adobjects.advideo import AdVideo
from facebook_business.adobjects.adcreative import AdCreative


def upload_image(account: AdAccount, image_path: str) -> dict:
    """Upload a local image file to the ad account's image library.

    Returns a dict with 'hash' and 'url' of the uploaded image.
    """
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Bilddatei nicht gefunden: {image_path}")

    img = AdImage(parent_id=account.get_id())
    img[AdImage.Field.filename] = image_path
    img.remote_create()

    image_hash = img[AdImage.Field.hash]
    url = img.get("url", "–")
    print(f"Bild hochgeladen: hash={image_hash}  url={url}")
    return {"hash": image_hash, "url": url}


def upload_video(account: AdAccount, video_path: str, title: str = "") -> dict:
    """Upload a local video file to the ad account's video library.

    Returns a dict with 'id' of the uploaded video.
    """
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Videodatei nicht gefunden: {video_path}")

    vid = AdVideo(parent_id=account.get_id())
    vid[AdVideo.Field.filepath] = video_path
    if title:
        vid[AdVideo.Field.title] = title
    vid.remote_create()

    video_id = vid[AdVideo.Field.id]
    print(f"Video hochgeladen: id={video_id}")
    return {"id": video_id}


def create_image_creative(
    account: AdAccount,
    name: str,
    image_hash: str,
    page_id: str,
    headline: str,
    body: str,
    link_url: str,
    call_to_action: str = "LEARN_MORE",
) -> dict:
    """Create an AdCreative from an already-uploaded image.

    Returns a dict with 'id' of the new creative.
    """
    creative = AdCreative(parent_id=account.get_id())
    creative.update({
        AdCreative.Field.name: name,
        AdCreative.Field.object_story_spec: {
            "page_id": page_id,
            "link_data": {
                "image_hash": image_hash,
                "link": link_url,
                "message": body,
                "name": headline,
                "call_to_action": {
                    "type": call_to_action,
                    "value": {"link": link_url},
                },
            },
        },
    })
    creative.remote_create()
    creative_id = creative[AdCreative.Field.id]
    print(f"Creative erstellt: id={creative_id}  name={name}")
    return {"id": creative_id}


def create_video_creative(
    account: AdAccount,
    name: str,
    video_id: str,
    page_id: str,
    message: str,
    link_url: str,
    call_to_action: str = "LEARN_MORE",
) -> dict:
    """Create an AdCreative from an already-uploaded video."""
    creative = AdCreative(parent_id=account.get_id())
    creative.update({
        AdCreative.Field.name: name,
        AdCreative.Field.object_story_spec: {
            "page_id": page_id,
            "video_data": {
                "video_id": video_id,
                "message": message,
                "call_to_action": {
                    "type": call_to_action,
                    "value": {"link": link_url},
                },
            },
        },
    })
    creative.remote_create()
    creative_id = creative[AdCreative.Field.id]
    print(f"Video-Creative erstellt: id={creative_id}  name={name}")
    return {"id": creative_id}


def list_images(account: AdAccount) -> list[dict]:
    """List all images in the ad account's image library."""
    images = account.get_ad_images(fields=[
        AdImage.Field.hash,
        AdImage.Field.name,
        AdImage.Field.url,
        AdImage.Field.width,
        AdImage.Field.height,
        AdImage.Field.status,
    ])
    result = []
    for img in images:
        result.append({
            "hash": img.get("hash", "–"),
            "name": img.get("name", "–"),
            "url": img.get("url", "–"),
            "size": f"{img.get('width', '?')}x{img.get('height', '?')}",
            "status": img.get("status", "–"),
        })
    return result
