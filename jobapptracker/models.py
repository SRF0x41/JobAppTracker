"""Data models for job posting records."""

from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class JobPost:
    """Structured representation of a parsed job posting."""

    url: str = ""
    company: str = ""
    job_title: str = ""
    location: str = ""
    remote_type: str = ""
    employment_type: str = ""
    department: str = ""
    salary: str = ""
    experience: str = ""
    education: str = ""
    skills: str = ""
    technologies: str = ""
    benefits: str = ""
    posting_date: str = ""
    summary: str = ""
    description: str = ""

    def is_empty(self) -> bool:
        """Return True if no meaningful fields were extracted."""
        return all(
            getattr(self, f) == ""
            for f in [
                "company", "job_title", "location", "remote_type",
                "employment_type", "salary", "experience", "skills",
                "technologies", "description",
            ]
        )

    def to_dict(self) -> dict:
        """Convert to a dict keyed by CSV column names."""
        return asdict(self)

    @staticmethod
    def fieldnames() -> list[str]:
        """Return the ordered list of CSV column names."""
        return [
            "url", "company", "job_title", "location", "remote_type",
            "employment_type", "department", "salary", "experience",
            "education", "skills", "technologies", "benefits",
            "posting_date", "summary", "description",
        ]
