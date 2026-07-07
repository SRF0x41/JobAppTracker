#!/usr/bin/env python3
"""JobAppTracker CLI - Parse a job posting URL and save to CSV.

Usage:
    python main.py "https://company.com/jobs/software-engineer"
"""

import sys

from jobapptracker.extractor import download_page, extract_content
from jobapptracker.parser import parse_job_posting
from jobapptracker.csv_writer import write_job
from jobapptracker.utils import setup_logging, logger


def main() -> None:
    """Entry point for the job-posting parser CLI."""
    setup_logging()

    if len(sys.argv) < 2:
        logger.error("Usage: python main.py <url>")
        raise SystemExit(1)

    url = sys.argv[1]

    # Download
    response = download_page(url)
    html = response.text

    # Extract
    text = extract_content(url, html)

    if not text:
        logger.error("Failed to extract meaningful content from %s", url)
        raise SystemExit(f"No extractable content found at: {url}")

    # Parse
    post = parse_job_posting(url, text)

    # Write
    write_job(post)


if __name__ == "__main__":
    main()
