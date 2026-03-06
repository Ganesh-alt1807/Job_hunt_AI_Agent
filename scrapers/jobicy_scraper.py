"""
Jobicy scraper — uses their free public JSON feed.
Focuses on remote jobs; good coverage for data roles.
"""

import requests
from typing import List, Dict
from utils.helpers import make_job_id, today_str
from utils.logger import setup_logger
from scrapers.base_scraper import BaseScraper

logger = setup_logger(__name__)


class JobicyScraper(BaseScraper):

    API_URL = "https://jobicy.com/api/v2/remote-jobs"

    def fetch_jobs(self, roles: List[str], location: str) -> List[Dict]:
        jobs = []
        role_keywords = [r.lower() for r in roles]

        try:
            # Jobicy API only accepts 'count' and possibly 'geo' parameters
            # Invalid parameters like 'industry' and 'tag' cause 400 errors
            resp = requests.get(
                self.API_URL,
                params={"count": 100,},
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json().get("jobs", [])
            logger.info(f"Jobicy: fetched {len(data)} jobs from API")

            for job in data:
                title = job.get("jobTitle", "")
                # Filter jobs that match our target roles (data analyst, data scientist, internships)
                if not any(kw in title.lower() for kw in role_keywords):
                    continue

                company = job.get("companyName", "Unknown")
                link = job.get("url", "")
                date = job.get("pubDate", today_str())[:10]
                loc = job.get("jobGeo", "Remote")

                jobs.append({
                    "job_id": make_job_id(title, company, link),
                    "title": title,
                    "company": company,
                    "location": loc,
                    "link": link,
                    "date_posted": date,
                    "source": "Jobicy",
                })

        except requests.exceptions.Timeout:
            logger.error("Jobicy: request timed out")
        except requests.exceptions.ConnectionError:
            logger.error("Jobicy: connection error")
        except requests.exceptions.HTTPError as e:
            logger.error(f"Jobicy: HTTP error {e.response.status_code}: {e.response.text}")
        except Exception as e:
            logger.error(f"Jobicy: unexpected error: {e}")

        # Deduplicate within this source
        seen, unique = set(), []
        for j in jobs:
            if j["job_id"] not in seen:
                seen.add(j["job_id"])
                unique.append(j)

        logger.info(f"Jobicy: {len(unique)} unique jobs fetched after filtering")
        return unique
