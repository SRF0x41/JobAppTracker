# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

JobAppTracker — a lightweight, offline Python CLI tool that downloads a job posting URL, extracts structured fields via deterministic regex parsing, and appends a record to `jobs.csv`. No LLM usage.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Dependencies: `requests`, `trafilatura`, `beautifulsoup4`

## Common Commands

```bash
# Parse a job posting URL and save to jobs.csv
python main.py "https://company.com/jobs/software-engineer"

# Display saved jobs in the terminal
python list_jobs.py                  # all jobs
python list_jobs.py -n 5             # show 5 most recent

# Syntax check
python -m py_compile main.py list_jobs.py jobapptracker/*.py
```

## Architecture

```
main.py                  CLI entry — orchestrates download → extract → parse → write
list_jobs.py             CLI utility — read jobs.csv and display to terminal
jobapptracker/
  __init__.py            Package init — re-exports public API (JobPost, download_page, etc.)
  models.py              JobPost dataclass — single source of truth for CSV schema (16 fields)
  patterns.py            All regex patterns + configurable keyword lists (technologies, benefits, etc.)
  extractor.py           3-stage content extraction pipeline (Trafilatura → BeautifulSoup → body fallback)
  parser.py              Deterministic field parsing — one _extract_* function per field + summary generation
  csv_writer.py          CSV append logic — auto-creates file with headers
  utils.py               Shared helpers — clean_text, join_list, is_low_quality, logging setup
requirements.txt         External dependencies
```

## Data Flow

```
URL → download_page() → extract_content() → parse_job_posting() → JobPost → write_job() → jobs.csv
```

1. **Download** (`extractor.py`): validates URL, fetches with requests, handles HTTP/timeout/connection errors.
2. **Extract** (`extractor.py`): Stage 1 Trafilatura → Stage 2 BeautifulSoup (noise removal) → Stage 3 raw body text. Falls through if text is low quality (<200 chars or <20 words).
3. **Parse** (`parser.py`): each `_extract_*` function runs regexes from `patterns.py`. List fields (skills, technologies, benefits) are joined with semicolons. Summary is built by scoring sentences against responsibility/action keywords.
4. **Write** (`csv_writer.py`): appends row, creates headers on first write.

## Key Design Rules

- **Deterministic only** — no LLM, no inference. Unknown fields stay blank.
- **Configurable patterns** — technologies, benefits, employment types all in `patterns.py`. Add entries there, not scattered in parser logic.
- **Small focused modules** — one responsibility per file. Each extraction field has its own `_extract_*` function.
- **List fields** stored as semicolon-separated strings in CSV; `utils.join_list()` / `utils.split_list()` handle conversion.
- **Extensibility**: to add a new field, extend `JobPost`, add to `fieldnames()`, add regex to `patterns.py`, add `_extract_*` in `parser.py`.
