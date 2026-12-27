import pytest

from src.html_report import create_html_report
from src.system_info import SystemValidator


@pytest.fixture
def validator():
    validator = SystemValidator()
    validator.processor = "Test CPU"
    validator.os_name = "Windows"
    validator.machine = "AMD64"
    validator.os_version = "10.0.26300"
    validator.python_version = "3.14.0"
    return validator

def test_report_shows_every_check_and_value(validator, tmp_path):
    results = validator.run_all_checks()

    report_file = create_html_report(validator, results, tmp_path)

    page = report_file.read_text(encoding="utf-8")
    for name, value in validator.get_details().items():
        assert f'<td>{name}</td><td>{value}</td><td class="PASS">PASS</td>' in page
    assert 'Overall result: <span class="PASS">PASS</span>' in page
    assert "Total checks: 5 | Passed: 5 | Failed: 0" in page

def test_report_shows_failed_check(validator, tmp_path):
    validator.processor = ""
    results = validator.run_all_checks()

    report_file = create_html_report(validator, results, tmp_path)

    page = report_file.read_text(encoding="utf-8")
    assert '<td>Processor</td><td>Not found</td><td class="FAIL">FAIL</td>' in page
    assert 'Overall result: <span class="FAIL">FAIL</span>' in page
    assert "Total checks: 5 | Passed: 4 | Failed: 1" in page

def test_report_escapes_special_characters(validator, tmp_path):
    validator.processor = "<b>CPU & more</b>"
    results = validator.run_all_checks()

    report_file = create_html_report(validator, results, tmp_path)

    page = report_file.read_text(encoding="utf-8")
    assert "&lt;b&gt;CPU &amp; more&lt;/b&gt;" in page
    assert "<b>CPU" not in page

def test_report_creates_missing_folder(validator, tmp_path):
    results = validator.run_all_checks()

    report_file = create_html_report(validator, results, tmp_path / "new" / "reports")

    assert report_file.exists()
    assert report_file.name.startswith("system_validation_")
    assert report_file.suffix == ".html"
