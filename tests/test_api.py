import platform
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests
import uvicorn

from src.api import app
from src.logger import logger


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    # test reports and logs go to a temporary folder, not to the project
    return tmp_path_factory.mktemp("api")

@pytest.fixture(scope="module")
def url(folder):
    real_folders = app.state.report_dir, app.state.log_dir
    app.state.report_dir = folder / "reports"
    app.state.log_dir = folder / "logs"

    # start the real server on a free port
    listener = socket.create_server(("127.0.0.1", 0))
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = threading.Thread(target=server.run, args=([listener],), daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.1)
    assert server.started, "API did not start"

    yield f"http://127.0.0.1:{listener.getsockname()[1]}"

    server.should_exit = True
    thread.join(timeout=10)
    app.state.report_dir, app.state.log_dir = real_folders
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

@pytest.fixture(autouse=True)
def processor(monkeypatch):
    # some machines report no processor, so every test starts with a known one
    monkeypatch.setattr(platform, "processor", lambda: "Test CPU")

def test_system_returns_details(url):
    response = requests.get(url + "/api/system", timeout=10)

    assert response.status_code == 200
    assert response.json() == {
        "Processor": "Test CPU",
        "OS": platform.system(),
        "Machine": platform.machine(),
        "OS Version": platform.version(),
        "Python Version": platform.python_version(),
    }

def test_validate_returns_pass(url):
    response = requests.post(url + "/api/validate", timeout=10)

    data = response.json()
    assert response.status_code == 200
    assert data["overall"] == "PASS"
    assert data["results"] == {
        "Processor": "PASS", "OS": "PASS", "Machine": "PASS", "OS Version": "PASS", "Python Version": "PASS",
    }
    assert data["details"]["Processor"] == "Test CPU"

def test_validate_returns_fail_when_processor_missing(url, monkeypatch):
    monkeypatch.setattr(platform, "processor", lambda: "")

    response = requests.post(url + "/api/validate", timeout=10)

    # the request itself worked, so the status code is 200 and the result says FAIL
    data = response.json()
    assert response.status_code == 200
    assert data["overall"] == "FAIL"
    assert data["results"]["Processor"] == "FAIL"
    assert data["results"]["OS"] == "PASS"

def test_validate_passes_again_after_fail(url, monkeypatch):
    monkeypatch.setattr(platform, "processor", lambda: "")
    assert requests.post(url + "/api/validate", timeout=10).json()["overall"] == "FAIL"

    monkeypatch.setattr(platform, "processor", lambda: "Test CPU")
    assert requests.post(url + "/api/validate", timeout=10).json()["overall"] == "PASS"

def test_report_link_opens_html_report(url):
    link = requests.post(url + "/api/validate", timeout=10).json()["report"]

    response = requests.get(url + link, timeout=10)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "System Validation Report" in response.text
    assert "Test CPU" in response.text

def test_validations_at_same_time_get_their_own_report(url):
    def validate(_):
        return requests.post(url + "/api/validate", timeout=10).json()["report"]

    with ThreadPoolExecutor(max_workers=5) as pool:
        links = list(pool.map(validate, range(10)))

    assert len(set(links)) == 10

def test_validate_writes_log(url, folder, monkeypatch):
    monkeypatch.setattr(platform, "processor", lambda: "Log Test CPU")

    link = requests.post(url + "/api/validate", timeout=10).json()["report"]

    log = (folder / "logs" / "system_validation.log").read_text(encoding="utf-8")
    assert "| INFO | Processor: PASS (Log Test CPU)" in log
    assert link.split("/")[-1] in log

def test_validate_needs_post(url):
    # a GET must not run the checks, because every run saves files
    response = requests.get(url + "/api/validate", timeout=10)

    assert response.status_code == 405

def test_unknown_report_returns_404(url):
    response = requests.get(url + "/api/reports/system_validation_2000-01-01_00-00-00.html", timeout=10)

    assert response.status_code == 404
    assert response.json() == {"detail": "Report not found"}

@pytest.mark.parametrize("name", ["private.html", "..%5Cprivate.html", "..%2Fprivate.html", "system_validation_1.html%5C..%5C..%5Cprivate.html"])
def test_other_files_cannot_be_opened(url, folder, name):
    (folder / "reports").mkdir(exist_ok=True)
    (folder / "private.html").write_text("private text")
    (folder / "reports" / "private.html").write_text("private text")

    response = requests.get(url + "/api/reports/" + name, timeout=10)

    assert response.status_code == 404
    assert "private text" not in response.text
