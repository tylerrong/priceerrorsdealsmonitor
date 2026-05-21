import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
EXTRA_WEBHOOK_URLS = [u.strip() for u in os.getenv("EXTRA_WEBHOOK_URLS", "").split(",") if u.strip()]
DB_PATH = os.getenv("DB_PATH", "./kerkava.db")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5053"))
CRAWL_INTERVAL_HOURS = float(os.getenv("CRAWL_INTERVAL_HOURS", "1"))
MIN_DISCOUNT = int(os.getenv("MIN_DISCOUNT", "75"))

ALL_WEBHOOK_URLS = [u for u in [DISCORD_WEBHOOK_URL] + EXTRA_WEBHOOK_URLS if u]

# Twitter/X API credentials (OAuth 1.0a)
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")
