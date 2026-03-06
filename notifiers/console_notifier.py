"""Console (stdout) notifier — prints a formatted job summary table."""

from typing import List, Dict
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ConsoleNotifier:

    def send(self, jobs: List[Dict]):
        if not jobs:
            print("\n📭 No new relevant jobs found.\n")
            return

        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        border = "=" * 72
        print(f"\n{border}")
        print(f"  🎯  JOB HUNT AGENT — {len(jobs)} New Jobs Found  ({now})")
        print(border)

        for i, job in enumerate(jobs, 1):
            print(f"\n  [{i}] {job['title']}")
            print(f"      🏢  {job['company']}")
            print(f"      📍  {job['location']}")
            print(f"      📅  {job['date_posted']}  |  🔗 Source: {job['source']}")
            print(f"      🌐  {job['link']}")

        print(f"\n{border}\n")
        logger.info(f"Console: displayed {len(jobs)} jobs")
