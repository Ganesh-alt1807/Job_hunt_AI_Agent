"""
Adzuna API scraper.
Sign up for a free API key at: https://developer.adzuna.com/
Covers India, US, UK and many other countries.
"""

import requests
from typing import List, Dict
from utils.helpers import make_job_id, today_str
from utils.logger import setup_logger
from scrapers.base_scraper import BaseScraper

logger = setup_logger(__name__)

COUNTRY_MAP = {
    "india": "in",
    "us": "us",
    "uk": "gb",
    "australia": "au",
}


class AdzunaScraper(BaseScraper):

    def __init__(self, app_id: str, api_key: str):
        self.app_id  = app_id
        self.api_key = api_key

    def fetch_jobs(self, roles: List[str], location: str) -> List[Dict]:
        if not self.app_id or not self.api_key:
            logger.info("Adzuna: no credentials configured — skipping.")
            return []

        country_code = COUNTRY_MAP.get(location.lower(), "in")
        jobs = []

        for role in roles:
            try:
                url = (
                    f"https://api.adzuna.com/v1/api/jobs/{country_code}/search/1"
                )
                params = {
                    "app_id":        self.app_id,
                    "app_key":       self.api_key,
                    "results_per_page": 20,
                    "what":          role,
                    "sort_by":       "date",
                    "max_days_old":  1,
                }
                resp = requests.get(url, params=params, timeout=15)
                resp.raise_for_status()
                data = resp.json().get("results", [])

                for item in data:
                    title   = item.get("title", "")
                    company = item.get("company", {}).get("display_name", "Unknown")
                    link    = item.get("redirect_url", "")
                    date    = item.get("created", today_str())[:10]
                    loc_obj = item.get("location", {})
                    loc     = ", ".join(loc_obj.get("area", [])) or location

                    jobs.append({
                        "job_id":      make_job_id(title, company, link),
                        "title":       title,
                        "company":     company,
                        "location":    loc,
                        "link":        link,
                        "date_posted": date,
                        "source":      "Adzuna",
                    })

            except Exception as e:
                logger.error(f"Adzuna error for '{role}': {e}")

        logger.debug(f"Adzuna: {len(jobs)} jobs fetched")
        return jobs
