"""Meta Marketing API client – initialises the SDK and exposes the ad account."""

import os
from dotenv import load_dotenv
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount

load_dotenv()


def get_client() -> AdAccount:
    """Initialise the Facebook Ads SDK and return the AdAccount object."""
    token = os.environ.get("META_ACCESS_TOKEN")
    account_id = os.environ.get("META_AD_ACCOUNT_ID")

    if not token:
        raise EnvironmentError("META_ACCESS_TOKEN not set in .env")
    if not account_id:
        raise EnvironmentError("META_AD_ACCOUNT_ID not set in .env")

    # Normalise account ID – must start with "act_"
    if not account_id.startswith("act_"):
        account_id = f"act_{account_id}"

    FacebookAdsApi.init(access_token=token)
    return AdAccount(account_id)
