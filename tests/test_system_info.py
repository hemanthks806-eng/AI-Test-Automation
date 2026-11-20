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

    result = validator.check_os()

    assert result == "FAIL"

    assert validator.overall_status == "FAIL"
