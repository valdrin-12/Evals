"""Grader that runs code written by the model and checks it with tests.

WARNING: running code written by an AI is risky. It could delete files, use
the network, or never stop. We lower the risk in four ways:
  1. It runs in a separate process, so a crash can't break our program.
  2. A timeout stops endless loops.
  3. It starts in an empty temporary folder that is deleted afterwards.
  4. It gets no environment variables, so our API key isn't handed to it.

This is NOT a real sandbox. The code still runs as your user, so code that
went looking could open your files (including .env) or use the network.
That's acceptable here because our prompts only ask for small harmless
functions. A real system should use a container (Docker) or virtual machine.
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import config
from graders.common import as_list, make_result

# Printed by our program after the last test. Seeing it proves the tests really
# ran: code that calls exit() early also ends "successfully", but never prints this.
SUCCESS_MARKER = "ALL_TESTS_PASSED"


def run_code_tests(output, case):
    """Pass if the model's code passes every test.

    "expected" in the test case is a list of Python asserts,
    e.g. ["assert add(2, 3) == 5"].
    """
    tests = as_list(case["expected"])
    program = "\n".join([extract_code(output), *tests, f"print('{SUCCESS_MARKER}')"])

    try:
        finished = run_program(program)
    except subprocess.TimeoutExpired:
        return make_result(False, f"Stopped: still running after {config.CODE_TIMEOUT_SECONDS} seconds.")

    if finished.returncode == 0 and SUCCESS_MARKER in finished.stdout:
        return make_result(True, f"All {len(tests)} tests passed.")
    return make_result(False, explain_failure(finished.stderr))


def extract_code(output):
    """Return the code inside the first ```python block, or the whole answer if there is no block."""
    block = re.search(r"```(?:python|py)?\s*\n(.*?)```", output, flags=re.DOTALL | re.IGNORECASE)
    if block:
        return block.group(1)
    return output


def run_program(program):
    """Run Python code in a separate process and return what happened."""
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "program.py"
        file.write_text(program, encoding="utf-8")
        return subprocess.run(
            # sys.executable is the Python running right now. -I means "isolated":
            # ignore user settings and don't import files from the current folder.
            [sys.executable, "-I", str(file)],
            cwd=folder,
            env={},  # no environment variables, so no API key
            stdin=subprocess.DEVNULL,  # code that calls input() fails instead of waiting forever
            capture_output=True,
            text=True,
            timeout=config.CODE_TIMEOUT_SECONDS,
        )


def explain_failure(stderr):
    """Turn Python's long error output into one short sentence."""
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    if not lines:
        return "The code stopped before the tests finished."

    failed_asserts = [line for line in lines if line.startswith("assert ")]
    if failed_asserts:
        return f"Failed test: {failed_asserts[-1]}"
    return f"The code crashed: {lines[-1]}"
