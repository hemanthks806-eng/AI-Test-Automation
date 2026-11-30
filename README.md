# AI-Test-Automation

My test automation practice project in Python. I'm building it step by step.

## Phase 1 - System Validation

`src/system_info.py` reads system details (OS, OS version, machine, processor, Python version) using the `platform` module, checks that each value is present and prints PASS/FAIL for each check with a summary.

Tests are in `tests/test_system_info.py` and use pytest. They run on every push using GitHub Actions.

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

- Phase 2: HTML reports and logging
- Phase 3: UI and API automation
- Phase 4: AI for test automation
