import platform
import socket
import threading
import time

import pytest
import uvicorn

from src.api import app
from src.explain import explain_failures
from src.logger import logger


def pytest_addoption(parser):
    parser.addoption("--explain", action="store_true", help="explain the first 3 failed tests using the AI on this PC")

def pytest_unconfigure(config):
    # runs after pytest has printed the normal results
    if not config.getoption("--explain"):
        return
    reporter = config.pluginmanager.get_plugin("terminalreporter")
    failed = reporter.stats.get("failed", []) + reporter.stats.get("error", [])
    if not failed:
        return

    def show(text):
        reporter.write_line(text)
        reporter.flush()

    reporter.write_sep("=", "AI explanations (the AI can be wrong, check them)")
    explain_failures(failed, config.rootpath, show)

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

@pytest.fixture
def processor(monkeypatch):
    # some machines report no processor, so these tests start with a known one
    monkeypatch.setattr(platform, "processor", lambda: "Test CPU")
