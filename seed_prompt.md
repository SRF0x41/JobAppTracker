# JobAppTracker Parser Implementation

You are working inside the existing repository:

```bash
gh repo clone SRF0x41/JobAppTracker
```

Before writing any code:

1. Inspect the repository structure.
2. Understand the current architecture.
3. Reuse existing modules whenever possible.
4. Follow the project's coding style.
5. Avoid unnecessary dependencies.

Your goal is **not** to rewrite the project, but to extend it with a lightweight job-posting parser.

---

# Objective

Build a lightweight Python command-line tool that accepts a URL to a job posting and appends a structured record to a CSV file.

This project **must not use an LLM**.

The parser should rely on:

* requests
* trafilatura
* BeautifulSoup
* regex
* deterministic parsing
* standard library modules

The parser should be fast, lightweight, and completely offline after downloading the webpage.

---

# Workflow

Given

```bash
python main.py "https://company.com/jobs/software-engineer"
```

the tool should:

1. Download the webpage.
2. Extract the readable content.
3. Remove navigation, headers, footers, ads, and unrelated HTML.
4. Parse structured job fields.
5. Append a row to `jobs.csv`.

---

# CSV Schema

Create the CSV if it does not already exist.

Columns:

```
url
company
job_title
location
remote_type
employment_type
department
salary
experience
education
skills
technologies
benefits
posting_date
summary
description
```

Rules:

* Unknown values should be blank.
* Never invent information.
* Preserve wording whenever practical.
* Store list fields as semicolon-separated values.

---

# Extraction Pipeline

Implement multiple extraction stages.

Stage 1

Attempt extraction using Trafilatura.

If extracted text is too short or low quality:

Stage 2

Use BeautifulSoup.

Remove:

* nav
* footer
* header
* aside
* script
* style
* cookie banners

Extract the remaining visible text.

If extraction still fails:

Stage 3

Fallback to visible body text.

---

# Parsing

Use deterministic parsing only.

Examples:

Employment Type

Detect:

* Full-time
* Part-time
* Contract
* Internship
* Temporary

Remote Type

Detect:

* Remote
* Hybrid
* On-site

Experience

Recognize expressions like:

```
3+ years

5 years

minimum two years

at least 7 years
```

Salary

Support formats including:

```
$120,000-$150,000

£45k

€80k

$65/hr
```

Technologies

Detect common technologies from a configurable keyword list, including:

Python

Java

C#

JavaScript

TypeScript

Go

Rust

React

Angular

Vue

Node.js

Django

Flask

FastAPI

Spring

AWS

Azure

GCP

Docker

Kubernetes

SQL

PostgreSQL

MySQL

MongoDB

Redis

Git

Linux

Do not infer technologies that are not explicitly mentioned.

---

# Summary

Generate a concise summary using deterministic text processing.

Do not use AI.

The summary should include:

* role
* company (if available)
* location
* major responsibilities

Keep it to approximately three sentences.

---

# Project Structure

Organize the implementation into small modules.

Suggested layout:

```
jobapptracker/

    extractor.py
    parser.py
    patterns.py
    csv_writer.py
    models.py
    utils.py
```

Avoid large files.

Keep each module focused on a single responsibility.

---

# Logging

Provide informative logging such as:

```
Downloading page...

Extracting content...

Parsing job fields...

Appending to CSV...

Finished.
```

---

# Error Handling

Gracefully handle:

* invalid URLs
* HTTP errors
* redirects
* timeouts
* malformed HTML
* missing fields

The program should exit cleanly with useful error messages.

---

# Extensibility

Design the parser so that new fields can be added easily.

Avoid hardcoding values throughout the codebase.

Keep parsing rules centralized.

Technology keyword lists should be configurable.

Regular expressions should be grouped into a dedicated module.

---

# Final Deliverable

After implementation:

1. Explain the architecture.
2. Explain why each module exists.
3. Show example CLI usage.
4. Add concise docstrings.
5. Keep dependencies minimal.
6. Follow clean Python practices throughout.

Prioritize maintainability, readability, and deterministic behavior over cleverness.
