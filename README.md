# AI-Test-Automation

My test automation practice project in Python. I'm building it step by step.

## Phase 1 - System Validation

`src/system_info.py` reads system details (OS, OS version, machine, processor, Python version) using the `platform` module, checks that each value is present and prints PASS/FAIL for each check with a summary.

Tests are in `tests/test_system_info.py` and use pytest. They run on every push using GitHub Actions.

## Phase 2 - HTML Reports and Logging

Each run of the validator saves:

- an HTML report in `reports/` with the result and the value found for every check. The file name has the date and time, so older reports are kept.
- a log in `logs/system_validation.log`. New runs are added at the end, and failed checks are logged as ERROR.

The `reports/` and `logs/` folders are ignored by git. The code is in `src/html_report.py` and `src/logger.py`, with tests in `tests/test_html_report.py` and `tests/test_logger.py`.

## Phase 3 - API Automation

`src/api.py` makes the validator available as a small web API, so another program can run the checks:

- `GET /api/system` returns the system details
- `POST /api/validate` runs the checks, saves the report and log, and returns the result
- `GET /api/reports/{name}` opens a saved HTML report

The tests in `tests/test_api.py` start the API and call it over HTTP using `requests`. They check the PASS and FAIL results, the saved report and log, many requests at the same time, and that other files cannot be opened.

## Phase 3 - UI Automation

`src/page.html` is a small web page for the validator. The API serves it at `/`. It shows the system details, runs the checks with a button, and links to the saved HTML report.

The tests in `tests/test_ui.py` use Playwright to open the page in Chrome and use it like a person would. They check the PASS and FAIL results, a second run, the report link, the button while a run is in progress, what the page shows when the API fails, and that it fits a phone screen.

## How to run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Run the validator:

```
python -m src.system_info
```

Start the API, then open http://127.0.0.1:8000 for the page or http://127.0.0.1:8000/docs for the API:

```
python -m uvicorn src.api:app
```

Run the tests (the UI tests need Chrome):

```
pytest -v
```

Without Chrome, use Edge:

```
pytest -v --browser-channel msedge
```

## Next

- Phase 4: AI for test automation
