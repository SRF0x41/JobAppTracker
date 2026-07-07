"""JobAppTracker - A lightweight job-posting parser.

Usage:
    python main.py "https://company.com/jobs/software-engineer"

Or as a library:
    from jobapptracker import JobPost, parse_job_posting, extract_content
    from jobapptracker.extractor import download_page
    from jobapptracker.csv_writer import write_job

    response = download_page(url)
    text = extract_content(url, response.text)
    post = parse_job_posting(url, text)
    write_job(post)
"""

from jobapptracker.models import JobPost
from jobapptracker.parser import parse_job_posting
from jobapptracker.extractor import extract_content, download_page
from jobapptracker.csv_writer import write_job

__version__ = "0.1.0"
__all__ = [
    "JobPost",
    "download_page",
    "extract_content",
    "parse_job_posting",
    "write_job",
]
