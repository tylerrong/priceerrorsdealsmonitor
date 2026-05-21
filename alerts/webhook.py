"""
Sends Kerkava deal alerts to Discord and Twitter.
"""
from __future__ import annotations
import logging
from typing import Optional

import requests
from config import ALL_WEBHOOK_URLS

logger = logging.getLogger(__name__)


def _build_discord_embed(deal: dict) -> dict:
    title = deal.get("title", "Deal")
    shop = deal.get("shop_name", "")
    discount = deal.get("discount_percentage", 0)
    current = deal.get("current_price")
    regular = deal.get("regular_price")
    category = deal.get("category") or "Other"
    url = deal.get("url", "")
    image_url = deal.get("image_url")
    baseline = deal.get("baseline_type", "")

    savings = round(regular - current, 2) if regular and current else None
    baseline_label = {
        "average_30_days": "vs 30-day avg",
        "regular_price": "vs regular price",
    }.get(baseline, "")

    # Color by discount tier
    if discount >= 90:
        color = 0xFF0000  # red — extreme
    elif discount >= 80:
        color = 0xFF6B00  # orange — excellent
    else:
        color = 0xFFD700  # gold — great

    fields = [
        {"name": "Store", "value": shop, "inline": True},
        {"name": "Category", "value": category.title(), "inline": True},
        {"name": "Discount", "value": f"-{discount:.0f}% {baseline_label}", "inline": True},
    ]
    if current is not None:
        fields.append({"name": "Sale Price", "value": f"${current:.2f}", "inline": True})
    if regular is not None:
        fields.append({"name": "Original Price", "value": f"${regular:.2f}", "inline": True})
    if savings:
        fields.append({"name": "You Save", "value": f"${savings:.2f}", "inline": True})

    embed = {
        "title": f"🔥 -{discount:.0f}% | {title}",
        "url": url,
        "color": color,
        "fields": fields,
        "footer": {"text": f"Kerkava Deal Monitor • kerkava.com/deals"},
    }
    if image_url:
        embed["thumbnail"] = {"url": image_url}

    return embed


def send_deal_alert(deal: dict, webhook_urls: Optional[list[str]] = None):
    # Convert URL to Mavely affiliate link
    original_url = deal.get("url", "")
    try:
        from alerts.mavely import get_mavely_link
        affiliate_url = get_mavely_link(original_url)
    except Exception as e:
        logger.error(f"Mavely link conversion failed: {e}")
        affiliate_url = original_url

    # Use affiliate URL in all alerts
    deal_with_affiliate = {**deal, "url": affiliate_url}

    targets = webhook_urls or ALL_WEBHOOK_URLS
    if not targets:
        logger.warning("No webhook URLs configured — skipping Discord alert")
    else:
        embed = _build_discord_embed(deal_with_affiliate)
        payload = {
            "username": "priceerrors Monitor",
            "avatar_url": "https://i.imgur.com/wBmpHJc.png",
            "embeds": [embed],
        }
        for url in targets:
            try:
                resp = requests.post(url, json=payload, timeout=10)
                resp.raise_for_status()
                logger.info(f"Discord alert sent: {deal.get('title')}")
            except Exception as e:
                logger.error(f"Discord webhook failed: {e}")

    # Post to Twitter/X with affiliate link
    try:
        from alerts.twitter import post_deal_tweet
        post_deal_tweet(deal_with_affiliate)
    except Exception as e:
        logger.error(f"Twitter post failed: {e}")
