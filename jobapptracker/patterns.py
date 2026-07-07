"""Regular-expression patterns for deterministic parsing."""

import re

# ---------------------------------------------------------------------------
# Employment type
# ---------------------------------------------------------------------------
EMPLOYMENT_PATTERNS = [
    re.compile(r"\b(?:full\s*[- ]?time)\b", re.IGNORECASE),
    re.compile(r"\b(?:part\s*[- ]?time)\b", re.IGNORECASE),
    re.compile(r"\b(?:contract(?:or)?)\b", re.IGNORECASE),
    re.compile(r"\b(?:intern(?:ship)?)\b", re.IGNORECASE),
    re.compile(r"\b(?:temporary)\b", re.IGNORECASE),
]

EMPLOYMENT_MAP = {
    re.compile(r"\b(?:full\s*[- ]?time)\b", re.IGNORECASE): "Full-time",
    re.compile(r"\b(?:part\s*[- ]?time)\b", re.IGNORECASE): "Part-time",
    re.compile(r"\b(?:contract(?:or)?)\b", re.IGNORECASE): "Contract",
    re.compile(r"\b(?:intern(?:ship)?)\b", re.IGNORECASE): "Internship",
    re.compile(r"\b(?:temporary)\b", re.IGNORECASE): "Temporary",
}

# ---------------------------------------------------------------------------
# Remote type
# ---------------------------------------------------------------------------
REMOTE_PATTERNS = [
    (re.compile(r"\b(?:remote|work\s*from\s*home)\b", re.IGNORECASE), "Remote"),
    (re.compile(r"\b(?:hybrid)\b", re.IGNORECASE), "Hybrid"),
    (re.compile(r"\b(?:on\s*[- ]?site|on\s*site)\b", re.IGNORECASE), "On-site"),
]

# ---------------------------------------------------------------------------
# Experience
# ---------------------------------------------------------------------------
EXPERIENCE_PATTERNS = [
    # "3+ years", "5 years", "minimum two years", "at least 7 years"
    re.compile(
        r"(?:at\s*least|minimum|min)\s+(\d+)\+?\s*years?", re.IGNORECASE
    ),
    re.compile(r"(\d+)\+?\s*years?\s*(?:of\s+experience)?", re.IGNORECASE),
    re.compile(
        r"(\d+)\+?\s*(?:month|mon)(?:th|s)?", re.IGNORECASE
    ),
]

# Word-to-number mapping for spelled-out numbers
WORD_TO_NUMBER = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12,
}

# ---------------------------------------------------------------------------
# Salary
# ---------------------------------------------------------------------------
SALARY_PATTERN = re.compile(
    r"([\$€£])\s*(\d[\d,]*)\s*(?:[-–]\s*([\$€£])?\s*(\d[\d,]*))?"
    r"\s*(?:\/\s*(?:hr|hour|day|week))?",
    re.IGNORECASE,
)

SALARY_K_PATTERN = re.compile(
    r"([\$€£])\s*(\d[\d,]*)k\b", re.IGNORECASE
)

# ---------------------------------------------------------------------------
# Education
# ---------------------------------------------------------------------------
EDUCATION_PATTERNS = [
    re.compile(r"\b(?:bachelor['']s?|b\.?s\.?)\b", re.IGNORECASE),
    re.compile(r"\b(?:master['']s?|m\.?s\.?|m\.?a\.?|m\.?eng\.?)\b", re.IGNORECASE),
    re.compile(r"\b(?:ph\.?d\.?|doctorate)\b", re.IGNORECASE),
    re.compile(r"\b(?:associate['']s?)\b", re.IGNORECASE),
    re.compile(r"\b(?:high\s*school|diploma|ged)\b", re.IGNORECASE),
    re.compile(r"\b(?:certif(?:ication|icate)|degree)\b", re.IGNORECASE),
]

# ---------------------------------------------------------------------------
# Benefits
# ---------------------------------------------------------------------------
BENEFIT_KEYWORDS = [
    "health insurance", "dental insurance", "vision insurance",
    "401(k)", "401k", "retirement plan", "pension",
    "paid time off", "PTO", "vacation",
    "parental leave", "maternity leave", "paternity leave",
    "flexible hours", "flexible schedule",
    "professional development", "tuition reimbursement",
    "stock options", "equity",
    "gym membership", "wellness",
    "unlimited PTO", "remote work",
    "living stipend", "relocation assistance",
    "bonus", "commission",
]

# ---------------------------------------------------------------------------
# Technologies (configurable keyword list)
# ---------------------------------------------------------------------------
TECHNOLOGY_KEYWORDS: list[str] = [
    "Python", "Java", "C#", "JavaScript", "TypeScript",
    "Go", "Rust",
    "React", "Angular", "Vue", "Node.js",
    "Django", "Flask", "FastAPI", "Spring",
    "AWS", "Azure", "GCP",
    "Docker", "Kubernetes",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis",
    "Git", "Linux",
]

# Compile word-boundary patterns for each technology
TECHNOLOGY_PATTERNS: list[tuple[str, re.Pattern]] = [
    (kw, re.compile(rf"\b{re.escape(kw)}\b"))
    for kw in TECHNOLOGY_KEYWORDS
]
