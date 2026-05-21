"""
Generates Mavely affiliate links via their internal GraphQL API.
Auto-refreshes the access token using the NextAuth session cookie.
"""
from __future__ import annotations
import logging
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

MAVELY_API_URL = "https://mavely.live/"
SESSION_COOKIE = os.getenv("MAVELY_SESSION_COOKIE", "")

MUTATION = """
mutation createAffiliateLink($url: String!) {
  createAffiliateLink(url: $url) {
    id
    link
    originalUrl
    attributionUrl
  }
}
"""

# Cached access token
_access_token: str = ""
_token_expiry: float = 0


def _fetch_access_token() -> str:
    """Fetch a fresh access token using the NextAuth session cookie."""
    global _access_token, _token_expiry

    if not SESSION_COOKIE:
        logger.warning("MAVELY_SESSION_COOKIE not set")
        return ""

    try:
        resp = requests.get(
            "https://creators.joinmavely.com/api/auth/session",
            cookies={"__Secure-next-auth.session-token": SESSION_COOKIE},
            headers={"Referer": "https://creators.joinmavely.com/"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        token = data.get("accessToken") or data.get("token") or data.get("access_token", "")
        if token:
            _access_token = token
            _token_expiry = time.time() + 8000  # refresh before 2.5h expiry
            logger.info("Mavely access token refreshed successfully")
            return token
        else:
            logger.error(f"No access token in session response: {list(data.keys())}")
            return ""
    except Exception as e:
        logger.error(f"Failed to fetch Mavely access token: {e}")
        return ""


def _get_token() -> str:
    """Return a valid access token, refreshing if expired."""
    global _access_token, _token_expiry
    if not _access_token or time.time() >= _token_expiry:
        return _fetch_access_token()
    return _access_token


def get_mavely_link(url: str) -> str:
    """
    Convert a product URL to a Mavely affiliate link.
    Returns the Mavely link on success, or the original URL as fallback.
    """
    token = _get_token()
    if not token:
        logger.warning("No Mavely token available — using original URL")
        return url

    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Client-Name": "@mavely/creator-app",
            "Client-Version": "1.8.0",
            "Origin": "https://creators.joinmavely.com",
            "Referer": "https://creators.joinmavely.com/",
        }
        payload = {
            "query": MUTATION,
            "variables": {"url": url}
        }
        resp = requests.post(MAVELY_API_URL, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        link = data.get("data", {}).get("createAffiliateLink", {}).get("link")
        if link:
            logger.info(f"Mavely link generated: {link}")
            return link
        else:
            logger.warning(f"No link in Mavely response: {data}")
            return url

    except Exception as e:
        logger.error(f"Mavely link generation failed: {e}")
        return url
