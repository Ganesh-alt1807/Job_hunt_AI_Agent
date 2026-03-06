"""Shared utility helpers."""

import hashlib
from datetime import datetime


def make_job_id(title: str, company: str, link: str) -> str:
    """Create a stable unique ID from job metadata."""
    raw = f"{title.lower().strip()}|{company.lower().strip()}|{link.strip()}"
    return hashlib.md5(raw.encode()).hexdigest()


def clean_text(text: str) -> str:
    """Strip extra whitespace."""
    return " ".join(text.split()) if text else ""


def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")
