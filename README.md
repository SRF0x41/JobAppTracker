# JobAppTracker

A lightweight, offline job-posting parser that downloads a job URL, extracts structured fields, and appends them to a CSV file. No LLM required.

## Requirements

- Python 3.12+
- `requests`, `trafilatura`, `beautifulsoup4`

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py "https://company.com/jobs/software-engineer"
```

Output: `jobs.csv` with columns:

```
url, company, job_title, location, remote_type, employment_type,
department, salary, experience, education, skills, technologies,
benefits, posting_date, summary, description
```

## Architecture

```
main.py                  CLI entry point, orchestrates the pipeline
jobapptracker/
  models.py              JobPost dataclass (CSV schema + serialization)
  patterns.py            Regex patterns + configurable keyword lists
  extractor.py           3-stage content extraction pipeline
  parser.py              Deterministic field parsing + summary generation
  csv_writer.py          CSV append logic with auto-create
  utils.py               Shared helpers (cleaning, logging, quality checks)
```

## Extraction Pipeline

1. **Trafilatura** — best-effort readable text extraction
2. **BeautifulSoup** — remove nav/footer/header/aside/script/style, extract remaining text
3. **Body fallback** — raw `<body>` text

## Parsing

All parsing is deterministic (regex-based). Key extraction rules are centralized in `patterns.py`:

- **Employment type**: Full-time, Part-time, Contract, Internship, Temporary
- **Remote type**: Remote, Hybrid, On-site
- **Experience**: numeric (3+ years) and spelled-out (minimum two years)
- **Salary**: `$120,000-$150,000`, `£45k`, `€80k`, `$65/hr`
- **Technologies**: configurable keyword list, only explicit mentions
- **Summary**: sentence scoring with responsibility/action keywords

## Extensibility

- Add technologies: append to `TECHNOLOGY_KEYWORDS` in `patterns.py`
- Add fields: extend `JobPost`, update `fieldnames()`, add an `_extract_*` function
