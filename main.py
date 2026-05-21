"""
Kerkava Deal Monitor — main entry point.
Polls kerkava.com/api/deals every CRAWL_INTERVAL_HOURS for deals at MIN_DISCOUNT% off or more.
Sends alerts to Discord and Twitter for each new deal found.
"""
import logging
import sys
import threading
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from config import CRAWL_INTERVAL_HOURS, FLASK_PORT, MIN_DISCOUNT
from crawler.pipeline import run_pipeline
from alerts.webhook import send_deal_alert
from db.models import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/monitor.log"),
    ],
)
logger = logging.getLogger(__name__)


def crawl_job():
    logger.info(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running crawl job...")
    run_pipeline(alert_callback=send_deal_alert)


def start_dashboard():
    from dashboard.app import app
    logger.info(f"Dashboard starting at http://localhost:{FLASK_PORT}")
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)


if __name__ == "__main__":
    logger.info("=== Kerkava Deal Monitor starting ===")
    logger.info(f"Min discount filter: {MIN_DISCOUNT}%")
    logger.info(f"Crawl interval: every {CRAWL_INTERVAL_HOURS}h")

    init_db()

    # Start dashboard in background thread
    t = threading.Thread(target=start_dashboard, daemon=True)
    t.start()

    # Run once immediately on startup
    crawl_job()

    # Schedule recurring crawls
    scheduler = BlockingScheduler()
    scheduler.add_job(crawl_job, "interval", hours=CRAWL_INTERVAL_HOURS)
    logger.info(f"Scheduler started — next crawl in {CRAWL_INTERVAL_HOURS}h")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("Monitor stopped.")
