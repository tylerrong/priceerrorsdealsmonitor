"""
Posts Kerkava deal alerts to Twitter/X via the Twitter API v2.
Attaches product images via v1.1 media upload API.
"""
from __future__ import annotations
import logging
import tempfile
import os
import requests as req

logger = logging.getLogger(__name__)


def _build_tweet(deal: dict) -> str:
    title = deal.get("title", "Deal")
    shop = deal.get("shop_name", "")
    discount = deal.get("discount_percentage") or deal.get("discount_pct", 0)
    current = deal.get("current_price")
    regular = deal.get("regular_price")
    url = deal.get("url", "")
    category = (deal.get("category") or "").title()

    savings = round(regular - current, 2) if regular and current else None

    if discount >= 90:
        emoji = "🚨"
    elif discount >= 80:
        emoji = "🔥"
    else:
        emoji = "💰"

    lines = [f"{emoji} -{discount:.0f}% OFF: {title}"]
    if shop:
        lines.append(f"🏪 {shop}")
    if current is not None:
        price_line = f"💵 ${current:.2f}"
        if regular:
            price_line += f" (was ${regular:.2f})"
        lines.append(price_line)
    if savings:
        lines.append(f"💸 Save ${savings:.2f}")
    if url:
        short_url = url.replace("https://", "").replace("http://", "")
        lines.append(f"\n🔗 {short_url}")

    hashtags = "#Deals #DiscountDeals #PriceErrors"
    if category:
        hashtags = f"#{category.replace(' ', '')} {hashtags}"
    lines.append(f"\n{hashtags}")

    return "\n".join(lines)[:280]


def _upload_image(image_url: str, api) -> str | None:
    """Download product image and upload to Twitter. Returns media_id or None."""
    try:
        resp = req.get(image_url, timeout=10)
        resp.raise_for_status()

        # Save to temp file with correct extension
        ext = ".jpg"
        if "png" in image_url.lower():
            ext = ".png"
        elif "gif" in image_url.lower():
            ext = ".gif"
        elif "webp" in image_url.lower():
            ext = ".webp"

        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
            f.write(resp.content)
            tmp_path = f.name

        media = api.media_upload(tmp_path)
        os.unlink(tmp_path)
        logger.info(f"Image uploaded, media_id: {media.media_id}")
        return str(media.media_id)

    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        return None


def post_deal_tweet(deal: dict) -> bool:
    """Post a Kerkava deal to Twitter with product image. Returns True on success."""
    try:
        import tweepy
        from config import (
            TWITTER_API_KEY,
            TWITTER_API_SECRET,
            TWITTER_ACCESS_TOKEN,
            TWITTER_ACCESS_TOKEN_SECRET,
        )

        if not all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET]):
            logger.warning("Twitter credentials not fully configured — skipping tweet")
            return False

        # v1.1 API for media upload
        auth = tweepy.OAuth1UserHandler(
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_TOKEN_SECRET,
        )
        api_v1 = tweepy.API(auth)

        # v2 client for posting tweet
        client = tweepy.Client(
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_TOKEN_SECRET,
        )

        tweet_text = _build_tweet(deal)

        # Upload product image if available
        media_ids = None
        image_url = deal.get("image_url")
        if image_url:
            media_id = _upload_image(image_url, api_v1)
            if media_id:
                media_ids = [media_id]

        response = client.create_tweet(
            text=tweet_text,
            media_ids=media_ids,
        )
        tweet_id = response.data["id"]
        logger.info(f"Tweet posted (ID: {tweet_id}): {deal.get('title')}")
        return True

    except ImportError:
        logger.error("tweepy not installed — run: pip install tweepy")
        return False
    except Exception as e:
        logger.error(f"Failed to post tweet: {e}")
        return False
