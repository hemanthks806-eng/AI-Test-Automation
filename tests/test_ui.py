import platform

import pytest
from playwright.sync_api import expect

# url and processor are in conftest.py, page is from pytest-playwright
pytestmark = pytest.mark.usefixtures("processor")

def result_row(page, name):
    # exact name, because "OS" is also part of "OS Version"
    return page.get_by_role("row").filter(has=page.get_by_role("cell", name=name, exact=True))

def run_validation(page):
    page.get_by_role("button", name="Run validation").click()

def test_page_shows_details_before_run(page, url):
    page.goto(url)

    expect(page.get_by_role("heading", name="System Validator")).to_be_visible()
    expect(page.locator("tbody tr")).to_have_count(5)
    expect(result_row(page, "Processor")).to_contain_text("Test CPU")
    expect(result_row(page, "Python Version")).to_contain_text(platform.python_version())
    expect(page.get_by_role("cell", name="Not run")).to_have_count(5)
    expect(page.get_by_role("link", name="Open HTML report")).to_be_hidden()

def test_run_shows_pass(page, url):
    page.goto(url)
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Overall result: PASS")
    expect(page.get_by_role("cell", name="PASS", exact=True)).to_have_count(5)
    expect(page.get_by_text("Total checks: 5 | Passed: 5 | Failed: 0")).to_be_visible()

def test_run_shows_fail_when_processor_missing(page, url, monkeypatch):
    monkeypatch.setattr(platform, "processor", lambda: "")

    page.goto(url)
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Overall result: FAIL")
    expect(result_row(page, "Processor")).to_contain_text("Not found")
    expect(result_row(page, "Processor").get_by_role("cell").last).to_have_text("FAIL")
    expect(page.get_by_role("cell", name="PASS", exact=True)).to_have_count(4)
    expect(page.get_by_text("Total checks: 5 | Passed: 4 | Failed: 1")).to_be_visible()

def test_second_run_replaces_first_result(page, url, monkeypatch):
    page.goto(url)
    monkeypatch.setattr(platform, "processor", lambda: "")
    run_validation(page)
    expect(page.get_by_role("status")).to_have_text("Overall result: FAIL")

    monkeypatch.setattr(platform, "processor", lambda: "New CPU")
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Overall result: PASS")
    expect(result_row(page, "Processor")).to_contain_text("New CPU")
    expect(page.locator("tbody tr")).to_have_count(5)

def test_report_link_opens_report(page, url):
    page.goto(url)
    run_validation(page)

    with page.expect_popup() as popup:
        page.get_by_role("link", name="Open HTML report").click()

    report = popup.value
    expect(report.get_by_role("heading", name="System Validation Report")).to_be_visible()
    expect(report.get_by_role("cell", name="Test CPU")).to_be_visible()

def test_button_is_disabled_while_running(page, url):
    # hold the request, so the page stays in the running state
    held = []
    page.route("**/api/validate", held.append)
    page.goto(url)
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Running...")
    expect(page.get_by_role("button", name="Run validation")).to_be_disabled()

    held[0].continue_()
    expect(page.get_by_role("status")).to_have_text("Overall result: PASS")
    expect(page.get_by_role("button", name="Run validation")).to_be_enabled()

@pytest.mark.parametrize("break_api", [lambda route: route.abort(), lambda route: route.fulfill(status=500)], ids=["no connection", "server error"])
def test_failed_request_clears_old_pass(page, url, break_api):
    page.goto(url)
    run_validation(page)
    expect(page.get_by_role("status")).to_have_text("Overall result: PASS")

    page.route("**/api/validate", break_api)
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Validation could not run. Check that the API is running.")
    expect(page.get_by_role("cell", name="PASS", exact=True)).to_have_count(0)
    expect(page.get_by_text("Total checks")).to_have_count(0)
    expect(page.get_by_role("link", name="Open HTML report")).to_be_hidden()
    expect(page.get_by_role("button", name="Run validation")).to_be_enabled()

def test_button_waits_until_details_are_loaded(page, url):
    held = []
    page.route("**/api/system", held.append)
    page.goto(url)
    expect(page.get_by_role("button", name="Run validation")).to_be_disabled()

    held[0].continue_()
    expect(page.get_by_role("button", name="Run validation")).to_be_enabled()

def test_message_when_details_cannot_load(page, url):
    page.route("**/api/system", lambda route: route.abort())
    page.goto(url)

    expect(page.get_by_role("status")).to_have_text("Could not read the system details. Check that the API is running.")

def test_special_characters_are_shown_as_text(page, url, monkeypatch):
    monkeypatch.setattr(platform, "processor", lambda: "<b>Test CPU</b>")

    page.goto(url)
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Overall result: PASS")
    expect(result_row(page, "Processor")).to_contain_text("<b>Test CPU</b>")

def test_page_fits_phone_screen(page, url, monkeypatch):
    monkeypatch.setattr(platform, "processor", lambda: "LongProcessorName" * 5)
    page.set_viewport_size({"width": 360, "height": 780})

    page.goto(url)
    run_validation(page)

    expect(page.get_by_role("status")).to_have_text("Overall result: PASS")
    assert page.evaluate("document.documentElement.scrollWidth") <= 360
