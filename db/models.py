"""
SQLite schema for Kerkava deals.
"""
import sqlite3
from config import DB_PATH

CREATE_DEALS = """
CREATE TABLE IF NOT EXISTS deals (
    id              INTEGER PRIMARY KEY,
    public_id       TEXT UNIQUE,
    external_id     TEXT,
    title           TEXT NOT NULL,
    shop_name       TEXT,
    category        TEXT,
    current_price   REAL,
    regular_price   REAL,
    discount_pct    REAL,
    baseline_type   TEXT,
    url             TEXT,
    image_url       TEXT,
    brand           TEXT,
    available       INTEGER DEFAULT 1,
    last_updated    TEXT,
    first_seen      TEXT NOT NULL,
    alerted         INTEGER DEFAULT 0
);
"""

CREATE_CRAWL_LOG = """
CREATE TABLE IF NOT EXISTS crawl_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    crawled_at  TEXT NOT NULL,
    deals_seen  INTEGER DEFAULT 0,
    error       TEXT
);
"""


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(CREATE_DEALS)
    conn.execute(CREATE_CRAWL_LOG)
    conn.commit()
    conn.close()
