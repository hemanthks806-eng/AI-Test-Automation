import json
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest

from src import explain

PROJECT = Path(__file__).resolve().parent.parent
REAL_URL = explain.OLLAMA_URL

# these tests use a fake AI, so they are quick and also run on GitHub
class FakeAI(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers["Content-Length"])
        self.server.questions.append(json.loads(self.rfile.read(length)))
        time.sleep(self.server.wait)
        body = json.dumps(self.server.reply).encode()
        self.send_response(self.server.status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

@pytest.fixture
def ai(monkeypatch):
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeAI)
    server.questions = []
    server.status = 200
    server.reply = {"response": "What broke: fake answer", "done_reason": "stop"}
    server.wait = 0
    server.url = f"http://127.0.0.1:{server.server_port}/api/generate"
    threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
    monkeypatch.setattr(explain, "OLLAMA_URL", server.url)
    yield server
    server.shutdown()
    server.server_close()

@pytest.fixture
def copy(tmp_path, ai):
    # a copy of the project, so a bug can be added without touching the real code
    shutil.copytree(PROJECT / "src", tmp_path / "src")
    (tmp_path / "tests").mkdir()
    shutil.copy(PROJECT / "tests" / "conftest.py", tmp_path / "tests")
    shutil.copy(PROJECT / "pyproject.toml", tmp_path)
    change(tmp_path / "src" / "explain.py", REAL_URL, ai.url)
    return tmp_path

def change(file, old, new):
    text = file.read_text(encoding="utf-8")
    assert old in text
    file.write_text(text.replace(old, new), encoding="utf-8")

def add_test(copy, text):
    (copy / "tests" / "test_sample.py").write_text(text, encoding="utf-8")

def run_pytest(copy, *options):
    command = [sys.executable, "-m", "pytest", *options]
    return subprocess.run(command, cwd=copy, capture_output=True, text=True, timeout=60)

def failed_test(name="tests/test_logger.py::test_log", error="assert 1 == 2"):
    return SimpleNamespace(nodeid=name, longreprtext=error)

def explain_all(reports):
    lines = []
    explain.explain_failures(reports, PROJECT, lines.append)
    return "\n".join(lines)

SAMPLE_TEST = """
from src.system_info import SystemValidator

def test_missing_os():
    validator = SystemValidator()
    validator.os_name = ""
    assert validator.check_os() == "FAIL"
"""

def test_failed_test_is_explained_after_results(copy, ai):
    change(copy / "src" / "system_info.py", "if not self.os_name:", "if self.os_name is None:")
    add_test(copy, SAMPLE_TEST)

    run = run_pytest(copy, "--explain")

    assert run.returncode == 1
    results, answers = run.stdout.split("AI explanations")
    assert "1 failed" in results
    assert "1 of 1: tests/test_sample.py::test_missing_os" in answers
    assert "What broke: fake answer" in answers
    # the AI gets the test, the error and the code with the bug
    assert len(ai.questions) == 1
    question = ai.questions[0]["prompt"]
    assert "def test_missing_os():" in question
    assert "AssertionError: assert 'PASS' == 'FAIL'" in question
    assert "if self.os_name is None:" in question

def test_ai_is_not_used_without_the_option(copy, ai):
    add_test(copy, "def test_wrong():\n    assert 1 == 2\n")

    run = run_pytest(copy)

    assert run.returncode == 1
    assert "AI explanations" not in run.stdout
    assert ai.questions == []

def test_ai_is_not_used_when_all_tests_pass(copy, ai):
    add_test(copy, SAMPLE_TEST)

    run = run_pytest(copy, "--explain")

    assert run.returncode == 0
    assert "AI explanations" not in run.stdout
    assert ai.questions == []

def test_test_file_that_cannot_load_is_explained(copy, ai):
    add_test(copy, "from src.system_info import WrongName\n")

    run = run_pytest(copy, "--explain")

    assert "1 of 1: tests/test_sample.py" in run.stdout
    assert "cannot import name 'WrongName'" in ai.questions[0]["prompt"]
    assert "class SystemValidator:" in ai.questions[0]["prompt"]

def test_results_stay_when_ollama_is_closed(copy, ai):
    ai.shutdown()
    ai.server_close()
    add_test(copy, "def test_wrong():\n    assert 1 == 2\n")

    run = run_pytest(copy, "--explain")

    assert run.returncode == 1
    assert "1 failed" in run.stdout
    assert "Could not reach Ollama. Start it and run the tests again." in run.stdout
    assert "Traceback" not in run.stdout + run.stderr

def test_only_first_three_are_explained(ai):
    text = explain_all([failed_test(f"tests/test_logger.py::test_{number}") for number in range(5)])

    assert len(ai.questions) == 3
    assert "3 of 3: tests/test_logger.py::test_2" in text
    assert "Not explained: 2 more." in text

def test_stops_after_first_problem(ai):
    ai.status = 404
    ai.reply = {"error": "model not found"}

    text = explain_all([failed_test(), failed_test()])

    assert len(ai.questions) == 1
    assert "gpt-oss:20b is not installed. Install it with: ollama pull gpt-oss:20b" in text

def test_server_error_is_shown(ai):
    ai.status = 500

    assert "The AI could not answer: 500" in explain_all([failed_test()])

def test_slow_ai_is_stopped(ai, monkeypatch):
    monkeypatch.setattr(explain, "TIMEOUT", 0.3)
    ai.wait = 1

    assert "The AI did not answer within 0.3 seconds." in explain_all([failed_test()])

def test_ctrl_c_stops_without_error(ai, monkeypatch):
    def press_ctrl_c(question):
        raise KeyboardInterrupt
    monkeypatch.setattr(explain, "ask_ai", press_ctrl_c)

    assert explain_all([failed_test()]).endswith("Stopped.")

def test_empty_answer_has_a_message(ai):
    ai.reply = {"response": "", "done_reason": "length"}

    assert "The AI gave no answer, this one was too hard for it." in explain_all([failed_test()])

def test_cut_answer_is_marked(ai):
    ai.reply = {"response": "What broke: the", "done_reason": "length"}

    assert "What broke: the\n(The answer was too long and is cut here.)" in explain_all([failed_test()])

def test_special_characters_become_simple(ai):
    ai.reply = {"response": "use “not” → it’s non‑empty", "done_reason": "stop"}

    assert 'use "not" -> it\'s non-empty' in explain_all([failed_test()])

def test_question_does_not_go_through_a_proxy(ai, monkeypatch):
    # nothing listens on port 9, so using the proxy would fail
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    monkeypatch.delenv("NO_PROXY", raising=False)
    monkeypatch.delenv("no_proxy", raising=False)

    assert "fake answer" in explain_all([failed_test()])

@pytest.mark.parametrize("test_file, code_files", [
    ("test_system_info.py", ["system_info.py"]),
    ("test_html_report.py", ["html_report.py", "system_info.py"]),
    ("test_api.py", ["api.py", "system_info.py"]),
    ("test_ui.py", ["api.py", "page.html"]),
])
def test_ai_gets_the_right_code(test_file, code_files):
    assert explain.find_code(PROJECT / "tests" / test_file, "") == code_files

def test_file_named_in_error_is_added():
    code_files = explain.find_code(PROJECT / "tests" / "test_system_info.py", "src\\logger.py:14: OSError")

    assert code_files == ["logger.py", "system_info.py"]

def test_long_error_keeps_start_and_end():
    question = explain.build_question("tests/test_logger.py::test_log", "START" + "x" * 50000 + "END", PROJECT)

    assert "START" in question
    assert "END" in question
    assert "... cut ..." in question
    assert len(question) < 21000
