import pytest

from src.logger import logger, setup_logging
from src.system_info import SystemValidator


@pytest.fixture
def log_file(tmp_path):
    yield setup_logging(tmp_path / "logs")
    # close the file after each test, Windows cannot delete an open file
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

def test_passed_check_is_logged_as_info(log_file):
    validator = SystemValidator()
    validator.processor = "Test CPU"

    validator.run_all_checks()

    assert "| INFO | Processor: PASS (Test CPU)" in log_file.read_text(encoding="utf-8")

def test_failed_check_is_logged_as_error(log_file):
    validator = SystemValidator()
    validator.processor = ""

    validator.run_all_checks()

    log = log_file.read_text(encoding="utf-8")
    assert "| ERROR | Processor: FAIL (value not found)" in log
    assert "| INFO | Overall result: FAIL" in log

def test_setup_twice_does_not_repeat_lines(log_file):
    setup_logging(log_file.parent)

    SystemValidator().run_all_checks()

    log = log_file.read_text(encoding="utf-8")
    assert log.count("Validation started") == 1

def test_new_run_keeps_old_log(log_file):
    SystemValidator().run_all_checks()
    setup_logging(log_file.parent)
    SystemValidator().run_all_checks()

    log = log_file.read_text(encoding="utf-8")
    assert log.count("Validation started") == 2
