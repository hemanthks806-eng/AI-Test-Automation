import platform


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


if __name__ == "__main__":
    validator = SystemValidator()
    validator.display_information()
    validator.display_validation_results()