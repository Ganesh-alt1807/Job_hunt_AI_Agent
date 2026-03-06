"""
Remotive.io scraper — uses their free public JSON API.
Great source for remote-friendly roles.
"""

import requests
from typing import List, Dict
from utils.helpers import make_job_id, today_str
from utils.logger import setup_logger
from scrapers.base_scraper import BaseScraper

logger = setup_logger(__name__)


class RemotiveScraper(BaseScraper):

    API_URL = "https://remotive.com/api/remote-jobs"

    # Remotive category slugs that match our target roles
    CATEGORIES = ["data", "data-science"]

    def fetch_jobs(self, roles: List[str], location: str) -> List[Dict]:
        jobs = []
        role_keywords = [r.lower() for r in roles]

        for cat in self.CATEGORIES:
            try:
                resp = requests.get(
                    self.API_URL,
                    params={"category": cat, "limit": 50},
                    timeout=15
                )
                resp.raise_for_status()
                data = resp.json().get("jobs", [])

                for job in data:
                    title = job.get("title", "")
                    # Keep only jobs matching our target roles
                    if not any(kw in title.lower() for kw in role_keywords):
                        continue

                    company = job.get("company_name", "Unknown")
                    link    = job.get("url", "")
                    date    = job.get("publication_date", today_str())[:10]

                    jobs.append({
                        "job_id":      make_job_id(title, company, link),
                        "title":       title,
                        "company":     company,
                        "location":    job.get("candidate_required_location", "Remote"),
                        "link":        link,
                        "date_posted": date,
                        "source":      "Remotive",
                    })

            except Exception as e:
                logger.error(f"Remotive error for category '{cat}': {e}")

        logger.debug(f"Remotive: {len(jobs)} relevant jobs fetched")
        return jobs
