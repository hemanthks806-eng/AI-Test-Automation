import platform

from src.system_info import SystemValidator

def test_check_processor():
    validator = SystemValidator()
    validator.processor = "Test CPU"

    result = validator.check_processor()

    assert result == "PASS"

def test_check_processor_failure():
    validator = SystemValidator()
    validator.processor = ""

    result = validator.check_processor()

    assert result == "FAIL"

def test_overall_status_fails_when_processor_missing():
    validator = SystemValidator()
    validator.processor = ""

    validator.check_processor()

    assert validator.overall_status == "FAIL"

def test_check_os():
    validator = SystemValidator()
    validator.os_name = "Windows"

    result = validator.check_os()

    assert result == "PASS"

def test_check_os_name_failure():
    validator = SystemValidator()
    validator.os_name = ""

    result = validator.check_os()

    assert result == "FAIL"

def test_overall_status_fails_when_os_name_missing():
    validator = SystemValidator()
    validator.os_name = ""

    validator.check_os()

    assert validator.overall_status == "FAIL"

def test_check_machine():
    validator = SystemValidator()
    validator.machine = "AMD64"

    result = validator.check_machine()

    assert result == "PASS"

def test_check_machine_failure():
    validator = SystemValidator()
    validator.machine = ""

    result = validator.check_machine()

    assert result == "FAIL"

def test_overall_status_fails_when_machine_missing():
    validator = SystemValidator()
    validator.machine = ""

    validator.check_machine()

    assert validator.overall_status == "FAIL"

def test_check_os_version():
    validator = SystemValidator()
    validator.os_version = "10.0.26300"

    result = validator.check_os_version()

    assert result == "PASS"

def test_check_os_version_failure():
    validator = SystemValidator()
    validator.os_version = ""

    result = validator.check_os_version()

    assert result == "FAIL"

def test_overall_status_fails_when_os_version_missing():
    validator = SystemValidator()
    validator.os_version = ""

    validator.check_os_version()

    assert validator.overall_status == "FAIL"

def test_check_python_version():
    validator = SystemValidator()
    validator.python_version = "3.14.0"

    result = validator.check_python_version()

    assert result == "PASS"

def test_check_python_version_failure():
    validator = SystemValidator()
    validator.python_version = ""

    result = validator.check_python_version()

    assert result == "FAIL"

def test_overall_status_fails_when_python_version_missing():
    validator = SystemValidator()
    validator.python_version = ""

    validator.check_python_version()

    assert validator.overall_status == "FAIL"

def test_run_all_checks_returns_all_results():
    validator = SystemValidator()
    validator.processor = "Test CPU"
    validator.os_name = "Windows"
    validator.machine = "AMD64"
    validator.os_version = "10.0.26300"
    validator.python_version = "3.14.0"

    results = validator.run_all_checks()

    assert len(results) == 5
    assert results["Processor"] == "PASS"
    assert results["Python Version"] == "PASS"
    assert validator.overall_status == "PASS"

def test_overall_status_resets_on_new_run():
    validator = SystemValidator()
    validator.processor = ""
    validator.run_all_checks()
    assert validator.overall_status == "FAIL"

    validator.processor = "Test CPU"
    validator.os_name = "Windows"
    validator.machine = "AMD64"
    validator.os_version = "10.0.26300"
    validator.python_version = "3.14.0"
    validator.run_all_checks()

    assert validator.overall_status == "PASS"

def test_processor_empty_from_platform(monkeypatch):
    # on some Linux machines platform.processor() returns an empty string
    monkeypatch.setattr(platform, "processor", lambda: "")

    validator = SystemValidator()

    assert validator.check_processor() == "FAIL"

def test_details_have_same_names_as_results():
    validator = SystemValidator()

    assert validator.get_details().keys() == validator.run_all_checks().keys()

def test_display_validation_results_returns_results():
    validator = SystemValidator()
    validator.processor = ""

    results = validator.display_validation_results()

    assert len(results) == 5
    assert results["Processor"] == "FAIL"
