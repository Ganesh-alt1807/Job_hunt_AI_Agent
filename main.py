"""
Job Hunt AI Agent - Main Entry Point
Automatically discovers, filters, and notifies about fresher/intern job openings.
"""

import schedule
import time
import logging
from datetime import datetime

from scrapers.indeed_scraper import IndeedScraper
from scrapers.remotive_scraper import RemotiveScraper
from scrapers.jobicy_scraper import JobicyScraper
from scrapers.adzuna_scraper import AdzunaScraper
from filters.llm_filter import LLMFilter
from storage.database import JobDatabase
from notifiers.telegram_notifier import TelegramNotifier
from notifiers.console_notifier import ConsoleNotifier
from utils.config import Config
from utils.logger import setup_logger

logger = setup_logger(__name__)


def run_agent():
    """Main agent loop: scrape → filter → deduplicate → store → notify."""
    logger.info(f"🚀 Agent run started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    config = Config()
    db = JobDatabase(config.DB_PATH)
    llm_filter = LLMFilter(config.OLLAMA_URL, config.OLLAMA_MODEL)

    # ── 1. SCRAPE ──────────────────────────────────────────────────────────────
    scrapers = [
        IndeedScraper(),
        RemotiveScraper(),
        JobicyScraper(),
        AdzunaScraper(config.ADZUNA_APP_ID, config.ADZUNA_API_KEY),
    ]

    raw_jobs = []
    for scraper in scrapers:
        try:
            jobs = scraper.fetch_jobs(config.JOB_ROLES, config.LOCATION)
            logger.info(f"✅ {scraper.__class__.__name__}: {len(jobs)} jobs fetched")
            raw_jobs.extend(jobs)
        except Exception as e:
            logger.error(f"❌ {scraper.__class__.__name__} failed: {e}")

    logger.info(f"📦 Total raw jobs: {len(raw_jobs)}")

    if not raw_jobs:
        logger.warning("No jobs found this run.")
        return

    # ── 2. DEDUPLICATE (pre-filter) ────────────────────────────────────────────
    existing_ids = db.get_existing_job_ids()
    new_jobs = [j for j in raw_jobs if j.get("job_id") not in existing_ids]
    logger.info(f"🔍 New jobs after deduplication: {len(new_jobs)}")

    if not new_jobs:
        logger.info("No new jobs to process.")
        return

    # ── 3. AI FILTER ──────────────────────────────────────────────────────────
    filtered_jobs = llm_filter.filter_jobs(new_jobs)
    logger.info(f"🤖 Jobs after AI filtering: {len(filtered_jobs)}")

    if not filtered_jobs:
        logger.info("No relevant jobs after AI filtering.")
        return

    # ── 4. STORE ───────────────────────────────────────────────────────────────
    db.save_jobs(filtered_jobs)
    db.export_to_csv(config.CSV_PATH)
    logger.info(f"💾 Jobs saved to DB and exported to {config.CSV_PATH}")

    # ── 5. NOTIFY ──────────────────────────────────────────────────────────────
    console = ConsoleNotifier()
    console.send(filtered_jobs)

    if config.TELEGRAM_TOKEN and config.TELEGRAM_CHAT_ID:
        telegram = TelegramNotifier(config.TELEGRAM_TOKEN, config.TELEGRAM_CHAT_ID)
        telegram.send(filtered_jobs)
    else:
        logger.info("ℹ️  Telegram not configured — skipping Telegram notification.")

    logger.info(f"✅ Agent run complete. {len(filtered_jobs)} new relevant jobs found.\n")


def schedule_agent():
    """Schedule the agent to run every hour and once immediately."""
    logger.info("⏰ Scheduler started. Running agent every hour...")
    run_agent()  # run immediately on startup
    schedule.every(1).hours.do(run_agent)
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    schedule_agent()
