import re
from pathlib import Path

import requests

# Ollama runs the AI on this PC, so the code and the errors are not sent anywhere else
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "gpt-oss:20b"
TIMEOUT = 600
MAX_TESTS = 3

# API and UI tests do not import the code they check, so it is listed here
EXTRA_CODE = {
    "test_api.py": ["api.py", "system_info.py"],
    "test_ui.py": ["api.py", "page.html"],
}

QUESTION = """A pytest test failed. Explain it to a beginner in simple words.
Answer in plain text without Markdown, in three short parts that start with:
What broke:
Where to look:
How to fix it:
In "Where to look" give the file, the function and a copy of the exact line with the mistake.
The mistake can be in the code or in the test. Use only what is shown here. If you are not sure, say so.

CODE
{code}

FAILED TEST {name}
{failure}
"""

# some terminals cannot show these characters
SIMPLE_CHARACTERS = str.maketrans({
    "‘": "'", "’": "'", "“": '"', "”": '"', "‑": "-", "–": "-", "—": "-",
    "→": "->", "…": "...", "\u00a0": " ", "\u202f": " ",
})


def shorten(text, limit):
    # keep the start and the end, the error is usually at the end
    if len(text) <= limit:
        return text
    half = limit // 2
    return text[:half] + "\n... cut ...\n" + text[-half:]


def find_code(test_file, failure):
    # files the test imports, files named in the error, and the ones listed above
    test_file = Path(test_file)
    test_text = test_file.read_text(encoding="utf-8") if test_file.is_file() else ""
    names = [name + ".py" for name in re.findall(r"from src\.(\w+) import", test_text)]
    names += re.findall(r"src[\\/](\w+\.py)", failure)
    names += EXTRA_CODE.get(test_file.name, [])
    return sorted(set(names))


def build_question(name, failure, project):
    project = Path(project)
    code = []
    for file_name in find_code(project / name.split("::")[0], failure):
        file = project / "src" / file_name
        if file.is_file():
            code.append(f"--- src/{file_name}\n{file.read_text(encoding='utf-8')}")
    return QUESTION.format(
        code=shorten("\n".join(code), 16000),
        name=name,
        failure=shorten(failure, 4000),
    )


def ask_ai(question):
    # returns the answer and True, or a message about the problem and False
    data = {
        "model": MODEL,
        "prompt": question,
        "stream": False,
        # "low" is faster, but it blamed the wrong file for a web page bug
        "think": "medium",
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 2000},
    }
    try:
        with requests.Session() as session:
            # ignore proxy settings, so the question cannot leave this PC
            session.trust_env = False
            response = session.post(OLLAMA_URL, json=data, timeout=TIMEOUT)
        if response.status_code == 404:
            return f"{MODEL} is not installed. Install it with: ollama pull {MODEL}", False
        response.raise_for_status()
        reply = response.json()
    except requests.Timeout:
        return f"The AI did not answer within {TIMEOUT} seconds.", False
    except requests.ConnectionError:
        return "Could not reach Ollama. Start it and run the tests again.", False
    except requests.RequestException as error:
        return f"The AI could not answer: {error}", False

    answer = reply.get("response", "").strip().translate(SIMPLE_CHARACTERS)
    if not answer:
        return "The AI gave no answer, this one was too hard for it.", True
    if reply.get("done_reason") == "length":
        answer += "\n(The answer was too long and is cut here.)"
    return answer, True


def explain_failures(reports, project, show):
    chosen = reports[:MAX_TESTS]
    show(f"Asking {MODEL} on this PC. Each test can take 1 to 10 minutes. Press Ctrl+C to stop.")
    try:
        for number, report in enumerate(chosen, start=1):
            show(f"\n{number} of {len(chosen)}: {report.nodeid}")
            answer, worked = ask_ai(build_question(report.nodeid, report.longreprtext, project))
            show(answer)
            if not worked:
                # the next question would have the same problem
                return
    except KeyboardInterrupt:
        show("Stopped.")
        return
    if len(reports) > MAX_TESTS:
        show(f"\nNot explained: {len(reports) - MAX_TESTS} more. Fix these first, then run again.")
