"""
Main crawl pipeline for Kerkava deals.
"""
from __future__ import annotations
import logging
from datetime import datetime, timezone

from config import MIN_DISCOUNT
from crawler.fetcher import fetch_all_deals
from db.repository import upsert_deal, log_crawl

logger = logging.getLogger(__name__)


def run_pipeline(alert_callback=None) -> list[dict]:
    logger.info(f"=== Kerkava crawl started at {datetime.now(timezone.utc).isoformat()} ===")
    logger.info(f"Filter: {MIN_DISCOUNT}%+ discount")

    try:
        deals = fetch_all_deals(min_discount=MIN_DISCOUNT)
    except Exception as e:
        logger.error(f"Fetch failed: {e}")
        log_crawl(0, error=str(e))
        return []

    new_deals = []
    for deal in deals:
        try:
            is_new = upsert_deal(deal)
            if is_new:
                logger.info(f"  NEW: -{deal['discount_percentage']:.0f}% {deal['title']} @ {deal['shop_name']}")
                new_deals.append(deal)
        except Exception as e:
            logger.error(f"DB upsert failed for deal {deal.get('id')}: {e}")

    log_crawl(len(deals))

    if alert_callback and new_deals:
        for deal in new_deals:
            try:
                alert_callback(deal)
            except Exception as e:
                logger.error(f"Alert failed for '{deal.get('title')}': {e}")

    logger.info(f"=== Crawl complete. {len(new_deals)} new deal(s) found. ===")
    return new_deals
