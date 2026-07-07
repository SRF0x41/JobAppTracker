"""CSV file writing for job posting records."""

import csv
import os

from jobapptracker.models import JobPost
from jobapptracker.utils import logger

CSV_FILENAME = "jobs.csv"
DEFAULT_FIELDNAMES = JobPost.fieldnames()


def write_job(post: JobPost, filepath: str = "") -> None:
    """Append a JobPost record to a CSV file.

    Creates the file with headers if it does not exist.

    Args:
        post: The job posting record to write.
        filepath: Path to the CSV file. Defaults to jobs.csv.

    Raises:
        SystemExit: On file write errors.
    """
    if not filepath:
        filepath = CSV_FILENAME

    logger.info("Appending to CSV...")

    file_exists = os.path.isfile(filepath)

    try:
        with open(filepath, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=DEFAULT_FIELDNAMES,
                extrasaction="ignore",
            )
            if not file_exists:
                writer.writeheader()
            writer.writerow(post.to_dict())
    except OSError as exc:
        logger.error("Failed to write CSV: %s", exc)
        raise SystemExit(f"Failed to write CSV: {exc}") from exc

    logger.info("Finished. Record saved to %s", filepath)
