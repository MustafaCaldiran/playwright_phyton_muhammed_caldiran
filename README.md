# Ship Sticks Booking Flow Automation (Python)

Python Playwright implementation of the Ship Sticks booking flow. This project mirrors the same user journey and scenario coverage as the JavaScript version, using Python page objects and `pytest`.

## Scope

- Covers the homepage quote widget and `/book/ship` booking flow
- Verifies item selection, delivery date, shipping method, and login-page order summary
- Includes a guardrail test for bot protection or anti-automation redirects

## Stack

- Python 3.11+
- Playwright for Python
- Pytest

## Project Structure

```text
config/
pages/
tests/
utils/
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

## Run Tests

```bash
pytest -q
```

Run specific scenarios:

```bash
SCENARIOS=challenge pytest -q
SCENARIOS=challenge,golf_and_luggage_ground pytest -q
```

Run in headed mode:

```bash
HEADED=true pytest -q
```
