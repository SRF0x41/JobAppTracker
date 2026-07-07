"""Content extraction with multi-stage fallback."""

import logging
from urllib.parse import urlparse
from urllib.error import URLError

import requests
from bs4 import BeautifulSoup
import trafilatura

from jobapptracker.utils import is_low_quality, logger

logger = logging.getLogger("jobapptracker")


def download_page(url: str, timeout: int = 15) -> requests.Response:
    """Download a webpage with basic error handling.

    Args:
        url: The job posting URL.
        timeout: Request timeout in seconds.

    Returns:
        The responses object.

    Raises:
        SystemExit: On invalid URL or HTTP errors.
    """
    # Validate URL format
    parsed = urlparse(url)
    if not all([parsed.scheme, parsed.netloc]):
        logger.error("Invalid URL: %s", url)
        raise SystemExit(f"Invalid URL: {url}")

    logger.info("Downloading page...")
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=True)
        response.raise_for_status()
    except requests.exceptions.HTTPError as exc:
        logger.error("HTTP error: %s", exc)
        raise SystemExit(f"HTTP error: {exc}") from exc
    except requests.exceptions.ConnectionError as exc:
        logger.error("Connection error: %s", exc)
        raise SystemExit(f"Connection error: {exc}") from exc
    except requests.exceptions.Timeout as exc:
        logger.error("Request timed out: %s", exc)
        raise SystemExit(f"Request timed out: {exc}") from exc
    except URLError as exc:
        logger.error("URL error: %s", exc.reason)
        raise SystemExit(f"URL error: {exc.reason}") from exc

    if response.status_code != 200:
        logger.error("Unexpected status code: %d", response.status_code)
        raise SystemExit(f"Unexpected status code: {response.status_code}")

    return response


def extract_text_stage1(html: str) -> str:
    """Stage 1: Extract readable content using Trafilatura.

    Args:
        html: Raw HTML of the page.

    Returns:
        Extracted text, or empty string on failure.
    """
    try:
        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False,
            encoding="utf-8",
        )
        return text or ""
    except Exception as exc:
        logger.warning("Trafilatura extraction failed: %s", exc)
        return ""


def extract_text_stage2(html: str) -> str:
    """Stage 2: Extract text using BeautifulSoup with noise removal.

    Removes nav, footer, header, aside, script, style, and common
    cookie-banner selectors.

    Args:
        html: Raw HTML of the page.

    Returns:
        Extracted text, or empty string on failure.
    """
    try:
        soup = BeautifulSoup(html, "html.parser")

        # Remove noise elements
        for tag in soup(["nav", "footer", "header", "aside", "script", "style"]):
            tag.decompose()

        # Remove common cookie banner elements
        cookie_selectors = [
            "[class*='cookie']", "[id*='cookie']",
            "[class*='banner']", "[id*='banner']",
        ]
        for selector in cookie_selectors:
            for el in soup.select(selector):
                el.decompose()

        text = soup.get_text(separator="\n", strip=True)
        return text
    except Exception as exc:
        logger.warning("BeautifulSoup extraction failed: %s", exc)
        return ""


def extract_text_stage3(html: str) -> str:
    """Stage 3: Fallback to visible body text.

    Args:
        html: Raw HTML of the page.

    Returns:
        Extracted text, or empty string on failure.
    """
    try:
        soup = BeautifulSoup(html, "html.parser")
        body = soup.find("body")
        if body:
            return body.get_text(separator="\n", strip=True)
        return ""
    except Exception as exc:
        logger.warning("Fallback extraction failed: %s", exc)
        return ""


def extract_content(url: str, html: str) -> str:
    """Run the multi-stage extraction pipeline.

    Tries Trafilatura first, falls back to BeautifulSoup, then
    raw body text.

    Args:
        url: The job posting URL.
        html: Raw HTML of the page.

    Returns:
        The best extracted text available.
    """
    logger.info("Extracting content...")

    # Stage 1: Trafilatura
    text = extract_text_stage1(html)
    if text and not is_low_quality(text):
        logger.info("Content extracted via Trafilatura (%d chars)", len(text))
        return text

    # Stage 2: BeautifulSoup
    text = extract_text_stage2(html)
    if text and not is_low_quality(text):
        logger.info("Content extracted via BeautifulSoup (%d chars)", len(text))
        return text

    # Stage 3: Fallback
    text = extract_text_stage3(html)
    if text and not is_low_quality(text):
        logger.info("Content extracted via fallback (%d chars)", len(text))
        return text

    logger.warning("All extraction stages returned low-quality text")
    return text
