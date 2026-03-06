"""
Indeed scraper using requests + BeautifulSoup.

NOTE: Indeed's ToS restricts scraping. This implementation uses the
publicly available search page. For production use, consider the
Indeed Publisher API (publisher.indeed.com) instead.
"""

import time
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from utils.helpers import make_job_id, clean_text, today_str
from utils.logger import setup_logger
from scrapers.base_scraper import BaseScraper

logger = setup_logger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


class IndeedScraper(BaseScraper):

    BASE_URL = "https://in.indeed.com/jobs"

    def fetch_jobs(self, roles: List[str], location: str) -> List[Dict]:
        jobs = []
        for role in roles:
            try:
                jobs.extend(self._search(role, location))
                time.sleep(2)          # be polite
            except Exception as e:
                logger.error(f"Indeed scrape error for '{role}': {e}")
        return jobs

    def _search(self, query: str, location: str) -> List[Dict]:
        params = {"q": query, "l": location, "sort": "date", "fromage": "1"}
        resp = requests.get(self.BASE_URL, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        cards = soup.select("div.job_seen_beacon")
        results = []

        for card in cards:
            title_el   = card.select_one("h2.jobTitle span[title]")
            company_el = card.select_one("span.companyName")
            loc_el     = card.select_one("div.companyLocation")
            date_el    = card.select_one("span.date")
            link_el    = card.select_one("a[id^='job_']")

            title   = clean_text(title_el.get_text())   if title_el   else query
            company = clean_text(company_el.get_text()) if company_el else "Unknown"
            loc     = clean_text(loc_el.get_text())     if loc_el     else location
            date    = clean_text(date_el.get_text())    if date_el    else today_str()
            href    = link_el["href"]                   if link_el    else ""
            link    = f"https://in.indeed.com{href}" if href.startswith("/") else href

            if not title:
                continue

            results.append({
                "job_id":      make_job_id(title, company, link),
                "title":       title,
                "company":     company,
                "location":    loc,
                "link":        link,
                "date_posted": date,
                "source":      "Indeed",
            })

        logger.debug(f"Indeed: {len(results)} results for '{query}'")
        return results
