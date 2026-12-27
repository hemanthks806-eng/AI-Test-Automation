import platform

from src.html_report import create_html_report
from src.logger import logger, setup_logging


class SystemValidator:


    def __init__(self):
        self.os_name = platform.system()
        self.os_version = platform.version()
        self.machine = platform.machine()
        self.processor = platform.processor()
        self.python_version = platform.python_version()
        self.overall_status = "PASS"

    def display_information(self):
        print("System Information")
        print("========================")
        print("Operating System:", self.os_name)
        print("OS Version:", self.os_version)
        print("Machine:", self.machine)
        print("Processor:", self.processor)
        print("Python Version:", self.python_version)

    def get_details(self):
        # same names as in run_all_checks, so each result can be shown with its value
        return {
            "Processor": self.processor,
            "OS": self.os_name,
            "Machine": self.machine,
            "OS Version": self.os_version,
            "Python Version": self.python_version
        }

    def check_processor(self):
        if not self.processor:
            print("Processor details not found in the system")
            self.overall_status = "FAIL"
            return "FAIL"
        print("Processor details found in the system: ", self.processor)
        return "PASS"

    def check_os(self):
        if not self.os_name:
            print("OS details not found in the system")
            self.overall_status = "FAIL"
            return "FAIL"
        print("OS details found in the system: ", self.os_name)
        return "PASS"

    def check_machine(self):
        if not self.machine:
            print("Machine details not found in the system")
            self.overall_status = "FAIL"
            return "FAIL"
        print("Machine details found in the system: ", self.machine)
        return "PASS"

    def check_os_version(self):
        if not self.os_version:
            print("OS version not found in the system")
            self.overall_status = "FAIL"
            return "FAIL"
        print("OS version found in the system: ", self.os_version)
        return "PASS"

    def check_python_version(self):
        if not self.python_version:
            print("Python version not found in the system")
            self.overall_status = "FAIL"
            return "FAIL"
        print("Python version found in the system: ", self.python_version)
        return "PASS"

    def run_all_checks(self):
        # reset status so running the checks again gives a fresh result
        self.overall_status = "PASS"
        logger.info("Validation started")
        processor_result = self.check_processor()
        os_result = self.check_os()
        machine_result = self.check_machine()
        os_version_result = self.check_os_version()
        python_version_result = self.check_python_version()
        results = {
                    "Processor": processor_result,
                    "OS": os_result,
                    "Machine": machine_result,
                    "OS Version": os_version_result,
                    "Python Version": python_version_result
                }
        details = self.get_details()
        for name, status in results.items():
            if status == "PASS":
                logger.info("%s: PASS (%s)", name, details[name])
            else:
                logger.error("%s: FAIL (value not found)", name)
        logger.info("Overall result: %s", self.overall_status)
        return results

    def display_validation_results(self):
        
        passed_count = 0
        failed_count = 0

        print("==========================")
        print("Validation Results")
        results = self.run_all_checks()
        for name, status in results.items():
            print(f"{name}: {status}")
            if status == "PASS":
                passed_count += 1
            else:
                failed_count += 1

        print("===============================")
        total_checks = passed_count + failed_count
        print(f"Total Checks: {total_checks}")
        print(f"Passed: {passed_count}")
        print(f"Failed: {failed_count}")
        print("Overall System Validation:", self.overall_status)
        return results


if __name__ == "__main__":
    log_file = setup_logging()
    validator = SystemValidator()
    validator.display_information()
    results = validator.display_validation_results()
    report_file = create_html_report(validator, results)
    logger.info("HTML report saved: %s", report_file)
    print("HTML report:", report_file)
    print("Log file:", log_file)