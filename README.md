
# Identifier Desk — CIN & LLPIN Checker

A Python-based web application for validating and decoding Indian Corporate Identity Numbers (CINs) and Limited Liability Partnership Identification Numbers (LLPINs).

Built as a take-home engineering assignment for FileSure.

## Overview

Corporate identifiers contain structured information, but manually checking multiple identifiers can be time-consuming and error-prone.

Identifier Desk accepts a batch of identifiers, validates their structure, extracts encoded information, and reports specific formatting errors.

The application uses a deterministic Python validation engine instead of an LLM because identifier validation is a rule-based problem.

## Features

- CIN and LLPIN format validation
- Batch processing of up to 500 identifiers
- Segment-level error messages
- Listing status and company classification decoding
- State and ROC jurisdiction decoding
- Historical incorporation-year support
- Duplicate detection after normalization
- Lowercase and surrounding whitespace handling
- Warnings for provisionally supported jurisdiction codes
- Responsive Flask interface
- Automated unit and integration tests

## Important Limitation

A valid identifier format does not establish that the company or LLP exists, is registered, or is currently active.

This application does not query live MCA records.

For official verification, consult the Ministry of Corporate Affairs.

## Technology Stack

| Technology | Role |
|---|---|
| Python 3.12 | Validation and business logic |
| Flask | Web application and request handling |
| Jinja2 | Server-side HTML rendering |
| HTML and CSS | Responsive interface |
| JavaScript | Input counter and sample-loading interactions |
| Pytest | Unit and integration testing |

## Architecture

    Browser Input
         |
         v
    Flask Application
         |
         v
    Batch Processing and Normalization
         |
         v
    Identifier Type Detection
        / \
       /   \
      CIN  LLPIN
       \   /
        \ /
    Structured Validation Results
         |
         v
    Jinja2 Results Interface

The validation engine is independent of Flask and can be used directly from Python.

## Project Structure

    cin-llpin-checker/
    |
    |-- app.py
    |-- core/
    |   |-- __init__.py
    |   |-- constants.py
    |   |-- schemas.py
    |   `-- validator.py
    |
    |-- templates/
    |   `-- index.html
    |
    |-- static/
    |   |-- css/
    |   |   `-- style.css
    |   `-- js/
    |       `-- main.js
    |
    |-- tests/
    |   |-- test_cin.py
    |   |-- test_llpin.py
    |   |-- test_batch.py
    |   `-- test_app.py
    |
    |-- docs/
    |   |-- validation-rules.md
    |   `-- ai-review-log.md
    |
    |-- requirements.txt
    |-- requirements-dev.txt
    |-- .gitignore
    `-- README.md

## Running Locally

Clone or download this repository, then open a terminal in the project directory.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

### Linux or macOS

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open the following address:

http://127.0.0.1:5000

The Flask development server is intended for local development, not production hosting.

## Example Input

Paste the following identifiers, one per line:

```text
L17110MH1973PLC019786
AAA-1234
AAA1234
U12345XX2020ZZZ123456
aaa-1234
```

Expected summary:

| Result | Count |
|---|---:|
| Total | 5 |
| Valid under supported rules | 3 |
| Invalid or unsupported | 2 |
| Duplicate entries | 1 |

Duplicates are included in the overall validity counts.

## CIN Format

Example:

    L 17110 MH 1973 PLC 019786

| Segment | Meaning |
|---|---|
| L | Listed |
| 17110 | Industry code |
| MH | Maharashtra |
| 1973 | Incorporation year |
| PLC | Public limited company |
| 019786 | Registration number |

## LLPIN Format

Example:

    AAA-1234

An LLPIN contains three alphabetic characters, a hyphen, and four numeric digits.

Fields such as state and incorporation year are not encoded in the LLPIN itself.

## Using the Validation Engine Directly

```python
from core.validator import validate_identifier, validate_batch

result = validate_identifier("L17110MH1973PLC019786")

print(result.valid)
print(result.state)
print(result.company_type)

batch = validate_batch("AAA-1234\nAAA1234")

print(batch.total_count)
print(batch.valid_count)
print(batch.invalid_count)
```

## Automated Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the test suite:

```bash
python -m pytest tests/ -v
```

### Verified Local Results

| Test category | Tests passed |
|---|---:|
| Core validation | 81 |
| Flask integration | 15 |
| Total | 96 |

The complete suite passed in 3.56 seconds in the local Windows development environment.

Tests cover identifier formats, historical records, classifications, normalization, duplicate detection, request limits, HTML escaping, security headers, and regression behaviour.

## Local Performance Audit

A batch of 500 unique synthetic LLPINs was processed using Flask's test client.

| Metric | Observed result |
|---|---|
| HTTP status | 200 |
| Results rendered | 500 |
| Validation and HTML rendering | 0.3951 seconds |
| HTML response size | Approximately 1.47 MiB |

These are observations from one local execution, not production performance guarantees or network latency measurements.

## Design Decisions

- Python handles all validation and decoding.
- The application does not depend on an external API or AI model.
- Dataclasses provide consistent result structures.
- Reference mappings are maintained separately from validation logic.
- Invalid segments produce specific errors without silently repairing identifiers.
- Duplicate entries are preserved and identified.
- HTML rendering uses Jinja2 escaping for user-submitted text.
- Server-side request and batch limits prevent excessive input processing.
- Submitted identifiers are processed by the application server, without an application database.

## Research and AI-Assisted Development

AI was used to assist with research, implementation, review, and test development.

The project includes a documented example of incorrect AI-generated identifier detection logic, a failing regression test, and the verified correction.

- [Validation rules and research references](docs/validation-rules.md)
- [AI-assisted development review log](docs/ai-review-log.md)

## Known Limitations

- Structural validation does not verify registration or current entity status.
- The state and classification dictionaries are not guaranteed to be exhaustive.
- Some jurisdiction codes are supported provisionally and produce warnings.
- Industry codes are checked for numeric structure, not against a complete historical NIC database.
- Malformed identifier type detection is heuristic.
- Large batches produce relatively large HTML responses.

Official verification should always be performed through the MCA portal when required.

## Live Demo
## Live Demo

**Production URL:** https://cin-llpin-checker-beryl.vercel.app/

The application is deployed on Vercel and is publicly accessible without authentication.

No local installation or API key is required to use the live application.
