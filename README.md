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

Run the tests:

```
pytest -v
```

## Next

- Phase 3: UI and API automation
- Phase 4: AI for test automation
