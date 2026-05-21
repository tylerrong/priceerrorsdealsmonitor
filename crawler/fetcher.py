"""
Fetches deal data from the Kerkava JSON API.
No JS rendering needed — clean REST API with pagination.
"""
from __future__ import annotations
import logging
import time
from typing import Optional

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://www.kerkava.com/api/deals"
PER_PAGE = 40

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


def fetch_deals_page(page: int = 1) -> Optional[dict]:
    """Fetch a single page of deals from the Kerkava API."""
    try:
        resp = requests.get(
            BASE_URL,
            params={"page": page, "per_page": PER_PAGE},
            headers=HEADERS,
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.error(f"Failed to fetch page {page}: {e}")
        return None


def fetch_all_deals(min_discount: float = 75.0, max_pages: int = 10) -> list[dict]:
    """
    Fetch all deals with discount >= min_discount.
    Stops paginating early if all deals on a page are below the threshold.
    """
    all_deals = []

    for page in range(1, max_pages + 1):
        data = fetch_deals_page(page)
        if not data or "deals" not in data:
            logger.warning(f"No data returned for page {page}")
            break

        deals = data["deals"]
        if not deals:
            break

        qualifying = [d for d in deals if d.get("discount_percentage", 0) >= min_discount]
        all_deals.extend(qualifying)

        logger.info(f"Page {page}: {len(deals)} deals fetched, {len(qualifying)} at {min_discount}%+")

        # If no deals on this page meet threshold, all subsequent pages won't either
        if len(qualifying) == 0:
            logger.info(f"No qualifying deals on page {page} — stopping pagination")
            break

        total_pages = data.get("total_pages", 1)
        if page >= total_pages:
            break

        time.sleep(0.5)

    logger.info(f"Total qualifying deals fetched: {len(all_deals)}")
    return all_deals
