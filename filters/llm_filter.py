"""
LLM-based job filter using Ollama local API.

Each job's title + company is sent to the LLM with a structured prompt.
The LLM returns YES/NO plus a short reason.
Runs in batches to keep latency manageable.
"""

import json
import requests
from typing import List, Dict
from utils.logger import setup_logger

logger = setup_logger(__name__)

SYSTEM_PROMPT = """
You are a job relevance classifier for a FRESH GRADUATE job hunter.
Your job is to decide if a given job posting is relevant for:
  - Fresh graduates (0-2 years experience)
  - Entry-level data roles
  - Data Analyst, Data Scientist, or related internships

Rules:
  - ACCEPT if: title contains intern, fresher, junior, entry-level, trainee, graduate, 0-2 years, or no experience required
  - ACCEPT if: title is exactly "Data Analyst" or "Data Scientist" with no seniority prefix
  - REJECT if: title has Senior, Lead, Manager, Principal, Head, Director, Staff, or requires 3+ years
  - REJECT if: clearly unrelated to data (e.g., HR, Sales, Marketing, DevOps)

Respond ONLY with a valid JSON object in this exact format (no extra text):
{"relevant": true, "reason": "one-line reason"}
or
{"relevant": false, "reason": "one-line reason"}
""".strip()


class LLMFilter:

    def __init__(self, ollama_url: str, model: str):
        self.url   = f"{ollama_url}/api/chat"
        self.model = model

    def _classify(self, job: Dict) -> bool:
        """Ask the LLM whether the job is relevant."""
        user_msg = (
            f"Job Title: {job['title']}\n"
            f"Company: {job['company']}\n"
            f"Location: {job['location']}"
        )
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_msg},
            ],
            "stream": False,
        }
        try:
            resp = requests.post(self.url, json=payload, timeout=30)
            resp.raise_for_status()
            content = resp.json()["message"]["content"].strip()

            # Strip markdown fences if model wraps response
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]

            result = json.loads(content)
            relevant = result.get("relevant", False)
            reason   = result.get("reason", "")
            logger.debug(f"[{'✅' if relevant else '❌'}] {job['title']} @ {job['company']} — {reason}")
            return relevant

        except requests.exceptions.ConnectionError:
            logger.warning("Ollama not reachable — accepting job without AI filter.")
            return True          # fail-open so you still get results
        except Exception as e:
            logger.warning(f"LLM classify error: {e} — accepting job.")
            return True

    def filter_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Filter a list of jobs; return only relevant ones."""
        if not jobs:
            return []

        logger.info(f"🤖 LLM filtering {len(jobs)} jobs...")
        relevant = []
        for i, job in enumerate(jobs, 1):
            if self._classify(job):
                relevant.append(job)
            if i % 10 == 0:
                logger.info(f"   ...processed {i}/{len(jobs)}")

        logger.info(f"🤖 Kept {len(relevant)}/{len(jobs)} jobs after LLM filtering")
        return relevant
