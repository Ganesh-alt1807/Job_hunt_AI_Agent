"""
SQLite storage layer + CSV export.
Handles persistence and deduplication across agent runs.
"""

import os
import sqlite3
import pandas as pd
from typing import List, Dict, Set
from utils.logger import setup_logger

logger = setup_logger(__name__)

DDL = """
CREATE TABLE IF NOT EXISTS jobs (
    job_id      TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    company     TEXT,
    location    TEXT,
    link        TEXT,
    date_posted TEXT,
    source      TEXT,
    found_at    TEXT DEFAULT (datetime('now'))
);
"""


class JobDatabase:

    def __init__(self, db_path: str):
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(DDL)
            conn.commit()
        logger.debug(f"Database ready at {self.db_path}")

    def get_existing_job_ids(self) -> Set[str]:
        """Return all job_ids already in the database."""
        with self._connect() as conn:
            cur = conn.execute("SELECT job_id FROM jobs")
            return {row[0] for row in cur.fetchall()}

    def save_jobs(self, jobs: List[Dict]) -> int:
        """Insert new jobs; skip duplicates. Returns count inserted."""
        if not jobs:
            return 0

        rows = [
            (
                j["job_id"], j["title"], j["company"],
                j["location"], j["link"], j["date_posted"], j["source"],
            )
            for j in jobs
        ]

        sql = """
            INSERT OR IGNORE INTO jobs
                (job_id, title, company, location, link, date_posted, source)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        with self._connect() as conn:
            cur = conn.executemany(sql, rows)
            conn.commit()
            inserted = cur.rowcount

        logger.info(f"💾 Inserted {inserted} new jobs into database")
        return inserted

    def export_to_csv(self, csv_path: str):
        """Export the full jobs table to CSV."""
        os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
        with self._connect() as conn:
            df = pd.read_sql_query(
                "SELECT * FROM jobs ORDER BY found_at DESC", conn
            )
        df.to_csv(csv_path, index=False)
        logger.info(f"📄 Exported {len(df)} total jobs to {csv_path}")

    def get_recent_jobs(self, hours: int = 24) -> List[Dict]:
        """Return jobs found in the last N hours (for daily summary)."""
        sql = """
            SELECT * FROM jobs
            WHERE found_at >= datetime('now', ?)
            ORDER BY found_at DESC
        """
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(sql, (f"-{hours} hours",))
            return [dict(row) for row in cur.fetchall()]
