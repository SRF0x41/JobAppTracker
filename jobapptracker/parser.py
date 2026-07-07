"""Deterministic parsing of structured job fields from text."""

import logging
import re
from datetime import datetime

from jobapptracker.models import JobPost
from jobapptracker import patterns
from jobapptracker.utils import clean_text, join_list, logger

logger = logging.getLogger("jobapptracker")


def _first_match(text: str, compiled_patterns: list[re.Pattern]) -> str:
    """Return the first pattern that matches in text.

    Args:
        text: Input text to search.
        compiled_patterns: List of compiled regex patterns.

    Returns:
        The matched string, or empty string.
    """
    for pat in compiled_patterns:
        match = pat.search(text)
        if match:
            return match.group(0).strip()
    return ""


def _extract_employment_type(text: str) -> str:
    """Detect employment type from text.

    Args:
        text: Extracted job text.

    Returns:
        Employment type string or empty string.
    """
    for compiled, label in patterns.EMPLOYMENT_MAP.items():
        if compiled.search(text):
            return label
    return ""


def _extract_remote_type(text: str) -> str:
    """Detect remote work type from text.

    Args:
        text: Extracted job text.

    Returns:
        Remote type string or empty string.
    """
    for compiled, label in patterns.REMOTE_PATTERNS:
        if compiled.search(text):
            return label
    return ""


def _extract_experience(text: str) -> str:
    """Detect experience requirements from text.

    Handles numeric formats (3+ years, 5 years) and spelled-out
    numbers (minimum two years).

    Args:
        text: Extracted job text.

    Returns:
        Experience string or empty string.
    """
    for pat in patterns.EXPERIENCE_PATTERNS:
        match = pat.search(text)
        if match:
            return match.group(0).strip()

    # Try spelled-out numbers
    for word, num in patterns.WORD_TO_NUMBER.items():
        if word in text.lower():
            return f"{num} years"
    return ""


def _extract_salary(text: str) -> str:
    """Detect salary information from text.

    Supports formats: $120,000-$150,000, £45k, €80k, $65/hr.

    Args:
        text: Extracted job text.

    Returns:
        Salary string or empty string.
    """
    # Try range format first: $120,000-$150,000
    match = patterns.SALARY_PATTERN.search(text)
    if match:
        currency = match.group(1)
        low = match.group(2).replace(",", "")
        high = match.group(4)
        period = match.group(5)

        if high:
            high = high.replace(",", "")
            return f"{currency}{low}-{currency}{high}"
        if period:
            return f"{currency}{low}/{period}"
        return f"{currency}{low}"

    # Try K format: £45k
    match = patterns.SALARY_K_PATTERN.search(text)
    if match:
        currency = match.group(1)
        amount = match.group(2).replace(",", "")
        return f"{currency}{amount}k"

    return ""


def _extract_education(text: str) -> str:
    """Detect education requirements from text.

    Args:
        text: Extracted job text.

    Returns:
        Education string or empty string.
    """
    for pat in patterns.EDUCATION_PATTERNS:
        if pat.search(text):
            return pat.search(text).group(0).strip()
    return ""


def _extract_skills(text: str) -> list[str]:
    """Extract skills mentioned in the job description.

    Looks for common skill indicators like soft skills, tools, and
    methodologies.

    Args:
        text: Extracted job text.

    Returns:
        List of skill strings.
    """
    skills = []
    skill_keywords = [
        "communication", "leadership", "teamwork", "collaboration",
        "problem solving", "analytical", "critical thinking",
        "project management", "agile", "scrum", "waterfall",
        "test driven development", "TDD", "CI/CD",
        "REST API", "microservices", "OOP", "design patterns",
    ]
    for kw in skill_keywords:
        if re.search(rf"\b{re.escape(kw)}\b", text, re.IGNORECASE):
            skills.append(kw.capitalize())
    return skills


def _extract_technologies(text: str) -> list[str]:
    """Detect technologies from a configurable keyword list.

    Only returns technologies explicitly mentioned in the text.

    Args:
        text: Extracted job text.

    Returns:
        List of technology strings.
    """
    found = []
    for kw, pat in patterns.TECHNOLOGY_PATTERNS:
        if pat.search(text):
            found.append(kw)
    return found


def _extract_benefits(text: str) -> list[str]:
    """Extract listed benefits from the job description.

    Args:
        text: Extracted job text.

    Returns:
        List of benefit strings.
    """
    found = []
    for kw in patterns.BENEFIT_KEYWORDS:
        if re.search(re.escape(kw), text, re.IGNORECASE):
            found.append(kw.title())
    return found


def _extract_posting_date(text: str) -> str:
    """Detect posting date from text.

    Handles common date formats found in job postings.

    Args:
        text: Extracted job text.

    Returns:
        Posting date string or empty string.
    """
    date_patterns = [
        # "Posted 3 days ago" / "3 days ago"
        re.compile(r"(\d+)\s+(day|week|month)s?\s+ago", re.IGNORECASE),
        # ISO date: 2024-01-15
        re.compile(r"(\d{4}-\d{2}-\d{2})"),
        # US date: 01/15/2024
        re.compile(r"(\d{1,2}/\d{1,2}/\d{4})"),
        # Written date: January 15, 2024
        re.compile(
            r"(January|February|March|April|May|June|July|August|"
            r"September|October|November|December)\s+\d{1,2},?\s+\d{4}",
            re.IGNORECASE,
        ),
    ]

    for pat in date_patterns:
        match = pat.search(text)
        if match:
            return match.group(0).strip()

    return ""


def _extract_department(text: str) -> str:
    """Attempt to extract department from text.

    Args:
        text: Extracted job text.

    Returns:
        Department string or empty string.
    """
    dept_patterns = [
        re.compile(r"(?:department|team)[:\s]+([^\n,;]+)", re.IGNORECASE),
        re.compile(r"\b(?:Engineering|Sales|Marketing|Finance|HR|People|Design|"
                   r"Operations|Support|Legal|Product)\b", re.IGNORECASE),
    ]
    for pat in dept_patterns:
        match = pat.search(text)
        if match:
            return match.group(1 if match.lastindex and match.lastindex >= 1 else 0).strip()
    return ""


def _generate_summary(
    job_title: str,
    company: str,
    location: str,
    description: str,
) -> str:
    """Generate a concise 3-sentence summary using deterministic text.

    Args:
        job_title: The job title.
        company: The company name.
        location: The job location.
        description: The full job description text.

    Returns:
        A summary string.
    """
    sentences = _extract_sentences(description, max_sentences=3)

    parts = []
    if job_title:
        parts.append(f"The {job_title}")
    elif company:
        parts.append(f"{company}")
    else:
        parts.append("The position")

    if len(parts) == 1:
        parts.append("position")

    # Build first sentence
    first = " ".join(parts)
    if company and company not in first:
        first += f" at {company}"
    first += " is seeking a candidate"
    if location:
        first += f" in {location}"
    first += "."
    sentences.insert(0, first)

    return " ".join(sentences[:4])  # Cap at 4 sentences max


def _extract_sentences(text: str, max_sentences: int = 3) -> list[str]:
    """Extract key sentences from text for the summary.

    Prioritizes sentences with action verbs and responsibilities.

    Args:
        text: The description text.
        max_sentences: Maximum sentences to return.

    Returns:
        List of extracted sentences.
    """
    if not text:
        return []

    # Split on sentence-ending punctuation
    raw_sentences = re.split(r"[.!?]+\s+", text)

    # Filter to reasonable length sentences
    sentences = [
        s.strip()
        for s in raw_sentences
        if 30 < len(s.strip()) < 500
    ]

    # Prioritize sentences with responsibility/action keywords
    priority_keywords = [
        "responsibility", "responsibilities", "you will", "you'll",
        "required", "required to", "must", "should", "work on",
        "develop", "design", "build", "create", "maintain",
        "collaborate", "support", "manage", "lead",
    ]

    scored = []
    for s in sentences:
        score = sum(1 for kw in priority_keywords if kw.lower() in s.lower())
        scored.append((score, s))

    # Sort by score descending, then by position (early sentences first)
    scored.sort(key=lambda x: x[0], reverse=True)
    return [s for _, s in scored[:max_sentences]]


def _clean_description(text: str) -> str:
    """Clean and normalize the raw description text.

    Args:
        text: Raw extracted description.

    Returns:
        Cleaned description string.
    """
    text = clean_text(text)
    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_job_posting(url: str, text: str) -> JobPost:
    """Parse structured fields from extracted job text.

    This is the main parsing entry point. It runs all extraction
    stages and populates a JobPost dataclass.

    Args:
        url: The original job posting URL.
        text: Extracted text content from the page.

    Returns:
        A populated JobPost instance.
    """
    logger.info("Parsing job fields...")

    post = JobPost(url=url)

    # Basic fields
    post.company = _first_match(text, [
        re.compile(r"(?:at|by|for)\s+([A-Z][a-zA-Z][a-zA-Z\s\.]+?)(?:\s+(?:is|has|are|was|offers|seeks|is\s+hiring))", re.IGNORECASE),
        re.compile(r"^([A-Z][a-zA-Z][a-zA-Z\s\.]+?)\s+(?: hires| is hiring|\.com|\.org|\.io)", re.IGNORECASE),
    ]) or ""

    # Try to extract company from common patterns
    company_pat = re.compile(
        r"(?:company|organization|org)[:\s]+([^\n]+)", re.IGNORECASE
    )
    match = company_pat.search(text)
    if match:
        post.company = match.group(1).strip()
    if not post.company:
        post.company = _first_match(text, [
            re.compile(r"([A-Z][a-zA-Z][a-zA-Z\s\.&]{2,})\s+(?:is\s+seeking|is\s|hiring|offers|now\s+hiring)"),
        ]) or ""

    post.job_title = _first_match(text, [
        re.compile(r"(?:job\s*title|position|role)[:\s]+([^\n]+)", re.IGNORECASE),
        re.compile(r"^(.+?)\s+(?:is|hiring|seeks|needs|looking)", re.IGNORECASE),
    ]) or ""
    # Clean up job title
    if post.job_title:
        post.job_title = post.job_title.strip().rstrip(".")

    post.location = _first_match(text, [
        re.compile(r"(?:location|place\s*of\s*employment|where)[:\s]+([^\n]+)", re.IGNORECASE),
        re.compile(r"([A-Z][a-zA-Z\s,]+?),\s+[A-Z]{2}\b"),
    ]) or ""
    if post.location:
        post.location = clean_text(post.location)

    # Structured fields
    post.remote_type = _extract_remote_type(text)
    post.employment_type = _extract_employment_type(text)
    post.experience = _extract_experience(text)
    post.salary = _extract_salary(text)
    post.education = _extract_education(text)
    post.department = _extract_department(text)

    # List fields
    post.skills = join_list(_extract_skills(text))
    post.technologies = join_list(_extract_technologies(text))
    post.benefits = join_list(_extract_benefits(text))

    # Date
    post.posting_date = _extract_posting_date(text)

    # Description: use the full extracted text
    post.description = _clean_description(text)

    # Summary
    post.summary = _generate_summary(
        post.job_title, post.company, post.location, post.description
    )

    logger.info("Parsing complete.")
    return post
