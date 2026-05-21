"""
Database operations for Kerkava deals.
"""
from __future__ import annotations
import sqlite3
from datetime import datetime, timezone
from config import DB_PATH


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def upsert_deal(deal: dict) -> bool:
    """
    Insert or update a deal. Returns True if this is a brand-new deal.
    """
    now = datetime.now(timezone.utc).isoformat()
    public_id = deal.get("public_id") or str(deal.get("id"))

    with _conn() as conn:
        existing = conn.execute(
            "SELECT id FROM deals WHERE public_id = ?", (public_id,)
        ).fetchone()

        if existing:
            # Update price/availability but don't re-alert
            conn.execute("""
                UPDATE deals SET
                    current_price = ?,
                    discount_pct  = ?,
                    available     = ?,
                    last_updated  = ?
                WHERE public_id = ?
            """, (
                deal.get("current_price"),
                deal.get("discount_percentage"),
                1 if deal.get("available", True) else 0,
                deal.get("last_updated", now),
                public_id,
            ))
            return False
        else:
            conn.execute("""
                INSERT INTO deals (
                    id, public_id, external_id, title, shop_name, category,
                    current_price, regular_price, discount_pct, baseline_type,
                    url, image_url, brand, available, last_updated, first_seen, alerted
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """, (
                deal.get("id"),
                public_id,
                deal.get("external_id"),
                deal.get("title"),
                deal.get("shop_name"),
                deal.get("category"),
                deal.get("current_price"),
                deal.get("regular_price"),
                deal.get("discount_percentage"),
                deal.get("baseline_type"),
                deal.get("url"),
                deal.get("image_url"),
                deal.get("brand"),
                1 if deal.get("available", True) else 0,
                deal.get("last_updated", now),
                now,
            ))
            return True


def mark_alerted(public_id: str):
    with _conn() as conn:
        conn.execute("UPDATE deals SET alerted = 1 WHERE public_id = ?", (public_id,))


def log_crawl(deals_seen: int, error: str = None):
    now = datetime.now(timezone.utc).isoformat()
    with _conn() as conn:
        conn.execute(
            "INSERT INTO crawl_log (crawled_at, deals_seen, error) VALUES (?, ?, ?)",
            (now, deals_seen, error),
        )


def get_recent_deals(limit: int = 50) -> list[dict]:
    with _conn() as conn:
        rows = conn.execute("""
            SELECT * FROM deals
            WHERE available = 1
            ORDER BY first_seen DESC
            LIMIT ?
        """, (limit,)).fetchall()
        return [dict(r) for r in rows]


def get_stats() -> dict:
    with _conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM deals").fetchone()[0]
        available = conn.execute("SELECT COUNT(*) FROM deals WHERE available=1").fetchone()[0]
        last_crawl = conn.execute(
            "SELECT crawled_at FROM crawl_log ORDER BY id DESC LIMIT 1"
        ).fetchone()
        return {
            "total_deals": total,
            "available_deals": available,
            "last_crawl": last_crawl[0] if last_crawl else None,
        }
