"""Sandboxed code execution via subprocess."""

import subprocess
import tempfile
import time
import os
from codeprobe.models import ExecutionResult
from codeprobe.config import settings


def execute_code(code: str, test_expression: str, timeout: int | None = None) -> ExecutionResult:
    """Execute code in a subprocess sandbox and evaluate a test expression."""
    timeout = timeout or settings.MAX_EXECUTION_TIME

    # Build the full script: code + test runner
    full_script = code + "\n\n" + f"print(repr({test_expression}))\n"

    start = time.time()

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, dir=tempfile.gettempdir()
    ) as f:
        f.write(full_script)
        tmp_path = f.name

    try:
        result = subprocess.run(
            ["python3", tmp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        duration_ms = (time.time() - start) * 1000

        return ExecutionResult(
            stdout=result.stdout.strip(),
            stderr=result.stderr.strip(),
            exit_code=result.returncode,
            timed_out=False,
            duration_ms=duration_ms,
        )

    except subprocess.TimeoutExpired:
        duration_ms = (time.time() - start) * 1000
        return ExecutionResult(
            stdout="",
            stderr="Execution timed out",
            exit_code=-1,
            timed_out=True,
            duration_ms=duration_ms,
        )

    finally:
        os.unlink(tmp_path)
