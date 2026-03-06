"""Base class for job scrapers."""

from abc import ABC, abstractmethod
from typing import List, Dict


class BaseScraper(ABC):
    """Abstract base class for all job scrapers."""

    @abstractmethod
    def fetch_jobs(self, roles: List[str], location: str) -> List[Dict]:
        """
        Fetch jobs from the source.
        
        Args:
            roles: List of job roles to search for
            location: Location to search in
            
        Returns:
            List of job dictionaries
        """
        pass
